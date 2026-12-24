#!/usr/bin/env python
"""System runs for RQ2: BM25-family first stages and neural rerankers of the BM25 top-k.

    python scripts/make_runs.py <queries.tsv> <out_dir> --systems bm25,bm25-rm3,rr-e5-large [--depth 100]

Writes ``<out_dir>/<system>.run`` -- TREC format ``qid Q0 docid rank score tag`` with
tag = system, the top ``--depth`` passages for every query of ``queries.tsv``
(qid<TAB>text) -- and ``<out_dir>/manifest.json`` (parameters, versions, timings, SHA-256
of the queries and of each run). Needs the conda env ``p01-pyserini`` (Java 21 + Pyserini;
see data/runs/README.md); ``make runs VIEW=<view>`` calls it with that env's python.

Retrieval runs over Pyserini's prebuilt Lucene index ``msmarco-v1-passage`` (MS MARCO v1
passage corpus, 8,841,823 passages; downloaded to ~/.cache/pyserini on first use). The
rerankers rescore the ``bm25`` top ``--depth``, with passage text from the same index
(``searcher.doc(docid).raw()`` -> JSON ``contents``).

Systems (``--systems`` also takes the groups ``lexical``, ``neural`` and ``all``):

  bm25                  BM25, k1=0.9, b=0.4 (Pyserini/Anserini defaults)
  bm25-tuned            BM25, k1=0.82, b=0.68 (Pyserini's tuned values for MS MARCO passage)
  bm25-rm3              BM25 (k1=0.9, b=0.4) + RM3 at Pyserini's defaults
                        (fb_terms=10, fb_docs=10, original_query_weight=0.5)
  rr-bge-reranker-base  cross-encoder BAAI/bge-reranker-base (raw logit)
  rr-minilm-ce          cross-encoder cross-encoder/ms-marco-MiniLM-L-6-v2 (raw logit)
  rr-bge-large          bi-encoder BAAI/bge-large-en-v1.5, CLS pooling, cosine; queries carry
                        the instruction "Represent this sentence for searching relevant passages: "
  rr-e5-large           bi-encoder intfloat/e5-large-v2, mean pooling, cosine; "query: " / "passage: "
  rr-minilm-bi          bi-encoder sentence-transformers/all-MiniLM-L6-v2, mean pooling, cosine

Determinism. Lexical runs are exact (Lucene). A reranker scores each query on its own: the
query alone, then its candidates in BM25 order in fixed-size batches, fp32, model weights
pinned to a Hugging Face commit. A query's ranking therefore depends only on its text, the
model, the device and ``--batch-size`` -- an unchanged query gets the same list in every
view. Scores are written with 6 decimals and every list is put in the order trec_eval and
``data.read_run`` read it back (score descending, ties by docid descending), so the rank
column, trec_eval and the pipeline agree.

Neural models are imported lazily and loaded from the local Hugging Face cache only
(``HF_HUB_OFFLINE=1``). ``--device auto`` uses MPS when available and falls back to CPU
(``--torch-threads`` threads) if MPS runs out of memory.
"""

import argparse
import gc
import hashlib
import json
import logging
import os
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from p01_dialect_llm_judges.data import read_run, read_tsv_map  # noqa: E402  (stdlib-only module)

log = logging.getLogger("make_runs")

SCORE_DECIMALS = 6
FIRST_STAGE = "bm25"          # the rerankers rescore this system's top --depth
RM3_DEFAULTS = {"fb_terms": 10, "fb_docs": 10, "original_query_weight": 0.5}   # LuceneSearcher.set_rm3 defaults

