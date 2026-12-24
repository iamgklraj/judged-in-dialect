"""Export a TREC Deep Learning passage test set to the plain files the pipeline reads
(``data.source: files``):

    IR_DATASETS_HOME=data/raw/ir_datasets .venv/bin/python scripts/prepare_trec_dl.py \
        msmarco-passage/trec-dl-2019/judged data/processed/trec-dl-2019

writes ``queries.tsv`` (judged queries only), ``qrels.txt`` (TREC format, NIST grades
0-3), ``passages.tsv`` (only the judged passages) and ``manifest.json`` (counts,
checksums, versions).

Data terms: the TREC DL queries and NIST qrels are distributed by NIST for research;
the MS MARCO passage collection is Microsoft's, for non-commercial research use. Neither
is redistributed by this repository -- data/processed/ and data/raw/ are git-ignored.

ir_datasets downloads the MS MARCO passage collection (~1 GB archive) on first use
into $IR_DATASETS_HOME. The collection is streamed once and only the judged passages
are kept, so no full docstore is built.
"""

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clean(text: str) -> str:
    return " ".join(str(text).split())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("dataset", help="ir_datasets id, e.g. msmarco-passage/trec-dl-2019/judged")
    ap.add_argument("out", type=Path, help="output folder, e.g. data/processed/trec-dl-2019")
    ap.add_argument("--collection", default="msmarco-passage", help="ir_datasets id of the passage collection")
    args = ap.parse_args(argv)

    import ir_datasets

    started = time.time()
    ds = ir_datasets.load(args.dataset)
    qrels = {}
    for r in ds.qrels_iter():
        qrels.setdefault(str(r.query_id), {})[str(r.doc_id)] = int(r.relevance)
    queries = {str(q.query_id): clean(q.text) for q in ds.queries_iter() if str(q.query_id) in qrels}
    missing_q = sorted(set(qrels) - set(queries))
    if missing_q:
        print(f"warning: {len(missing_q)} judged queries have no text: {missing_q[:5]}", file=sys.stderr)
    need = {d for docs in qrels.values() for d in docs}
    print(f"{args.dataset}: {len(queries)} judged queries, {sum(map(len, qrels.values()))} qrels, "
          f"{len(need)} distinct judged passages", flush=True)

    passages, seen = {}, 0
    for doc in ir_datasets.load(args.collection).docs_iter():
        seen += 1
        if doc.doc_id in need:
            passages[doc.doc_id] = clean(doc.text)
            if len(passages) == len(need):
                break
        if seen % 1_000_000 == 0:
            print(f"  streamed {seen:,} passages, kept {len(passages):,}", flush=True)
    lost = sorted(need - set(passages))
    if lost:
        print(f"warning: {len(lost)} judged passages not found in {args.collection}: {lost[:5]}", file=sys.stderr)

    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    (out / "queries.tsv").write_text("".join(f"{q}\t{t}\n" for q, t in sorted(queries.items())), encoding="utf-8")
    (out / "qrels.txt").write_text("".join(f"{q} 0 {d} {g}\n" for q in sorted(qrels)
                                           for d, g in sorted(qrels[q].items())), encoding="utf-8")
    (out / "passages.tsv").write_text("".join(f"{d}\t{t}\n" for d, t in sorted(passages.items())), encoding="utf-8")
    grades = {}
    for docs in qrels.values():
        for g in docs.values():
            grades[g] = grades.get(g, 0) + 1
    manifest = {
        "dataset": args.dataset, "collection": args.collection,
        "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ir_datasets_version": getattr(ir_datasets, "__version__", "?"),
        "queries": len(queries), "qrels": sum(map(len, qrels.values())), "passages": len(passages),
        "passages_missing": len(lost), "grade_counts": dict(sorted(grades.items())),
        "collection_passages_streamed": seen, "elapsed_s": round(time.time() - started, 1),
        "sha256": {f: sha256(out / f) for f in ("queries.tsv", "qrels.txt", "passages.tsv")},
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
