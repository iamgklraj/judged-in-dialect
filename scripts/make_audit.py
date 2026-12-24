"""Stratified sample of rewrites for the author's meaning-preservation audit, and its scoring.

    python3 scripts/make_audit.py data/processed/trec-dl-2019-2020            # write the sample
    python3 scripts/make_audit.py data/processed/trec-dl-2019-2020 --llm ollama:mistral-nemo:12b
    python3 scripts/make_audit.py data/processed/trec-dl-2019-2020 --score    # after labelling

Writes ``<dir>/audit/audit.csv``: 10% of the rewritten (query, variety) pairs, at least 8 per
variety, drawn with a fixed seed, in random order, without the variety name (so the
label is about meaning, not about who is said to speak this way). The author fills
``same_need`` with yes / no / unsure (and optional ``notes``). ``--score`` compares those
labels with each automatic filter's decision (lexical overlap; the LLM equivalence check
when ``<dir>/audit/llm_filter.jsonl`` exists) and prints Cohen's kappa -- the filter that
agrees best becomes the primary one (docs/plan.md).

``--llm SPEC`` writes ``llm_filter.jsonl``: the LLM equivalence filter's decision on every
audit item, through the study's LLM cache (so the full run reuses them). Run it before
labelling -- the decisions are fixed before any human label exists -- and do not open the
file (or ``audit_key.json``) while labelling.
"""

import argparse
import csv
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "vendor"))

from p01_dialect_llm_judges.filters import LexicalOverlapFilter, build_filter  # noqa: E402

VARIETIES = ("aave", "indian", "singapore", "nigerian", "appalachian", "chicano")


def load(d: Path):
    queries = {q.strip(): t.strip() for q, t in
               (line.split("\t", 1) for line in (d / "queries.tsv").read_text(encoding="utf-8").splitlines())}
    rows = [json.loads(line) for line in (d / "variants_multivalue.jsonl").read_text(encoding="utf-8").splitlines()]
    return queries, rows


def sample(d: Path, share: float = 0.10, floor: int = 8, seed: int = 0) -> Path:
    queries, rows = load(d)
    rng = random.Random(seed)
    picked = []
    for v in VARIETIES:
        pool = sorted((r for r in rows if r["view"] == v and r["text"].lower() != queries[r["qid"]].lower()),
                      key=lambda r: r["qid"])
        k = min(len(pool), max(floor, round(share * len(pool))))
        picked += rng.sample(pool, k)
    rng.shuffle(picked)
    out = d / "audit"
    out.mkdir(exist_ok=True)
    path = out / "audit.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["item", "original_query", "rewritten_query", "same_need", "notes"])
        for i, r in enumerate(picked, 1):
            w.writerow([i, queries[r["qid"]], r["text"], "", ""])
    key = [{"item": i, "qid": r["qid"], "view": r["view"], "features": r["features"]} for i, r in enumerate(picked, 1)]
    (out / "audit_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(f"{len(picked)} items -> {path} (key: {out / 'audit_key.json'})")
    return path


def llm_decisions(d: Path, spec: str, cache_path: str = ".cache/p01/llm.sqlite", seed: int = 0) -> Path:
    """The LLM equivalence filter's keep/drop decision on every audit item (blind to labels)."""
    from researchkit import Cache

    queries, rows = load(d)
    text = {(r["qid"], r["view"]): r["text"] for r in rows}
    out = d / "audit"
    key = json.loads((out / "audit_key.json").read_text())
    filt = build_filter({"kind": "llm", "spec": spec, "max_tokens": 8, "seed": seed}, cache=Cache(cache_path))
    path = out / "llm_filter.jsonl"
    with path.open("w", encoding="utf-8") as f:
        for k in key:
            res = filt.check(queries[k["qid"]], text[(k["qid"], k["view"])])
            f.write(json.dumps({"item": k["item"], "keep": res.keep, "reason": res.reason, "spec": spec}) + "\n")
    print(f"{len(key)} LLM filter decisions ({spec}) -> {path}")
    return path


def kappa(a, b) -> float:
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in set(a) | set(b))
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def score(d: Path) -> None:
    queries, _ = load(d)
    out = d / "audit"
    key = {k["item"]: k for k in json.loads((out / "audit_key.json").read_text())}
    labels = {}
    with (out / "audit.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            lab = row["same_need"].strip().lower()
            if lab in ("yes", "no"):
                labels[int(row["item"])] = (lab == "yes", row["rewritten_query"])
    if not labels:
        raise SystemExit("no yes/no labels in audit.csv yet")
    lex = LexicalOverlapFilter(0.6)
    human = [labels[i][0] for i in sorted(labels)]
    lexical = [lex.check(queries[key[i]["qid"]], labels[i][1]).keep for i in sorted(labels)]
    print(f"{len(labels)} labelled items; audit says same need for {sum(human)}")
    print(f"lexical filter: agreement {sum(h == x for h, x in zip(human, lexical)) / len(human):.3f}, "
          f"kappa {kappa(human, lexical):.3f}")
    llm_path = out / "llm_filter.jsonl"
    if llm_path.exists():
        llm = {int(r["item"]): bool(r["keep"]) for r in map(json.loads, llm_path.read_text().splitlines())}
        both = [i for i in sorted(labels) if i in llm]
        h, m = [labels[i][0] for i in both], [llm[i] for i in both]
        print(f"LLM filter ({len(both)} items): agreement {sum(x == y for x, y in zip(h, m)) / len(h):.3f}, kappa {kappa(h, m):.3f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("dir", type=Path)
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--llm", metavar="SPEC", help="write the LLM filter's decisions on the audit items")
    args = ap.parse_args()
    if args.llm:
        llm_decisions(args.dir, args.llm)
    elif args.score:
        score(args.dir)
    else:
        sample(args.dir)