SYSTEMS = {
    "bm25": {"kind": "lexical", "bm25": {"k1": 0.9, "b": 0.4}, "rm3": None},
    "bm25-tuned": {"kind": "lexical", "bm25": {"k1": 0.82, "b": 0.68}, "rm3": None},
    "bm25-rm3": {"kind": "lexical", "bm25": {"k1": 0.9, "b": 0.4}, "rm3": dict(RM3_DEFAULTS)},
    "rr-bge-reranker-base": {"kind": "cross", "model": "BAAI/bge-reranker-base",
                             "revision": "2cfc18c9415c912f9d8155881c133215df768a70", "max_length": 512},
    "rr-minilm-ce": {"kind": "cross", "model": "cross-encoder/ms-marco-MiniLM-L-6-v2",
                     "revision": "233902d25c440f23af6f7d6e94d2946bac0bee0a", "max_length": 512},
    "rr-bge-large": {"kind": "bi", "model": "BAAI/bge-large-en-v1.5",
                     "revision": "d4aa6901d3a41ba39fb536a557fa166f842b0e09", "pooling": "cls",
                     "query_prefix": "Represent this sentence for searching relevant passages: ",
                     "passage_prefix": "", "max_length": 512},
    "rr-e5-large": {"kind": "bi", "model": "intfloat/e5-large-v2",
                    "revision": "f169b11e22de13617baa190a028a32f3493550b6", "pooling": "mean",
                    "query_prefix": "query: ", "passage_prefix": "passage: ", "max_length": 512},
    "rr-minilm-bi": {"kind": "bi", "model": "sentence-transformers/all-MiniLM-L6-v2",
                     "revision": "c9745ed1d9f207416be6d2e6f8de32d1f16199bf", "pooling": "mean",
                     "query_prefix": "", "passage_prefix": "", "max_length": 256},
}
GROUPS = {
    "lexical": [s for s, spec in SYSTEMS.items() if spec["kind"] == "lexical"],
    "neural": [s for s, spec in SYSTEMS.items() if spec["kind"] != "lexical"],
    "all": list(SYSTEMS),
}


# ---------------------------------------------------------------- pure helpers (unit-tested)

def parse_systems(spec: str) -> list:
    """``"lexical,rr-e5-large"`` -> system names in registry order (lexical first), no duplicates."""
    names = []
    for token in (t.strip() for t in spec.split(",")):
        for name in GROUPS.get(token, [token] if token else []):
            if name not in SYSTEMS:
                raise ValueError(f"unknown system '{name}' (systems: {', '.join(SYSTEMS)}; "
                                 f"groups: {', '.join(GROUPS)})")
            if name not in names:
                names.append(name)
    if not names:
        raise ValueError("no systems given")
    order = list(SYSTEMS)
    return sorted(names, key=order.index)


def canonical_ranking(scores, depth: "int | None" = None) -> list:
    """``[(docid, score), ...]`` in the order trec_eval (and ``data.read_run``) reads a run:
    by the score as written (rounded to SCORE_DECIMALS), descending, ties broken by docid,
    descending, in string order. ``scores`` is a {docid: score} mapping or (docid, score)
    pairs; a docid seen twice keeps its first score. Truncated to ``depth`` after ordering."""
    pairs = scores.items() if hasattr(scores, "items") else scores
    kept = {}
    for docid, score in pairs:
        value = float(score)
        if value != value or value in (float("inf"), float("-inf")):
            raise ValueError(f"non-finite score {score!r} for docid {docid}")
        kept.setdefault(str(docid), float(f"{value:.{SCORE_DECIMALS}f}"))
    ranked = sorted(kept.items(), key=lambda x: x[0], reverse=True)
    ranked.sort(key=lambda x: x[1], reverse=True)         # stable: keeps docid order within ties
    return ranked[:depth] if depth else ranked


def run_lines(run: dict, tag: str) -> list:
    """TREC lines for {qid: [(docid, score), ...]} (lists already in canonical order)."""
    lines = []
    for qid in sorted(run):
        lines += [f"{qid} Q0 {d} {r} {s:.{SCORE_DECIMALS}f} {tag}" for r, (d, s) in enumerate(run[qid], 1)]
    return lines


