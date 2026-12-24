"""Passage text for the RQ2 judging pools: every passage in a system's top-``depth`` for any
query view that passages.tsv lacks (passages NIST never judged), read from the same prebuilt
Pyserini index the runs were retrieved from.

    JAVA_HOME=/opt/miniconda3/envs/p01-pyserini/lib/jvm /opt/miniconda3/envs/p01-pyserini/bin/python \\
        scripts/export_pool_passages.py data/runs data/processed/trec-dl-2019-2020 --depth 10

Writes into the data directory:
- ``pool_passages.tsv``: the passages that were missing (docid<TAB>text, whitespace collapsed
  as in passages.tsv).
- ``passages_with_pool.tsv``: passages.tsv followed by pool_passages.tsv, which is
  ``data.docs`` for configs/full_rq2.yaml.
- ``pool_passages.json``: counts, index, depth and checksums.

The judged passages keep their ir_datasets text. Only passages absent from passages.tsv are
taken from the index.
"""

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(PROJECT / "scripts"))

from p01_dialect_llm_judges.data import build_pool, load_runs_dir, read_tsv_map  # noqa: E402  (stdlib only)

VIEWS = ("sae", "aave", "indian", "singapore", "nigerian", "appalachian", "chicano")


def missing_pool_docids(runs: dict, depth: int, known) -> list:
    """Docids in any system's top-``depth`` of any view that are not in ``known``."""
    pooled = set()
    for systems in runs.values():
        for docs in build_pool(systems, depth).values():
            pooled.update(docs)
    return sorted(pooled - set(known))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("runs_dir", type=Path)
    ap.add_argument("data_dir", type=Path)
    ap.add_argument("--depth", type=int, default=10)
    ap.add_argument("--index", default="msmarco-v1-passage")
    ap.add_argument("--xmx", default="4g")
    args = ap.parse_args(argv)

    runs = load_runs_dir(args.runs_dir, VIEWS)
    known = read_tsv_map(args.data_dir / "passages.tsv")
    missing = missing_pool_docids(runs, args.depth, known)
    print(f"{len(missing)} pooled passages (depth {args.depth}, {len(runs)} views) lack text", flush=True)

    import make_runs                                        # pyserini env only
    searcher = make_runs.open_searcher(args.index, args.xmx)
    texts = make_runs.passage_texts(searcher, missing)
    pool_path = args.data_dir / "pool_passages.tsv"
    pool_path.write_text("".join(f"{d}\t{' '.join(texts[d].split())}\n" for d in missing), encoding="utf-8")
    combined = args.data_dir / "passages_with_pool.tsv"
    combined.write_text((args.data_dir / "passages.tsv").read_text(encoding="utf-8") + pool_path.read_text(encoding="utf-8"),
                        encoding="utf-8")
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    meta = {"created": datetime.now(timezone.utc).isoformat(timespec="seconds"), "index": args.index,
            "depth": args.depth, "views": sorted(runs), "systems": {v: sorted(s) for v, s in runs.items()},
            "judged_passages": len(known), "pool_only_passages": len(missing),
            "files": {pool_path.name: sha(pool_path), combined.name: sha(combined)}}
    (args.data_dir / "pool_passages.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"wrote {pool_path} ({len(missing)}) and {combined} ({len(known) + len(missing)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
