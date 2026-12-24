"""Standard-English controls and the null perturbation for RQ1 (analysis plan amendment 1, A1).

    python3 scripts/make_controls.py data/processed/trec-dl-2019-2020                 # make controls
    python3 scripts/make_controls.py data/processed/trec-dl-2019-2020 \\
        --exclude-labels data/processed/trec-dl-2019-2020/meaning_check/human_labels.csv   # after A2

Writes ``<dir>/controls.jsonl``, which the pipeline reads as a file-backed ``controls`` section:

* ``ctrl:<variety>``: for every (query, variety) whose Multi-VALUE rewrite changed the query,
  the matched standard-English control (``p01_dialect_llm_judges.controls.select_control``):
  {qid, view, text, source, edit_tokens, len_change, target_edit_tokens, target_len_change,
  n_candidates, model, seed, excluded}. The candidates are eight paraphrases from
  ``ollama:olmo2:7b`` (temperature 0.7, seeds 0-7, a fixed prompt) plus the rule-based
  rewordings. Every model call goes through researchkit's ``make_llm`` with the project cache.
* ``null``: for every query, the null perturbation ("what is" -> "what's", else a toggled
  trailing "?"), with source ``null:<rule>``.

Rows already in the file are kept, so an interrupted run resumes and a control, once chosen,
never changes. The exception is ``--exclude-labels``: it takes a human-labels CSV
(``scripts/make_meaning_sheet.py --load``). Every control text labelled same_need=no is
excluded from that query's candidates, the rows holding such a text are chosen again, and
the old rows are appended to ``controls_replaced.jsonl``. ``controls_candidates.jsonl``
lists every candidate considered per query, with the raw model reply of each paraphrase.
"""

import argparse
import json
import os
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(PROJECT / "vendor"))

from researchkit import Cache, make_llm, read_jsonl  # noqa: E402

from p01_dialect_llm_judges import controls as C  # noqa: E402
from p01_dialect_llm_judges import data  # noqa: E402
from p01_dialect_llm_judges.dialects import _same  # noqa: E402

DEFAULT_CACHE = ".cache/p01/llm.sqlite"


def load_inputs(d: Path, variants: "Path | None" = None):
    """(queries, {qid: {view: text}} of the variants file, variety views in file order)."""
    queries = data.read_tsv_map(d / "queries.tsv")
    by_q, varieties = defaultdict(dict), []
    for r in read_jsonl(variants or d / "variants_multivalue.jsonl"):
        by_q[str(r["qid"])][r["view"]] = r["text"]
        if not r["view"].startswith("feat:") and r["view"] not in varieties:
            varieties.append(r["view"])
    return queries, by_q, varieties


def excluded_texts(labels_path: Path, existing: list) -> dict:
    """{qid: [texts the human check marked as need-changing]} from a human-labels CSV; a row
    without a text column refers to the current control text of its (qid, view)."""
    current = {(r["qid"], r["view"]): r["text"] for r in existing}
    out = defaultdict(list)
    for r in data.read_human_labels(labels_path):
        if r["same_need"] == "no" and r["view"].startswith("ctrl:"):
            text = (r.get("text") or "").strip() or current.get((r["qid"], r["view"]))
            if text:
                out[r["qid"]].append(text)
    return out


def _write_rows(path: Path, rows: list) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    os.replace(tmp, path)


