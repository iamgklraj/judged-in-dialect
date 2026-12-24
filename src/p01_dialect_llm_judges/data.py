"""Queries, passages, relevance labels, and system runs.

Everything downstream works on plain structures:

* ``queries``  {qid: text}                     the standard-English (SAE) information need
* ``qrels``    {qid: {docid: grade}}           NIST labels, 0-3 for TREC DL passages
* ``docs``     {docid: text}                   only the passages that are actually judged
* ``runs``     {view: {system: {qid: [docid, ...]}}}   ranked lists, best first, per query view

Sources: ``ir_datasets`` (TREC DL 2019/2020; optional, imported lazily), plain
TREC-format files, or the synthetic fixture in ``synthetic.py``. Nothing here
downloads data by itself except ir_datasets, which fetches a dataset on first use.
"""

import json
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from ._optional import require

IR_DATASETS_HINT = ("pip install ir_datasets (see requirements.txt). It downloads the MS MARCO passage "
                    "collection on first use; set IR_DATASETS_HOME=data/raw/ir_datasets to keep it in the project. "
                    "If it does not install on this Python, export the data with scripts/prepare_trec_dl.py "
                    "elsewhere and use data.source: files.")


@dataclass
class Collection:
    name: str
    queries: dict
    qrels: dict
    docs: dict = field(default_factory=dict)
    fetcher: "Callable[[list], dict] | None" = None   # docids -> {docid: text}, for lazy stores
    meta: dict = field(default_factory=dict)

    def texts(self, docids) -> dict:
        """Passage text for ``docids``, fetching (and keeping) any not loaded yet."""
        docids = list(dict.fromkeys(docids))
        missing = [d for d in docids if d not in self.docs]
        if missing and self.fetcher is not None:
            self.docs.update(self.fetcher(missing))
            missing = [d for d in docids if d not in self.docs]
        if missing:
            raise KeyError(f"{len(missing)} passage(s) have no text in {self.name}, e.g. {missing[:3]}")
        return {d: self.docs[d] for d in docids}


# ---------------------------------------------------------------- TREC-format files

def read_qrels(path) -> dict:
    """``qid iteration docid grade`` per line."""
    qrels = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) >= 4:
            qrels.setdefault(parts[0], {})[parts[2]] = int(float(parts[3]))
    return qrels


def write_qrels(path, qrels: dict) -> None:
    lines = [f"{q} 0 {d} {g}" for q in sorted(qrels) for d, g in sorted(qrels[q].items())]
    _write_lines(path, lines)


def read_run(path, depth: "int | None" = None) -> dict:
    """``qid Q0 docid rank score tag`` per line -> {qid: [docid, ...]} ordered as trec_eval
    orders them: by score, descending, ties broken by docid, descending."""
    scored = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) >= 5:
            scored.setdefault(parts[0], []).append((float(parts[4]), parts[2]))
    run = {}
    for qid, items in scored.items():
        items.sort(key=lambda x: x[1], reverse=True)
        items.sort(key=lambda x: x[0], reverse=True)          # stable: keeps docid order within ties
        docs = list(dict.fromkeys(d for _, d in items))
        run[qid] = docs[:depth] if depth else docs
    return run


def write_run(path, run: dict, tag: str = "run") -> None:
    """Scores are rank-derived (n, n-1, ...) so the file sorts back to the same order."""
    lines = []
    for qid in sorted(run):
        n = len(run[qid])
        lines += [f"{qid} Q0 {d} {r} {n - r + 1} {tag}" for r, d in enumerate(run[qid], 1)]
    _write_lines(path, lines)


def read_tsv_map(path) -> dict:
    """``id<TAB>text`` lines (queries.tsv, passages.tsv)."""
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        key, sep, text = line.partition("\t")
        if sep:
            out[key.strip()] = text.strip()
    return out


def write_tsv_map(path, mapping: dict) -> None:
    _write_lines(path, [f"{k}\t{' '.join(str(v).split())}" for k, v in mapping.items()])


def read_docs(path) -> dict:
    """Passages from ``.tsv`` (docid<TAB>text) or ``.jsonl`` rows with an id field
    (docid / doc_id / _id / id) and a text field (text / contents / segment)."""
    path = Path(path)
    if path.suffix != ".jsonl":
        return read_tsv_map(path)
    docs = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            key = next(str(row[k]) for k in ("docid", "doc_id", "_id", "id") if k in row)
            docs[key] = next(row[k] for k in ("text", "contents", "segment") if k in row)
    return docs


def load_runs_dir(root, views, depth: "int | None" = None) -> dict:
    """``root/<view>/<system>.run`` -> {view: {system: run}}; views without a folder are skipped."""
    root, out = Path(root), {}
    for view in views:
        folder = root / view
        files = sorted(folder.glob("*.run")) if folder.is_dir() else []
        if files:
            out[view] = {f.stem: read_run(f, depth) for f in files}
    return out


def _write_lines(path, lines) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


# ---------------------------------------------------------------- sources