def write_run_file(path, run: dict, tag: str) -> str:
    """Write atomically (``<name>.run.tmp`` then rename, so a half-written file never matches
    ``*.run``); returns the file's SHA-256."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(run_lines(run, tag)) + "\n"
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ---------------------------------------------------------------- lexical (Pyserini / Lucene)

def open_searcher(index: str, xmx: str):
    """LuceneSearcher over a prebuilt index name or a local index directory; JVM heap <= ``xmx``."""
    java_home = Path(sys.prefix) / "lib" / "jvm"           # conda-forge openjdk in this env
    if "JAVA_HOME" not in os.environ and java_home.is_dir():
        os.environ["JAVA_HOME"] = str(java_home)
    # Pyserini >= 2.x prefers <cwd>/.cache/pyserini whenever <cwd>/.cache exists (this project
    # has one for LLM caches), which would download a second 2.2 GB copy; pin the user cache.
    os.environ.setdefault("PYSERINI_CACHE", str(Path.home() / ".cache" / "pyserini"))
    import jnius_config
    if not jnius_config.vm_running:
        jnius_config.add_options(f"-Xmx{xmx}")
    t0 = time.time()
    from pyserini.search.lucene import LuceneSearcher
    log.info("pyserini imported in %.1fs", time.time() - t0)
    t0 = time.time()
    searcher = LuceneSearcher(index) if Path(index).is_dir() else LuceneSearcher.from_prebuilt_index(index)
    if searcher is None:
        raise SystemExit(f"could not open index '{index}'")
    log.info("index %s opened in %.1fs: %d passages (%s)", index, time.time() - t0, searcher.num_docs,
             searcher.index_dir)
    return searcher


def lexical_run(searcher, queries: dict, spec: dict, hits: int, depth: int, threads: int) -> tuple:
    """{qid: [(docid, score), ...]} for one BM25-family system, plus the similarity Lucene reports."""
    searcher.set_bm25(spec["bm25"]["k1"], spec["bm25"]["b"])
    if spec["rm3"]:
        searcher.set_rm3(fb_terms=spec["rm3"]["fb_terms"], fb_docs=spec["rm3"]["fb_docs"],
                         original_query_weight=float(spec["rm3"]["original_query_weight"]))
    else:
        searcher.unset_rm3()
    qids = sorted(queries)
    results = searcher.batch_search([queries[q] for q in qids], qids, k=max(hits, depth), threads=threads)
    run = {q: canonical_ranking([(h.docid, h.score) for h in results.get(q, [])], depth) for q in qids}
    empty = [q for q in qids if not run[q]]
    if empty:
        log.warning("%d queries retrieved nothing, e.g. %s", len(empty), empty[:3])
    return run, str(searcher.get_similarity().toString())


def passage_texts(searcher, docids) -> dict:
    texts = {}
    for d in sorted(docids):
        doc = searcher.doc(d)
        if doc is None:
            raise KeyError(f"docid {d} is not in the index")
        texts[d] = json.loads(doc.raw())["contents"]
    return texts


# ---------------------------------------------------------------- neural rerankers (lazy torch)

def _pick_device(requested: str) -> str:
    import torch
    if requested == "auto":
        return "mps" if torch.backends.mps.is_available() else "cpu"
    return requested


def _is_oom(err: BaseException) -> bool:
    return "out of memory" in str(err).lower()


def _free(device: str) -> None:
    import torch
    gc.collect()
    if device == "mps":
        torch.mps.empty_cache()


def rerank(spec: dict, queries: dict, candidates: dict, texts: dict, depth: int, device: str,
           batch_size: int) -> dict:
    """{qid: [(docid, score), ...]}: ``candidates`` ({qid: [(docid, score)]}, BM25 order) rescored."""
    import torch
    from transformers import AutoModel, AutoModelForSequenceClassification, AutoTokenizer

    torch.manual_seed(0)
    t0 = time.time()
    kw = {"revision": spec["revision"], "local_files_only": True}
    tok = AutoTokenizer.from_pretrained(spec["model"], **kw)
    cls = AutoModelForSequenceClassification if spec["kind"] == "cross" else AutoModel
    model = cls.from_pretrained(spec["model"], dtype=torch.float32, **kw).to(device).eval()
    max_len = spec["max_length"]
    log.info("%s loaded on %s in %.1fs", spec["model"], device, time.time() - t0)
    t0 = time.time()

    def encode(batch):
        enc = tok(batch, padding=True, truncation=True, max_length=max_len, return_tensors="pt").to(device)
        hidden = model(**enc).last_hidden_state
        if spec["pooling"] == "cls":
            pooled = hidden[:, 0]
        else:
            mask = enc["attention_mask"].unsqueeze(-1).to(hidden.dtype)
            pooled = (hidden * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1e-9)
        return torch.nn.functional.normalize(pooled, p=2, dim=1)

    run = {}
    try:
        with torch.inference_mode():
            for n, qid in enumerate(sorted(queries), 1):
                if n % 25 == 0:
                    log.info("  %s: %d/%d queries, %.0fs", spec["model"], n, len(queries), time.time() - t0)
                docs = [d for d, _ in candidates.get(qid, [])]
                scores = {}
                if spec["kind"] == "bi" and docs:
                    q_emb = encode([spec["query_prefix"] + queries[qid]])
                for i in range(0, len(docs), batch_size):
                    chunk = docs[i:i + batch_size]
                    if spec["kind"] == "cross":
                        enc = tok([queries[qid]] * len(chunk), [texts[d] for d in chunk], padding=True,
                                  truncation=True, max_length=max_len, return_tensors="pt").to(device)
                        logits = model(**enc).logits
                        if logits.shape[-1] != 1:
                            raise ValueError(f"{spec['model']}: expected one logit, got {tuple(logits.shape)}")
                        values = logits.view(-1)
                    else:
                        values = (encode([spec["passage_prefix"] + texts[d] for d in chunk]) @ q_emb.T).view(-1)
                    scores.update(zip(chunk, values.float().cpu().tolist()))
                run[qid] = canonical_ranking(scores, depth)
    finally:
        del model
        _free(device)
    return run


def neural_run(spec: dict, queries: dict, candidates: dict, texts: dict, depth: int, args) -> tuple:
    """(run, device actually used); MPS out-of-memory falls back to CPU when ``--device auto``."""
    import torch
    torch.set_num_threads(args.torch_threads)
    device = _pick_device(args.device)
    try:
        return rerank(spec, queries, candidates, texts, depth, device, args.batch_size), device
    except RuntimeError as err:
        if not (device == "mps" and args.device == "auto" and _is_oom(err)):
            raise
        log.warning("MPS out of memory (%s); retrying on CPU with %d threads", str(err)[:200], args.torch_threads)
    _free(device)        # outside the except block, so the failed attempt's tensors are released
    return rerank(spec, queries, candidates, texts, depth, "cpu", args.batch_size), "cpu"


# ---------------------------------------------------------------- bookkeeping

def _rel(path) -> str:
    path = Path(path).resolve()
    try:
        return str(path.relative_to(PROJECT))
    except ValueError:
        return str(path)


def load_manifest(out: Path) -> dict:
    try:
        return json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"systems": {}}


def save_manifest(out: Path, manifest: dict) -> None:
    tmp = out / "manifest.json.tmp"
    tmp.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, out / "manifest.json")


def is_current(out: Path, manifest: dict, name: str, settings: dict) -> bool:
    """The run file exists, is unchanged, and was made from the same queries and settings."""
    entry = manifest.get("systems", {}).get(name)
    path = out / f"{name}.run"
    return bool(entry and path.is_file() and entry.get("settings") == settings
                and entry.get("file_sha256") == sha256_file(path))


def env_versions(searcher) -> dict:
    from importlib import metadata

    from jnius import autoclass
    system, runtime = autoclass("java.lang.System"), autoclass("java.lang.Runtime")
    import pyserini
    jars = sorted(p.name for p in (Path(pyserini.__file__).parent / "resources" / "jars").glob("anserini-*-fatjar.jar"))
    return {"python": platform.python_version(), "platform": platform.platform(),
            "pyserini": metadata.version("pyserini"), "anserini_jar": jars,
            "java": f"{system.getProperty('java.version')} ({system.getProperty('java.vendor')})",
            "jvm_max_heap_mb": int(runtime.getRuntime().maxMemory() // (1024 * 1024))}


def torch_versions() -> dict:
    from importlib import metadata
    return {"torch": metadata.version("torch"), "transformers": metadata.version("transformers")}


# ---------------------------------------------------------------- main

def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("queries", help="qid<TAB>text file (one query view)")
    p.add_argument("out_dir", help="writes <out_dir>/<system>.run and manifest.json")
    p.add_argument("--systems", required=True, help="comma-separated names or groups (lexical, neural, all)")
    p.add_argument("--depth", type=int, default=100, help="passages per query in each run (default 100)")
    p.add_argument("--hits", type=int, default=1000,
                   help="first-stage hits fetched before ordering and truncating to --depth (default 1000)")
    p.add_argument("--index", default="msmarco-v1-passage", help="prebuilt index name or index directory")
    p.add_argument("--threads", type=int, default=4, help="Lucene search threads (default 4)")
    p.add_argument("--xmx", default="4g", help="JVM max heap (default 4g)")
    p.add_argument("--device", choices=["auto", "mps", "cpu"], default="auto", help="neural device (default auto)")
    p.add_argument("--batch-size", type=int, default=32, help="passages per neural batch (default 32)")
    p.add_argument("--torch-threads", type=int, default=6, help="CPU threads for torch (default 6)")
    p.add_argument("--skip-existing", action="store_true",
                   help="skip systems whose run is current (same queries, settings, unchanged file)")
    return p.parse_args(argv)


def main(argv=None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s",
                        datefmt="%Y-%m-%dT%H:%M:%S")
    args = parse_args(argv)
    try:
        systems = parse_systems(args.systems)
    except ValueError as e:
        raise SystemExit(str(e))
    queries = read_tsv_map(args.queries)
    if not queries:
        raise SystemExit(f"no queries in {args.queries}")
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    q_sha = sha256_file(args.queries)
    manifest = load_manifest(out)
    manifest.setdefault("systems", {})

    def settings(name):
        s = {"queries_sha256": q_sha, "depth": args.depth, "index": args.index, "spec": SYSTEMS[name]}
        if SYSTEMS[name]["kind"] == "lexical":
            s["hits"] = args.hits
        else:
            s.update(first_stage=FIRST_STAGE, first_stage_hits=args.hits, batch_size=args.batch_size)
        return s

    todo = [s for s in systems if not (args.skip_existing and is_current(out, manifest, s, settings(s)))]
    for s in sorted(set(systems) - set(todo), key=systems.index):
        log.info("%s: current, skipped", s)
    if not todo:
        return 0
    log.info("%d queries from %s (sha256 %s...) -> %s: %s", len(queries), args.queries, q_sha[:12], out,
             ", ".join(todo))

    t_start = time.time()
    if any(SYSTEMS[s]["kind"] != "lexical" for s in todo):
        # before pyserini's import pulls in huggingface_hub, which reads these once
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    searcher = open_searcher(args.index, args.xmx)
    versions = env_versions(searcher)
    log.info("versions: %s", versions)
    lexical_cache, texts = {}, None
    for name in todo:
        spec = SYSTEMS[name]
        t0 = time.time()
        extra = {}
        if spec["kind"] == "lexical":
            run, similarity = lexical_run(searcher, queries, spec, args.hits, args.depth, args.threads)
            lexical_cache[name] = run
            extra = {"similarity": similarity}
            device, sys_versions = None, versions
        else:
            if FIRST_STAGE not in lexical_cache:
                t1 = time.time()
                lexical_cache[FIRST_STAGE], _ = lexical_run(searcher, queries, SYSTEMS[FIRST_STAGE], args.hits,
                                                            args.depth, args.threads)
                log.info("first stage %s: %.1fs", FIRST_STAGE, time.time() - t1)
                existing = out / f"{FIRST_STAGE}.run"
                if existing.is_file() and FIRST_STAGE not in todo:
                    on_disk = read_run(existing, args.depth)
                    fresh = {q: [d for d, _ in v] for q, v in lexical_cache[FIRST_STAGE].items() if v}
                    if on_disk != fresh:
                        log.warning("%s differs from the fresh %s ranking; rerankers use the fresh one",
                                    existing, FIRST_STAGE)
            candidates = lexical_cache[FIRST_STAGE]
            if texts is None:
                t1 = time.time()
                texts = passage_texts(searcher, {d for lst in candidates.values() for d, _ in lst})
                log.info("passage text for %d candidates fetched in %.1fs", len(texts), time.time() - t1)
            run, device = neural_run(spec, queries, candidates, texts, args.depth, args)
            sys_versions = {**versions, **torch_versions()}
        seconds = time.time() - t0
        file_sha = write_run_file(out / f"{name}.run", run, tag=name)
        n_lines = sum(len(v) for v in run.values())
        log.info("%s: %d queries, %d lines, %.1fs (%.0f ms/query)%s -> %s", name, len(run), n_lines, seconds,
                 1000 * seconds / max(len(run), 1), f" on {device}" if device else "", out / f"{name}.run")
        manifest["systems"][name] = {
            "settings": settings(name), "queries": _rel(args.queries), "n_queries": len(run),
            "n_lines": n_lines, "seconds": round(seconds, 1), "device": device, "file_sha256": file_sha,
            "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "versions": sys_versions, **extra}
        save_manifest(out, manifest)
    log.info("done in %.1fs", time.time() - t_start)
    return 0


if __name__ == "__main__":
    sys.exit(main())
