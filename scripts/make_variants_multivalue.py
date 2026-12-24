"""Multi-VALUE English-variety rewrites of queries, for ``backend: file`` varieties.

Multi-VALUE (Ziems et al., ACL 2023; ``pip install value-nlp``) pins spaCy 3.7, stanza 1.8
and a pre-2.6 PyTorch, so it runs in its own environment (see data/README.md):

    /opt/miniconda3/envs/p01-multivalue/bin/python scripts/make_variants_multivalue.py \\
        data/processed/trec-dl-2019/queries.tsv data/processed/trec-dl-2019/variants_multivalue.jsonl \\
        --dialect aave=AfricanAmericanVernacular --dialect indian=IndianDialect \\
        --dialect singapore=ColloquialSingaporeDialect --feature zero_plural

writes one JSONL row per (query, view). ``--dialect view=ClassName`` uses a whole variety;
``--feature name`` applies that single Multi-VALUE feature (probability 1) as the view
``feat:<name>``, for single-feature ablations:

    {"qid", "view", "text", "features", "dialect_class", "seed", "multivalue_version", "error"}

Multi-VALUE applies features probabilistically through Python's global ``random``; it is
re-seeded per (seed, view, qid), so a query's variant does not depend on which other
queries are in the file. Rows already present are kept, so an interrupted run resumes.
A query the transformer fails on gets its original text and an ``error`` message (it
then counts as unchanged and is never judged as a variant).
"""

import argparse
import json
import random
import sys
import time
from importlib import metadata
from pathlib import Path


def read_queries(path: Path) -> dict:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        qid, sep, text = line.partition("\t")
        if sep:
            out[qid.strip()] = text.strip()
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("queries", type=Path, help="qid<TAB>text")
    ap.add_argument("out", type=Path, help="JSONL output (appended to, resumable)")
    ap.add_argument("--dialect", action="append", default=[],
                    help="view=ClassName, a class in multivalue.Dialects (repeatable)")
    ap.add_argument("--feature", action="append", default=[],
                    help="a single Multi-VALUE feature name, written as view feat:<name> (repeatable)")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args(argv)

    from multivalue import Dialects

    version = metadata.version("value-nlp")
    queries = read_queries(args.queries)
    done = set()
    if args.out.exists():
        for line in args.out.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                done.add((row["qid"], row["view"]))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if not args.dialect and not args.feature:
        raise SystemExit("give at least one --dialect or --feature")
    jobs = []
    for item in args.dialect:
        view, sep, cls_name = item.partition("=")
        if not sep or not hasattr(Dialects, cls_name):
            raise SystemExit(f"--dialect must be view=ClassName with a class in multivalue.Dialects: {item!r}")
        jobs.append((view, cls_name, lambda c=cls_name: getattr(Dialects, c)()))
    for feat in args.feature:
        jobs.append((f"feat:{feat}", f"DialectFromFeatureList[{feat}]",
                     lambda f=feat: Dialects.DialectFromFeatureList(feature_list=[f])))
    with args.out.open("a", encoding="utf-8") as f:
        for view, cls_name, make in jobs:
            todo = [q for q in queries if (q, view) not in done]
            if not todo:
                print(f"{view}: all {len(queries)} queries done", flush=True)
                continue
            t0 = time.time()
            dialect = make()
            print(f"{view} ({cls_name}): loaded in {time.time() - t0:.0f} s; {len(todo)} queries", flush=True)
            changed = errors = 0
            for n, qid in enumerate(todo, 1):
                text = queries[qid]
                random.seed(f"{args.seed}|{view}|{qid}")
                row = {"qid": qid, "view": view, "dialect_class": cls_name, "seed": args.seed,
                       "multivalue_version": version, "error": None}
                try:
                    out = dialect.transform(text)
                    rules = dialect.executed_rules or {}
                    feats = sorted({str(r.get("type", "?")) for r in rules.values()}) if isinstance(rules, dict) else []
                    row.update(text=" ".join(str(out).split()), features=feats)
                except Exception as e:                      # one bad parse must not stop the run
                    row.update(text=text, features=[], error=f"{type(e).__name__}: {e}"[:300])
                    errors += 1
                changed += int(row["text"].lower() != text.lower())
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                if n % 25 == 0:
                    print(f"  {view}: {n}/{len(todo)}", flush=True)
            print(f"{view}: {changed}/{len(todo)} rewritten, {errors} errors, {time.time() - t0:.0f} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