def make_controls(d: Path, llm, *, out: "Path | None" = None, variants: "Path | None" = None,
                  model: str = C.PARAPHRASE_SPEC, seeds=C.PARAPHRASE_SEEDS,
                  temperature: float = C.PARAPHRASE_TEMPERATURE, max_tokens: int = C.PARAPHRASE_MAX_TOKENS,
                  varieties=None, exclude_labels: "Path | None" = None,
                  limit: "int | None" = None, feature_check: bool = True, log=print) -> dict:
    """Append the missing control and null rows to ``out`` (default ``<d>/controls.jsonl``).
    ``llm`` is a researchkit client, or None for rule-based candidates only."""
    out = out or d / "controls.jsonl"
    queries, by_q, file_varieties = load_inputs(d, variants)
    varieties = list(varieties or file_varieties)
    existing = read_jsonl(out) if out.exists() else []
    excluded = excluded_texts(exclude_labels, existing) if exclude_labels else {}
    if excluded:
        stale = [r for r in existing if r["view"].startswith("ctrl:")
                 and any(C.tokens(r["text"]) == C.tokens(t) for t in excluded.get(r["qid"], []))]
        if stale:
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            with (out.parent / "controls_replaced.jsonl").open("a", encoding="utf-8") as f:
                for r in stale:
                    f.write(json.dumps({**r, "replaced_utc": stamp, "reason": "human check: need changed"},
                                       ensure_ascii=False) + "\n")
            drop = {(r["qid"], r["view"]) for r in stale}
            existing = [r for r in existing if (r["qid"], r["view"]) not in drop]
            _write_rows(out, existing)
            log(f"{len(stale)} controls marked need-changing are chosen again (old rows: controls_replaced.jsonl)")
    done = {(r["qid"], r["view"]) for r in existing}
    cand_path = out.parent / "controls_candidates.jsonl"
    cand_done = {r["qid"] for r in read_jsonl(cand_path)} if cand_path.exists() else set()
    stats, sources, t0 = Counter(), Counter(), time.time()
    todo = list(queries.items())[:limit] if limit else list(queries.items())
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("a", encoding="utf-8") as f, cand_path.open("a", encoding="utf-8") as fc:
        for n, (qid, original) in enumerate(todo, 1):
            texts = {v: by_q[qid].get(v) for v in varieties if by_q[qid].get(v)}
            ablations = [t for v, t in by_q[qid].items() if v.startswith("feat:")]
            need = [v for v, t in texts.items() if (qid, f"ctrl:{v}") not in done and not _same(t, original)]
            rows = []
            if need:
                candidates = C.rule_candidates(original)
                if llm is not None:
                    candidates += C.paraphrase_candidates(llm, original, seeds, temperature, max_tokens, model)
                rows, missing = C.control_rows(qid, original, {v: texts[v] for v in need},
                                               list(texts.values()) + ablations, candidates,
                                               excluded=excluded.get(qid, ()), feature_check=feature_check)
                stats["no_eligible_candidate"] += len(missing)
                if qid not in cand_done:
                    for c in candidates:
                        fc.write(json.dumps({"qid": qid, "text": c.text, "source": c.source, "model": c.model,
                                             "seed": c.seed, "raw": c.raw}, ensure_ascii=False) + "\n")
                    cand_done.add(qid)
            if (qid, "null") not in done:
                rows.append(C.null_row(qid, original))
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
                stats[r["view"].split(":")[0]] += 1
                if r["view"] != "null":
                    sources["rule" if r["source"].startswith("rule:") else "paraphrase"] += 1
                    stats["exact_match"] += r["edit_tokens"] == r["target_edit_tokens"]
            f.flush()
            fc.flush()
            if n % 10 == 0:
                log(f"  {n}/{len(todo)} queries ({time.time() - t0:.0f} s)")
    summary = {"out": str(out), "new_controls": stats["ctrl"], "new_null": stats["null"],
               "no_eligible_candidate": stats["no_eligible_candidate"], "sources": dict(sources),
               "edit_distance_matched_exactly": stats["exact_match"], "seconds": round(time.time() - t0, 1)}
    log(json.dumps(summary))
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("dir", type=Path, help="data/processed/<collection> with queries.tsv and variants_multivalue.jsonl")
    ap.add_argument("--out", type=Path, help="default: <dir>/controls.jsonl")
    ap.add_argument("--variants", type=Path, help="default: <dir>/variants_multivalue.jsonl")
    ap.add_argument("--model", default=C.PARAPHRASE_SPEC, help="paraphrase model (researchkit spec)")
    ap.add_argument("--cache", default=DEFAULT_CACHE, help="researchkit LLM cache (the project cache by default)")
    ap.add_argument("--seeds", type=int, default=len(C.PARAPHRASE_SEEDS), help="paraphrases per query (seeds 0..n-1)")
    ap.add_argument("--varieties", help="comma-separated varieties (default: every non-feat view of the variants file)")
    ap.add_argument("--exclude-labels", type=Path, help="human-labels CSV: re-choose controls labelled need-changing")
    ap.add_argument("--no-paraphrases", action="store_true", help="rule-based candidates only (no model calls)")
    ap.add_argument("--limit", type=int, help="only the first N queries (smoke tests)")
    args = ap.parse_args(argv)
    llm = None if args.no_paraphrases else make_llm(args.model, cache=Cache(args.cache))
    make_controls(args.dir, llm, out=args.out, variants=args.variants, model=args.model, seeds=range(args.seeds),
                  varieties=args.varieties.split(",") if args.varieties else None, exclude_labels=args.exclude_labels,
                  limit=args.limit)
    return 0


if __name__ == "__main__":
    sys.exit(main())
