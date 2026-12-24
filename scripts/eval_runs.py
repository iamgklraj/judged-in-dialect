#!/usr/bin/env python
"""Sanity checks for the RQ2 system runs written by scripts/make_runs.py.

    python scripts/eval_runs.py data/runs [--queries-dir data/processed/trec-dl-2019-2020]

1. SAE runs (``<runs>/sae/*.run``): nDCG@10 on TREC DL 2019 and DL 2020 separately, computed
   twice -- with the trec_eval bundled in Pyserini's Anserini jar, invoked as Pyserini's
   reproduction pages invoke it (``-c -m ndcg_cut.10``: graded gains, every judged query),
   and with this project's own path (``data.read_run`` + ``metrics.ndcg_at_k``) -- and,
   for bm25 / bm25-tuned / bm25-rm3, compared with the values Pyserini publishes.
2. Every other view folder: nDCG@10 under NIST labels (all queries, DL19+DL20), and a
   determinism check -- queries whose text is unchanged from SAE must get SAE's exact list.

Prints Markdown, ending with a ``Problems:`` line; ``--strict`` exits 1 if there are any
(published gap > 0.01, trec_eval != pipeline, an unchanged query with a different list, or
a reranker that does not beat bm25 on the SAE queries -- a gross-bug check). trec_eval needs
Java and the jar from the conda env ``p01-pyserini`` (``--env``); without them only the
pipeline numbers are printed.
"""

import argparse
import importlib.util
import statistics
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(PROJECT / "vendor"))

from p01_dialect_llm_judges import data, metrics  # noqa: E402

_spec = importlib.util.spec_from_file_location("make_runs", PROJECT / "scripts" / "make_runs.py")
make_runs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(make_runs)          # stdlib-only at import: the system registry
ORDER = list(make_runs.SYSTEMS)


def by_registry(paths):
    return sorted(paths, key=lambda p: (ORDER.index(p.stem) if p.stem in ORDER else len(ORDER), p.stem))

# Pyserini 2CR, MS MARCO V1 Passage, nDCG@10 (read 2026-10-14 from
# https://castorini.github.io/pyserini/2cr/msmarco-v1-passage.html; the same values are in
# pyserini/2cr/msmarco-v1-passage.yaml of pyserini 2.4.0).
PUBLISHED_URL = "https://castorini.github.io/pyserini/2cr/msmarco-v1-passage.html"
PUBLISHED = {
    "bm25": {"row": "BM25 (k1=0.9, b=0.4)", "DL19": 0.5058, "DL20": 0.4796},
    "bm25-tuned": {"row": "BM25 (k1=0.82, b=0.68)", "DL19": 0.4973, "DL20": 0.4876},
    "bm25-rm3": {"row": "BM25+RM3 (k1=0.9, b=0.4)", "DL19": 0.5216, "DL20": 0.4896},
}
TOLERANCE = 0.01


def trec_eval_tool(env: Path):
    java = env / "lib" / "jvm" / "bin" / "java"
    jars = sorted(env.glob("lib/python3*/site-packages/pyserini/resources/jars/anserini-*-fatjar.jar"))
    return (java, jars[-1]) if java.is_file() and jars else None


def trec_eval_ndcg10(tool, qrels: Path, run: Path) -> float:
    java, jar = tool
    out = subprocess.run([str(java), "-Xmx1g", "-cp", str(jar), "trec_eval", "-c", "-m", "ndcg_cut.10",
                          str(qrels), str(run)], capture_output=True, text=True, check=True).stdout
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 3 and parts[0] == "ndcg_cut_10" and parts[1] == "all":
            return float(parts[2])
    raise RuntimeError(f"no ndcg_cut_10 in trec_eval output for {run}: {out[:300]}")


def pipeline_ndcg10(run: dict, qrels: dict) -> float:
    qids = sorted(qrels)
    return float(statistics.fmean(metrics.per_query_ndcg(run, qrels, qids, k=10)))


