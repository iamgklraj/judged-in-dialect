#!/usr/bin/env python
"""RQ2's measured dialect gaps, and RQ3's gap target, on the human-validated rewrites (analysis plan
amendment 1, section 2), from a saved RQ2 run.

    python scripts/rq2_human_gaps.py results/full-rq2-a3/<ts> \\
        --human-labels data/processed/trec-dl-2019-2020/meaning_check/human_labels.csv

What amendment 1 (docs/preregistration-amendment-2026-10-16.md) specifies, and this script implements:
  section 2, RQ2:  "Gaps. All five label conditions, on human-validated rewrites, with query-bootstrap CIs."
  section 2, RQ3:  "Estimands: each system's mean NIST nDCG@10, and its gap."
  section 1, A2:   "Raters. The author labels all 390 variety rewrites, and their matched controls, as same
                   need, changed or unsure."
The paper (paper/main.tex, "Measures for RQ2") words the gap as: "A system's gap on a variety is its mean
nDCG@10 on the original queries minus that on the rewritten ones, over the human-validated rewrites".

Why a script. The RQ2 runs (configs/full_rq2.yaml, full_rq2_null.yaml) were configured before amendment 1,
with the LLM meaning filter, and the pipeline applies ``human_labels`` only to RQ1's rq1_did. Their
rq2_gaps.csv, and the gap target of their rq3_ppi.csv, therefore cover every rewrite that the LLM filter
kept, and the queries a variety left unchanged. The implementation note is
docs/amendment-1-rq2-implementation-notes-2026-10-21.md.

The rewrites analysed. Per variety, the queries whose variety rewrite:
  1. changed the query;
  2. the author labelled same need ('yes'). The pipeline's own rule (pipeline._human_labels) is used:
     blank and 'unsure' are not labels, and a label of another text is stale and ignored. The matched
     control is not required: RQ2 never reads it;
  3. was judged by the run, i.e. its filter kept it. A rewrite the run's filter dropped has no judge
     label under the variety view, so it cannot enter the judge conditions. To keep the five
     conditions on the same queries, it leaves all of them, and queries.csv counts it.
Queries a variety left unchanged are not rewrites, so they are not analysed. RQ2's other analyses
(orderings, significance, the noise floor) and RQ3's system_mean target do not depend on this rule:
they stay those of the run.

Statistics. The pipeline's own functions on the run's labels and settings (seed, n_boot, n_perm, alpha,
fdr_q, k): analysis.rq2_gaps (paired query-bootstrap CI and permutation p per variety x system x judge x
condition, BH within judge x condition), analysis.gap_inflation, and analysis.rq3_ppi for the gap target
with the run's ppi section. The system runs come through pipeline._runs, as in the run.

Check. With --no-human-labels the script analyses the run's own kept rewrites, so its rq2_gaps.csv must
equal the run's. Unless --no-check is given, the script also makes that unrestricted computation and
compares it with the run's rq2_gaps.csv. Only the agreement is reported.

Writes results/rq2-human-gaps/<UTC timestamp>/:
  rq2_gaps.csv           the pipeline's columns (view, system, judge, condition, queries, ndcg_sae,
                         ndcg_variant, gap, ci_lo, ci_hi, p, p_bh), on the analysed rewrites
  rq2_gap_inflation.csv  analysis.gap_inflation of those gaps (the judge's own contribution)
  rq3_ppi.csv            analysis.rq3_ppi, target gap only, if the run has a ppi section
  queries.csv            per variety: queries, rewrites (changed), the author's labels (same need,
                         changed, unsure, unlabelled), stale labels, validated rewrites the run's filter
                         dropped, and the analysed queries
  summary.md
It makes no model call and prints only the output folder.
"""

import argparse
import dataclasses
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(PROJECT / "vendor"))

from researchkit import RunDir, read_jsonl  # noqa: E402

from p01_dialect_llm_judges import analysis, data, dialects, pipeline  # noqa: E402


