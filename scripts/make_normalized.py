#!/usr/bin/env python
"""Normalized query texts for experiment M2 of analysis plan amendment 2.

    python scripts/make_normalized.py data/processed/trec-dl-2019-2020              # make normalize
    python scripts/make_normalized.py data/processed/trec-dl-2019-2020 --limit 3 --out /tmp/n   # smoke

Amendment 2 is docs/preregistration-amendment-2-2026-10-17.md. Its M2 rewrites every query text the
M2 judges read into Standard American English before judging: the original queries (queries.tsv),
every variety rewrite (the non-ablation views of variants_multivalue.jsonl) and every matched control
(the ctrl:<variety> views of controls.jsonl). The model is ollama:mistral-nemo:12b, the meaning
filter's model and not a judge, with the amendment's prompt, byte-exact:

  system   NORMALIZE_SYSTEM
  user     NORMALIZE_TEMPLATE, with {query} replaced by the text
  settings temperature 0, seed 0, at most 64 tokens

Every call goes through researchkit's make_llm with the project cache (.cache/p01/llm.sqlite).

Cleaning (amendment, section 1, M2): the reply's first non-empty line is used, with surrounding
quotes stripped. A reply that is empty after cleaning keeps the input text, and such replies are
counted (section 3). Runs of whitespace become one space, which is how queries.tsv stores a query
(data.write_tsv_map), so the normalized originals and the normalized rewrites have the same form.

Writes <out> (default <dir>/normalized/), the inputs of configs/full_rq1_m2.yaml:
  queries.tsv                qid<TAB>normalized original query
  variants_multivalue.jsonl  {qid, view, text, features, input_text}: every (qid, variety view) row of
                             the variants file, normalized, under the same view names
  controls.jsonl             {qid, view, text, input_text, source}: every ctrl:<variety> row, normalized
  normalization.jsonl        one record per (qid, view): kind (original | variety | control), text (the
                             input), normalized, unchanged (the same case-insensitive tokens as the
                             input), identical (the same string), empty_reply, raw (the reply),
                             stop_reason, model, settings
  manifest.json              model, settings, prompt, the inputs with their SHA-256, and counts

Resumable: each record is appended to normalization.jsonl as soon as its text is done, and a later
run reuses every record whose input text, model and settings are unchanged. The other files are
written only when every text is done. The replies are in the cache too, so a rerun makes no model
call for a text normalized before.

The single-feature ablations (feat:*) and the null perturbation are not normalized: M2 judges
neither. A variety rewrite identical to its original sends the same prompt and gets the same reply.
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(PROJECT / "vendor"))

from researchkit import Cache, make_llm, read_jsonl  # noqa: E402

from p01_dialect_llm_judges import controls as C  # noqa: E402
from p01_dialect_llm_judges import data  # noqa: E402

DEFAULT_CACHE = ".cache/p01/llm.sqlite"
ORIGINAL = "sae"                        # the pipeline's view name for the original query

NORMALIZE_SPEC = "ollama:mistral-nemo:12b"
NORMALIZE_TEMPERATURE = 0.0
NORMALIZE_SEED = 0
NORMALIZE_MAX_TOKENS = 64
NORMALIZE_SYSTEM = "You rewrite search queries."
NORMALIZE_TEMPLATE = (
    "Rewrite this search query in Standard American English. Keep its meaning and its key terms, and\n"
    "change only grammar, word forms and spelling. If it is already Standard American English, return\n"
    "it unchanged. Reply with the rewritten query only, on one line.\n"
    "\n"
    "Query: {query}")

_QUOTES = {'"': '"', "'": "'", "“": "”", "‘": "’"}     # opening -> closing
# Diagnostics only (counted, never cleaned): a reply line that starts with a label such as "Query:".
_LABELLED = re.compile(r"^\W*(?:[a-z]+\s+){0,2}(?:query|rewrite|rewritten|answer)\s*:", re.I)


def normalize_messages(query: str) -> list:
    return [{"role": "system", "content": NORMALIZE_SYSTEM},
            {"role": "user", "content": NORMALIZE_TEMPLATE.replace("{query}", query)}]


def settings_id(model: str = NORMALIZE_SPEC) -> str:
    """A short fingerprint of everything that decides a reply: a record is reused only under the same."""
    blob = json.dumps({"model": model, "system": NORMALIZE_SYSTEM, "template": NORMALIZE_TEMPLATE,
                       "temperature": NORMALIZE_TEMPERATURE, "seed": NORMALIZE_SEED,
                       "max_tokens": NORMALIZE_MAX_TOKENS}, sort_keys=True)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


# ---------------------------------------------------------------- cleaning (amendment 2, M2)

def clean_reply(raw: "str | None") -> str:
    """The reply's first non-empty line, with surrounding quotes stripped (a matching pair at both
    ends, straight or curly, repeatedly), and runs of whitespace made one space. "" if nothing is left."""
    line = next((ln.strip() for ln in (raw or "").splitlines() if ln.strip()), "")
    while len(line) >= 2 and _QUOTES.get(line[0]) == line[-1]:
        line = line[1:-1].strip()
    return " ".join(line.split())


def normalized_text(raw: "str | None", text: str) -> "tuple[str, bool]":
    """(the text M2's judges read, empty_reply): the cleaned reply, or the input text when the reply
    is empty after cleaning."""
    line = clean_reply(raw)
    return (line, False) if line else (" ".join(text.split()), True)


def record(item: dict, raw: str, stop_reason, model: str) -> dict:
    text = item["text"]
    norm, empty = normalized_text(raw, text)
    return {"kind": item["kind"], "qid": item["qid"], "view": item["view"], "text": text, "normalized": norm,
            "unchanged": C.tokens(norm) == C.tokens(text), "identical": norm == text, "empty_reply": empty,
            "raw": raw, "stop_reason": stop_reason, "model": model, "settings": settings_id(model)}


# ---------------------------------------------------------------- inputs

def load_items(d: Path, variants: "Path | None" = None, controls: "Path | None" = None, varieties=None,
               limit: "int | None" = None) -> "tuple[list, dict]":
    """Every text to normalize, in a fixed order (originals, variety rows, control rows; each in file
    order), as {kind, qid, view, text, row}; and the input paths."""
    paths = {"queries": d / "queries.tsv", "variants": variants or d / "variants_multivalue.jsonl",
             "controls": controls or d / "controls.jsonl"}
    for name, p in paths.items():
        if not p.is_file():
            hint = " (make controls)" if name == "controls" else ""
            raise SystemExit(f"missing input {p}{hint}")
    queries = data.read_tsv_map(paths["queries"])
    keep = set(list(queries)[:limit]) if limit else set(queries)
    rows = [r for r in read_jsonl(paths["variants"]) if not str(r["view"]).startswith("feat:")]
    file_varieties = list(dict.fromkeys(r["view"] for r in rows))
    wanted = list(varieties or file_varieties)
    unknown = sorted(set(wanted) - set(file_varieties))
    if unknown:
        raise SystemExit(f"{paths['variants']} has no rows for varieties {unknown}")
    items = [{"kind": "original", "qid": q, "view": ORIGINAL, "text": t, "row": None}
             for q, t in queries.items() if q in keep]
    items += [{"kind": "variety", "qid": str(r["qid"]), "view": r["view"], "text": r["text"], "row": r}
              for r in rows if r["view"] in wanted and str(r["qid"]) in keep]
    items += [{"kind": "control", "qid": str(r["qid"]), "view": r["view"], "text": r["text"], "row": r}
              for r in read_jsonl(paths["controls"])
              if str(r["view"]).startswith("ctrl:") and r["view"].split(":", 1)[1] in wanted
              and str(r["qid"]) in keep]
    seen = Counter((it["qid"], it["view"]) for it in items)
    dup = sorted(k for k, n in seen.items() if n > 1)
    if dup:
        raise SystemExit(f"duplicate (qid, view) rows in the inputs, e.g. {dup[:3]}")
    return items, paths


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write(path: Path, text: str) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _jsonl(rows) -> str:
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def read_records(path: Path) -> dict:
    """{(qid, view): record} from normalization.jsonl, the last record of a key winning. A last line
    cut short by an interrupted run is skipped (its text is simply normalized again)."""
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()] if path.exists() else []
    out = {}
    for i, ln in enumerate(lines):
        try:
            r = json.loads(ln)
        except json.JSONDecodeError:
            if i == len(lines) - 1:
                break
            raise
        out[(str(r["qid"]), r["view"])] = r
    return out


# ---------------------------------------------------------------- normalization

def make_normalized(d: Path, llm, *, out: "Path | None" = None, variants: "Path | None" = None,
                    controls: "Path | None" = None, model: str = NORMALIZE_SPEC, varieties=None,
                    limit: "int | None" = None, log=print) -> dict:
    """Normalize every text (``llm`` is a researchkit client, cached when it has a cache) and write
    the M2 inputs to ``out`` (default ``<d>/normalized``). Returns the run's counts."""
    d = Path(d)
    if limit and out is None:
        raise SystemExit("--limit needs --out: a partial set must not replace the M2 inputs in <dir>/normalized")
    out = Path(out or d / "normalized")
    items, paths = load_items(d, variants, controls, varieties, limit)
    out.mkdir(parents=True, exist_ok=True)
    rec_path, sid = out / "normalization.jsonl", settings_id(model)
    previous = read_records(rec_path)
    if rec_path.exists():
        _write(rec_path, _jsonl(previous.values()))                     # drops a line cut short, before appending
    done, replies, sent, cached, t0 = {}, {}, 0, 0, time.time()
    for r in previous.values():                                       # replies already had, by input text
        if r.get("model") == model and r.get("settings") == sid:
            replies.setdefault(r["text"], (r.get("raw"), r.get("stop_reason")))
    todo = []
    for it in items:
        old = previous.get((it["qid"], it["view"]))
        if old and old.get("text") == it["text"] and old.get("model") == model and old.get("settings") == sid:
            done[(it["qid"], it["view"])] = old
        else:
            todo.append(it)
    log(f"{len(items)} texts ({len(items) - len(todo)} done before), {len({it['text'] for it in todo})} distinct "
        f"texts to send to {model}")
    with rec_path.open("a", encoding="utf-8") as f:
        for n, it in enumerate(todo, 1):
            if it["text"] not in replies:
                comp = llm.complete(normalize_messages(it["text"]), temperature=NORMALIZE_TEMPERATURE,
                                    max_tokens=NORMALIZE_MAX_TOKENS, seed=NORMALIZE_SEED)[0]
                replies[it["text"]] = (comp.text, comp.stop_reason)
                sent, cached = sent + 1, cached + bool(getattr(comp, "cached", False))
            rec = record(it, *replies[it["text"]], model)
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            done[(it["qid"], it["view"])] = rec
            if n % 100 == 0:
                log(f"  {n}/{len(todo)} texts ({time.time() - t0:.0f} s)")

    recs = [done[(it["qid"], it["view"])] for it in items]
    norm = {(r["qid"], r["view"]): r["normalized"] for r in recs}
    data.write_tsv_map(out / "queries.tsv.tmp", {it["qid"]: norm[(it["qid"], it["view"])]
                                                 for it in items if it["kind"] == "original"})
    os.replace(out / "queries.tsv.tmp", out / "queries.tsv")
    _write(out / "variants_multivalue.jsonl", _jsonl(
        {"qid": it["qid"], "view": it["view"], "text": norm[(it["qid"], it["view"])],
         "features": list(it["row"].get("features") or []), "input_text": it["text"]}
        for it in items if it["kind"] == "variety"))
    _write(out / "controls.jsonl", _jsonl(
        {"qid": it["qid"], "view": it["view"], "text": norm[(it["qid"], it["view"])], "input_text": it["text"],
         "source": it["row"].get("source")}
        for it in items if it["kind"] == "control"))
    _write(rec_path, _jsonl(recs))

    counts = {}
    for kind in ("original", "variety", "control"):
        rs = [r for r in recs if r["kind"] == kind]
        counts[kind] = {"texts": len(rs), "distinct_inputs": len({r["text"] for r in rs}),
                        "unchanged": sum(r["unchanged"] for r in rs), "identical": sum(r["identical"] for r in rs),
                        "empty_reply": sum(r["empty_reply"] for r in rs)}
    distinct = {r["text"]: r for r in recs}.values()                     # one reply per distinct input text
    diagnostics = {"distinct_texts": len(distinct),
                   "multi_line_replies": sum(len([ln for ln in (r["raw"] or "").splitlines() if ln.strip()]) > 1
                                             for r in distinct),
                   "labelled_replies": sum(bool(_LABELLED.match(r["normalized"])) for r in distinct
                                           if not r["empty_reply"]),
                   "truncated_replies": sum(r["stop_reason"] == "length" for r in distinct),
                   "empty_replies": sum(r["empty_reply"] for r in distinct)}
    manifest = {"amendment": "docs/preregistration-amendment-2-2026-10-17.md (M2)", "model": model,
                "settings": {"temperature": NORMALIZE_TEMPERATURE, "seed": NORMALIZE_SEED,
                             "max_tokens": NORMALIZE_MAX_TOKENS, "id": sid},
                "system": NORMALIZE_SYSTEM, "template": NORMALIZE_TEMPLATE,
                "inputs": {k: {"path": str(p), "sha256": _sha256(p)} for k, p in paths.items()},
                "limit": limit, "varieties": list(dict.fromkeys(r["view"] for r in recs if r["kind"] == "variety")),
                "counts": counts, "diagnostics": diagnostics}
    _write(out / "manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    summary = {"out": str(out), "texts": len(recs), "sent": sent, "cached": cached, "counts": counts,
               "diagnostics": diagnostics, "seconds": round(time.time() - t0, 1)}
    log(json.dumps(summary))
    if diagnostics["empty_replies"] or diagnostics["labelled_replies"] or diagnostics["multi_line_replies"]:
        log(f"note: {diagnostics['empty_replies']} empty, {diagnostics['labelled_replies']} labelled and "
            f"{diagnostics['multi_line_replies']} multi-line replies (cleaned by the amendment's rule; see "
            f"{rec_path.name})")
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("dir", type=Path, help="data/processed/<collection> with queries.tsv, variants_multivalue.jsonl "
                                           "and controls.jsonl")
    ap.add_argument("--out", type=Path, help="default: <dir>/normalized")
    ap.add_argument("--variants", type=Path, help="default: <dir>/variants_multivalue.jsonl")
    ap.add_argument("--controls", type=Path, help="default: <dir>/controls.jsonl")
    ap.add_argument("--model", default=NORMALIZE_SPEC, help="normalization model (researchkit spec)")
    ap.add_argument("--cache", default=DEFAULT_CACHE, help="researchkit LLM cache (the project cache by default)")
    ap.add_argument("--varieties", help="comma-separated variety views (default: every non-feat view of the "
                                        "variants file)")
    ap.add_argument("--limit", type=int, help="only the first N queries (smoke tests; use another --out)")
    args = ap.parse_args(argv)
    llm = make_llm(args.model, cache=Cache(args.cache))
    make_normalized(args.dir, llm, out=args.out, variants=args.variants, controls=args.controls, model=args.model,
                    varieties=args.varieties.split(",") if args.varieties else None, limit=args.limit)
    return 0


if __name__ == "__main__":
    sys.exit(main())