def load_ir_dataset(dataset_id: str, judged_only: bool = True, max_queries: "int | None" = None) -> Collection:
    """A TREC DL passage test set, e.g. ``msmarco-passage/trec-dl-2019``. Passages are
    fetched lazily from the ir_datasets docstore, only for the docids that get judged."""
    ir_datasets = require("ir_datasets", IR_DATASETS_HINT)
    ds = ir_datasets.load(dataset_id)
    qrels = {}
    for r in ds.qrels_iter():
        qrels.setdefault(str(r.query_id), {})[str(r.doc_id)] = int(r.relevance)
    queries = {str(q.query_id): q.text for q in ds.queries_iter() if not judged_only or str(q.query_id) in qrels}
    if max_queries:
        queries = dict(list(queries.items())[: int(max_queries)])
    store = ds.docs_store()

    def fetch(ids):
        return {str(k): v.text for k, v in store.get_many(ids).items()}

    return Collection(name=dataset_id, queries=queries, qrels={q: qrels.get(q, {}) for q in queries},
                      fetcher=fetch, meta={"source": "ir_datasets", "dataset": dataset_id})


def load_files(queries, qrels, docs=None, max_queries: "int | None" = None, name: str = "files") -> Collection:
    q = read_tsv_map(queries)
    if max_queries:
        q = dict(list(q.items())[: int(max_queries)])
    rels = read_qrels(qrels)
    return Collection(name=name, queries=q, qrels={k: rels.get(k, {}) for k in q},
                      docs=read_docs(docs) if docs else {}, meta={"source": "files"})


def load_collection(cfg: dict, seed: int = 0) -> Collection:
    """Dispatch on ``data.source``: ir_datasets | files | synthetic."""
    source = cfg.get("source", "synthetic")
    if source == "ir_datasets":
        return load_ir_dataset(cfg["dataset"], judged_only=cfg.get("judged_only", True),
                               max_queries=cfg.get("max_queries"))
    if source == "files":
        return load_files(cfg["queries"], cfg["qrels"], cfg.get("docs"), cfg.get("max_queries"),
                          name=cfg.get("name", "files"))
    if source == "synthetic":
        from .synthetic import make_synthetic_collection
        return make_synthetic_collection(n_queries=cfg.get("n_queries", 12), docs_per_query=cfg.get("docs_per_query", 10),
                                         unjudged_per_query=cfg.get("unjudged_per_query", 2), seed=seed)
    raise ValueError(f"unknown data.source '{source}' (ir_datasets, files, synthetic)")


# ---------------------------------------------------------------- experiment items

def sample_pairs(qrels: dict, per_query: int, stratify: bool = True, max_pairs: "int | None" = None,
                 seed: int = 0, qids=None) -> list:
    """Judged (qid, docid, grade) pairs for the need-fixed experiment. Stratified sampling
    takes grades round-robin from the highest down, so relevant passages -- rare in TREC
    DL pools -- are represented and the false-negative rate can be estimated."""
    rng = random.Random(seed)
    out = []
    for qid in sorted(qids if qids is not None else qrels):
        judged = qrels.get(qid) or {}
        if stratify:
            by_grade = {}
            for d, g in sorted(judged.items()):
                by_grade.setdefault(g, []).append(d)
            for docs in by_grade.values():
                rng.shuffle(docs)
            picked, grades = [], sorted(by_grade, reverse=True)
            while len(picked) < per_query and any(by_grade.values()):
                for g in grades:
                    if by_grade[g] and len(picked) < per_query:
                        picked.append((by_grade[g].pop(), g))
        else:
            docs = sorted(judged)
            rng.shuffle(docs)
            picked = [(d, judged[d]) for d in docs[:per_query]]
        out += [(qid, d, g) for d, g in sorted(picked)]
    if max_pairs is not None and len(out) > max_pairs:
        out = sorted(rng.sample(out, int(max_pairs)))
    return out


def build_pool(runs: dict, depth: int, qids=None) -> dict:
    """Union of every system's top-``depth`` passages per query, in first-seen order."""
    pool = {}
    for system in sorted(runs):
        for qid, docs in runs[system].items():
            if qids is None or qid in qids:
                seen = pool.setdefault(qid, {})
                for d in docs[:depth]:
                    seen.setdefault(d, None)
    return {q: list(d) for q, d in sorted(pool.items())}


# ---------------------------------------------------------------- human meaning labels (amendment A2)

_SAME_NEED = {"yes": "yes", "y": "yes", "same": "yes", "same need": "yes", "true": "yes", "1": "yes",
              "no": "no", "n": "no", "changed": "no", "different": "no", "false": "no", "0": "no",
              "unsure": "unsure", "u": "unsure", "?": "unsure", "not sure": "unsure", "maybe": "unsure", "": ""}


def normalize_same_need(value) -> str:
    """A ``same_need`` cell as 'yes', 'no', 'unsure' or '' (not labelled); anything else raises."""
    key = " ".join(str(value if value is not None else "").strip().lower().split())
    if key not in _SAME_NEED:
        raise ValueError(f"same_need must be yes, no or unsure (or blank), got {value!r}")
    return _SAME_NEED[key]


def read_human_labels(path) -> list:
    """Rows of a human-labels CSV (``scripts/make_meaning_sheet.py --load``): qid, view,
    same_need, and optionally text (the rewrite that was labelled), kind, item, notes."""
    import csv

    with Path(path).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    missing = {"qid", "view", "same_need"} - set(rows[0] if rows else {})
    if rows and missing:
        raise ValueError(f"{path} lacks column(s) {sorted(missing)}")
    return [{**r, "qid": str(r["qid"]).strip(), "view": str(r["view"]).strip(),
             "same_need": normalize_same_need(r["same_need"])} for r in rows]