def _script(name: str):
    """A sibling script as a module (under a private name, so nothing else on sys.path is shadowed)."""
    spec = importlib.util.spec_from_file_location(f"_rq2_human_gaps_{name}", PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rs = _script("rq1_secondary")      # load_run
ORIGINAL = "sae"
GAP_KEYS = ["view", "system", "judge", "condition"]
GAP_VALUES = ["queries", "ndcg_sae", "ndcg_variant", "gap", "ci_lo", "ci_hi", "p", "p_bh"]
QUERY_COLUMNS = ["view", "queries", "rewritten", "same_need", "changed_need", "unsure", "unlabelled",
                 "stale_ignored", "validated_not_judged", "analysed"]


# ---------------------------------------------------------------- the run

def load_records(run: Path) -> list:
    """The run's variants.jsonl as VariantRecords (with the run's filter decisions)."""
    fields = {f.name for f in dataclasses.fields(dialects.VariantRecord)}
    return [dialects.VariantRecord(**{k: v for k, v in r.items() if k in fields})
            for r in read_jsonl(Path(run) / "variants.jsonl")]


def load_rq2_run(run: Path) -> dict:
    """What RQ2's gap analysis needs from a saved run: config, records, views, judge labels, the NIST
    labels, the system runs (pipeline._runs, as the pipeline loaded them) and the evaluation settings."""
    r = rs.load_run(run)
    cfg = r["cfg"]
    if not cfg.get("pool"):
        raise SystemExit(f"{run}: not an RQ2 run (its config has no pool section)")
    seed = int(cfg.get("seed", 0))
    data_cfg = dict(cfg.get("data") or {})
    if data_cfg.get("source") == "files":
        data_cfg.pop("docs", None)                  # passage texts are not needed: labels come from the run
    coll = data.load_collection(data_cfg, seed=seed)
    runs = pipeline._runs(cfg.get("data") or {}, coll, r["views"], seed)
    if not runs.get(ORIGINAL):
        raise SystemExit(f"{run}: no system runs for the original queries")
    ev = {**pipeline.EVAL_DEFAULTS, **(cfg.get("evaluation") or {}), "seed": seed}
    return {"path": Path(run), "cfg": cfg, "records": load_records(run), "views": r["views"],
            "labels": r["labels"], "qrels": coll.qrels, "queries": coll.queries, "runs": runs, "ev": ev}


# ---------------------------------------------------------------- the human-validated rewrites

def human_labels(path: Path, records: list) -> "tuple[dict, dict]":
    """{(qid, view): same need?} by the pipeline's rule (blank and unsure left out; a label of another
    text is stale), checked against every rewrite's text, the dropped ones included."""
    every = dialects.Views([dataclasses.replace(r, kept=True) for r in records])
    info = {}
    labels = pipeline._human_labels(str(path), every, info)
    return labels, info["human_labels"]


def stale_keys(path: Path, records: list) -> set:
    """(qid, view) whose label names another text than the rewrite's (the pipeline ignores them)."""
    text = {(r.qid, r.view): r.text for r in records}
    out = set()
    for row in data.read_human_labels(path):
        given, current = (row.get("text") or "").strip(), text.get((row["qid"], row["view"]))
        if given and current is not None and " ".join(given.lower().split()) != " ".join(current.lower().split()):
            out.add((row["qid"], row["view"]))
    return out


def gap_queries(views, qrels: dict, runs: dict, view: str) -> list:
    """The queries analysis.rq2_gaps analyses for ``view``: NIST-labelled, with a kept text under the
    view and the original, and ranked by every system of both runs (its own rule, restated)."""
    sae_runs, v_runs = runs.get(ORIGINAL) or {}, runs.get(view) or {}
    systems = sorted(set(sae_runs) & set(v_runs))
    if not systems:
        return []
    return [q for q in sorted(qrels) if views.get(q, view) is not None and views.get(q, ORIGINAL) is not None
            and all(q in sae_runs[s] and q in v_runs[s] for s in systems)]


def restrict(records: list, human: "dict | None", path: "Path | None" = None) -> "tuple[dialects.Views, pd.DataFrame]":
    """The views of the analysed rewrites, and the per-variety label counts of queries.csv (the
    ``analysed`` column is filled by ``count_analysed``). With ``human`` None, the run's own views:
    every rewrite its filter kept, and the unchanged queries."""
    raw = {}
    if path is not None:
        for row in data.read_human_labels(path):
            raw[(row["qid"], row["view"])] = row["same_need"]
    stale = stale_keys(path, records) if path is not None else set()
    out, counts = [], {}
    for r in records:
        if r.kind != "variety":
            out.append(r)
            continue
        c = counts.setdefault(r.view, dict.fromkeys(QUERY_COLUMNS[1:], 0))
        c["queries"] += 1
        keep = r.kept
        if r.changed:
            c["rewritten"] += 1
            label = raw.get((r.qid, r.view), "") if (r.qid, r.view) not in stale else ""
            c["stale_ignored"] += (r.qid, r.view) in stale
            c[{"yes": "same_need", "no": "changed_need", "unsure": "unsure"}.get(label, "unlabelled")] += 1
            if human is not None:
                validated = human.get((r.qid, r.view)) is True
                c["validated_not_judged"] += validated and not r.kept
                keep = r.kept and validated
        elif human is not None:
            keep = False                                   # not a rewrite
        out.append(dataclasses.replace(r, kept=keep))
    table = pd.DataFrame([{"view": v, **c} for v, c in counts.items()], columns=QUERY_COLUMNS)
    return dialects.Views(out), table


def count_analysed(queries: pd.DataFrame, views, run: dict) -> pd.DataFrame:
    """Fill queries.csv's ``analysed``: the queries rq2_gaps analyses per variety."""
    q = queries.copy()
    q["analysed"] = [len(gap_queries(views, run["qrels"], run["runs"], v)) for v in q["view"]]
    return q


# ---------------------------------------------------------------- the analyses

def gap_tables(run: dict, views, n_boot: int, n_perm: int) -> "tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame | None]":
    """(rq2_gaps, rq2_gap_inflation, rq3_ppi gap target) on ``views``, with the run's labels and settings."""
    ev = {**run["ev"], "n_boot": n_boot, "n_perm": n_perm}
    gaps, gap_pq = analysis.rq2_gaps(run["labels"], run["qrels"], run["runs"], views, ev)
    ppi = analysis.rq3_ppi({}, gap_pq, ev, run["cfg"]["ppi"]) if run["cfg"].get("ppi") and gap_pq else None
    return gaps, analysis.gap_inflation(gaps), ppi


def reproduces(mine: pd.DataFrame, run_dir: Path) -> str:
    """Whether the unrestricted recomputation equals the run's rq2_gaps.csv (keys, query counts, values)."""
    path = Path(run_dir) / "rq2_gaps.csv"
    if not path.is_file():
        return "not compared: the run has no rq2_gaps.csv"
    theirs = pd.read_csv(path, keep_default_na=False, na_values=[""], float_precision="round_trip")
    a, b = mine.set_index(GAP_KEYS).sort_index(), theirs.set_index(GAP_KEYS).sort_index()
    if list(a.index) != list(b.index):
        return f"MISMATCH: {len(a)} recomputed rows, {len(b)} in the run"
    worst = 0.0
    for col in GAP_VALUES:
        x, y = a[col].astype(float).values, b[col].astype(float).values
        if not np.array_equal(np.isnan(x), np.isnan(y)):
            return f"MISMATCH in {col}: missing values differ"
        ok = ~np.isnan(x)
        worst = max(worst, float(np.max(np.abs(x[ok] - y[ok]))) if ok.any() else 0.0)
    return "yes: every row of the run's rq2_gaps.csv is reproduced" if worst <= 1e-9 else \
        f"MISMATCH: largest difference {worst:.3g}"


# ---------------------------------------------------------------- summary.md

def summary_markdown(info: dict, queries: pd.DataFrame, gaps: pd.DataFrame, ppi) -> str:
    md, parts = pipeline._md_table, ["# RQ2 gaps and RQ3's gap target on the human-validated rewrites\n\n"]
    parts.append("Analysis plan amendment 1, section 2: \"Gaps. All five label conditions, on human-validated "
                 "rewrites, with query-bootstrap CIs.\" Implementation note: "
                 "docs/amendment-1-rq2-implementation-notes-2026-10-21.md.\n")
    if info["simulated"]:
        parts.append("\n> **Simulated run** (synthetic data and/or `mock` judges). These numbers only show that the "
                     "analysis works; they say nothing about real LLM judges.\n")
    parts.append(f"\n- source run: `{info['run']}` ({info['name']}); judges: {', '.join(info['judges'])}\n")
    h = info.get("human")
    if h:
        parts.append(f"- human labels: `{h['path']}`: {h['labels']} labels, {h['same_need']} same need, "
                     f"{h['stale_ignored']} ignored as stale\n- analysed: per variety, the rewrites that changed the "
                     "query, that the author labelled same need, and that the run judged (its filter kept them)\n")
    else:
        parts.append("- human labels: none (--no-human-labels): the run's own kept rewrites. This is not the "
                     "confirmatory rule; it checks the computation.\n")
    parts.append(f"- statistics: the run's settings ({info['n_boot']:,} bootstrap resamples, {info['n_perm']:,} "
                 f"permutations, seed {info['seed']}); BH within judge x condition\n"
                 f"- the unrestricted recomputation reproduces the run's rq2_gaps.csv: {info['reproduced']}\n")
    parts += ["\n## Queries per variety\n\n", md(queries, QUERY_COLUMNS)]
    if len(gaps):
        mean_gap = gaps.groupby(["view", "judge", "condition"], as_index=False, sort=False).agg(
            queries=("queries", "first"), gap=("gap", "mean"))
        parts += ["\n## Measured gap in nDCG@10, mean over systems\n\n"
                  "Per system, with CIs and BH-adjusted p, in `rq2_gaps.csv`.\n\n",
                  md(mean_gap, ["view", "judge", "condition", "queries", "gap"])]
    if ppi is not None and len(ppi):
        parts += ["\n## RQ3: prediction-powered estimate of the gap\n\n",
                  md(ppi, ["judge", "view", "condition", "n_labeled", "method", "coverage", "nominal", "width",
                           "mean_abs_bias"])]
    parts.append("\nFiles: " + ", ".join(f"`{f}`" for f in info["files"]) + ".\n")
    return "".join(parts)


# ---------------------------------------------------------------- command line

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", type=Path, help="a saved RQ2 run (config.yaml, variants.jsonl, judgments.jsonl)")
    human_arg = ap.add_mutually_exclusive_group(required=True)
    human_arg.add_argument("--human-labels", type=Path, help="the author's labels (human_labels.csv, from "
                                                             "scripts/make_meaning_sheet.py --load)")
    human_arg.add_argument("--no-human-labels", action="store_true",
                           help="analyse the run's own kept rewrites (reproduces its rq2_gaps.csv; a check)")
    ap.add_argument("--no-check", action="store_true", help="skip the unrestricted recomputation and its comparison")
    ap.add_argument("--n-boot", type=int, help="bootstrap resamples (default: the run's)")
    ap.add_argument("--n-perm", type=int, help="permutations (default: the run's)")
    ap.add_argument("--results-dir", default="results", help="outputs go to <results-dir>/rq2-human-gaps/<UTC>/")
    args = ap.parse_args(argv)

    run = load_rq2_run(args.run)
    n_boot = int(args.n_boot or run["ev"]["n_boot"])
    n_perm = int(args.n_perm or run["ev"]["n_perm"])
    human, loaded = (None, None)
    if args.human_labels:
        if not args.human_labels.is_file():
            raise SystemExit(f"--human-labels {args.human_labels}: no such file")
        human, loaded = human_labels(args.human_labels, run["records"])
    views, queries = restrict(run["records"], human, args.human_labels)
    queries = count_analysed(queries, views, run)
    gaps, inflation, ppi = gap_tables(run, views, n_boot, n_perm)
    reproduced = "not checked (--no-check)"
    if not args.no_check:
        unrestricted = gaps if human is None else gap_tables(run, run["views"], n_boot, n_perm)[0]
        same_settings = (n_boot, n_perm) == (int(run["ev"]["n_boot"]), int(run["ev"]["n_perm"]))
        reproduced = reproduces(unrestricted, args.run) if same_settings else \
            "not compared: --n-boot or --n-perm differ from the run's"

    out = RunDir(args.results_dir, "rq2-human-gaps", {
        "analysis": "rq2_human_gaps", "source_run": str(args.run),
        "human_labels": str(args.human_labels) if args.human_labels else None,
        "n_boot": n_boot, "n_perm": n_perm, "seed": int(run["ev"]["seed"]), "alpha": float(run["ev"]["alpha"]),
        "fdr_q": float(run["ev"]["fdr_q"]), "k": int(run["ev"]["k"]), "ppi": run["cfg"].get("ppi"),
        "amendment": "docs/preregistration-amendment-2026-10-16.md, section 2 (RQ2 gaps; RQ3 gap target)"})
    files = []
    for name, df in (("rq2_gaps.csv", gaps), ("rq2_gap_inflation.csv", inflation), ("rq3_ppi.csv", ppi),
                     ("queries.csv", queries)):
        if df is not None and len(df):
            df.to_csv(out.file(name), index=False)
            files.append(name)
    files.append("summary.md")
    info = {"run": str(args.run), "name": run["cfg"].get("name"), "simulated": pipeline._is_simulated(run["cfg"]),
            "judges": list(run["labels"]), "human": {**loaded, "path": str(args.human_labels)} if loaded else None,
            "n_boot": n_boot, "n_perm": n_perm, "seed": int(run["ev"]["seed"]), "reproduced": reproduced,
            "files": files}
    out.file("summary.md").write_text(summary_markdown(info, queries, gaps, ppi), encoding="utf-8")
    print(f"-> {out.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