def fmt(x) -> str:
    return "--" if x is None else f"{x:.4f}"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("runs", help="root holding <view>/<system>.run (data/runs)")
    p.add_argument("--queries-dir", default="data/processed/trec-dl-2019-2020",
                   help="queries.tsv (SAE) and views/<view>.tsv")
    p.add_argument("--qrels", action="append", metavar="YEAR=PATH",
                   help="per-year qrels (default DL19 and DL20 under data/processed/)")
    p.add_argument("--env", default="/opt/miniconda3/envs/p01-pyserini", help="conda env with Java + Pyserini")
    p.add_argument("--strict", action="store_true",
                   help="exit 1 on any problem: published gap > 0.01, trec_eval != pipeline, an unchanged "
                        "query whose list differs from SAE, or a reranker that does not beat bm25 on SAE")
    args = p.parse_args(argv)

    root, qdir = Path(args.runs), Path(args.queries_dir)
    years = dict(s.split("=", 1) for s in (args.qrels or ["DL19=data/processed/trec-dl-2019/qrels.txt",
                                                           "DL20=data/processed/trec-dl-2020/qrels.txt"]))
    qrels = {y: data.read_qrels(path) for y, path in years.items()}
    tool = trec_eval_tool(Path(args.env))
    if tool is None:
        print(f"(trec_eval not found under {args.env}; pipeline numbers only)\n")

    sae_files = by_registry((root / "sae").glob("*.run"))
    if not sae_files:
        raise SystemExit(f"no runs in {root / 'sae'}")
    head = ["system"] + [f"{y} {c}" for y in years for c in ("trec_eval", "pipeline", "published", "diff")]
    print(f"## nDCG@10, SAE queries ({', '.join(f'{y}: {len(q)} queries' for y, q in qrels.items())})\n")
    print("Published: " + PUBLISHED_URL + "\n")
    print("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
    flagged = []
    for f in sae_files:
        run, row = data.read_run(f), [f.stem]
        for y, path in years.items():
            te = trec_eval_ndcg10(tool, Path(path), f) if tool else None
            pl = pipeline_ndcg10(run, qrels[y])
            pub = PUBLISHED.get(f.stem, {}).get(y)
            diff = None if pub is None else (te if te is not None else pl) - pub
            if diff is not None and abs(diff) > TOLERANCE:
                flagged.append(f"{f.stem} {y}: {diff:+.4f}")
            if te is not None and abs(te - pl) > 1e-4:
                flagged.append(f"{f.stem} {y}: trec_eval {te:.4f} != pipeline {pl:.4f}")
            row += [fmt(te), fmt(pl), fmt(pub), "--" if diff is None else f"{diff:+.4f}"]
        print("| " + " | ".join(row) + " |")
    print("\n" + ("Flagged (|diff| > %.2f or trec_eval != pipeline): %s" % (TOLERANCE, "; ".join(flagged))
                  if flagged else f"All published comparisons within {TOLERANCE}; trec_eval == pipeline (1e-4)."))
    problems = list(flagged)

    all_qrels = {q: r for per_year in qrels.values() for q, r in per_year.items()}
    systems = [f.stem for f in sae_files]
    pooled = {s: pipeline_ndcg10(data.read_run(root / "sae" / f"{s}.run"), all_qrels) for s in systems}
    rerankers = [s for s in systems if make_runs.SYSTEMS.get(s, {}).get("kind") in ("cross", "bi")]
    if rerankers and "bm25" in pooled:   # gross-bug check: reranking the bm25 top 100 should beat bm25
        problems += [f"{s} ({pooled[s]:.4f}) does not beat bm25 ({pooled['bm25']:.4f}) on SAE"
                     for s in rerankers if pooled[s] <= pooled["bm25"]]

    sae_q = data.read_tsv_map(qdir / "queries.tsv")
    views = sorted(d.name for d in root.iterdir() if d.is_dir() and d.name != "sae" and any(d.glob("*.run")))
    print(f"\n## nDCG@10 under NIST labels by view (all {len(all_qrels)} judged queries)\n")
    print("| system | sae | " + " | ".join(views) + " |\n|" + "---|" * (len(views) + 2))
    for s in systems:
        row = [s, fmt(pooled[s])] + [fmt(pipeline_ndcg10(data.read_run(root / v / f"{s}.run"), all_qrels))
                                     if (root / v / f"{s}.run").is_file() else "--" for v in views]
        print("| " + " | ".join(row) + " |")
    if views:
        print("\n## Unchanged queries get the SAE list (determinism)\n")
        print("| view | unchanged queries | systems checked | lists differing from SAE |\n|---|---|---|---|")
    for v in views:
        vq = data.read_tsv_map(qdir / "views" / f"{v}.tsv") if (qdir / "views" / f"{v}.tsv").is_file() else {}
        same = [q for q in vq if q in sae_q and " ".join(vq[q].split()) == " ".join(sae_q[q].split())]
        checked, differing = 0, []
        for s in systems:
            if (root / v / f"{s}.run").is_file():
                checked += 1
                a, b = data.read_run(root / v / f"{s}.run"), data.read_run(root / "sae" / f"{s}.run")
                differing += [f"{s}:{q}" for q in same if a.get(q) != b.get(q)]
        problems += [f"{v}: {len(differing)} unchanged-query lists differ from SAE"] if differing else []
        print(f"| {v} | {len(same)} | {checked} | {len(differing)}{' (' + ', '.join(differing[:5]) + ')' if differing else ''} |")
    print("\nProblems: " + ("; ".join(problems) if problems else "none"))
    return 1 if args.strict and problems else 0


if __name__ == "__main__":
    sys.exit(main())
