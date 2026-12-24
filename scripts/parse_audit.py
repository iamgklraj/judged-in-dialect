"""Parse-path audit of saved judge runs: where in each reply the parsed label came from.

    python3 scripts/parse_audit.py results/<run>/<timestamp> [...] [--cache .cache/p01/llm.sqlite]

A data-quality check, run before any outcome is looked at. It reports no labels and no
outcome: for each run, judge and parse status (judge.parse_label), it counts the replies, bins
their length, and checks whether the parsed number is the first number in the reply and sits in
its first 20 characters. For "fallback" (exactly one distinct in-range number in free text) and
"bare" parses this tells whether the parser read the judge's answer or a number from an
explanation. The commonest reply openings are recorded with every digit replaced by N.

With --cache, each reply is matched to its cached completion (by model and exact text; the model
comes from the run's judge_stats.csv spec) to count replies the server stopped at the output-token
cap (stop_reason "length"), and the masked text just before the parsed number of those cut-off
replies is tallied. A reply text cached under both stop reasons counts as unmatched.

Writes results/parse-audit/<timestamp>/:
  parse_audit.csv     per run x judge x status: replies, length bins, parsed number first
                      in the reply, parsed number within its first 20 characters, and with
                      --cache: cut off at the cap, stopped normally, unmatched, and cut-off
                      replies whose label amendment 3's rule rejects
  reply_openings.csv  per run x judge x status: the 10 commonest masked reply openings
  cutoff_contexts.csv with --cache: per run x judge x status, the 10 commonest masked contexts
                      (28 characters before the parsed number) among cut-off parsed replies
  cutoff_rejected_prompts.csv  with --cache: per run x judge, distinct prompts (rewrite text and
                      passage) whose cut-off reply amendment 3's rule rejects (judge.cutoff_accepts),
                      i.e. the retries an amended run would send
"""

import argparse
import collections
import json
import re
import sqlite3
from pathlib import Path

import pandas as pd
from researchkit import RunDir, read_jsonl

from p01_dialect_llm_judges.judge import cutoff_accepts

# judge.parse_label's integer pattern, and the same mark-up stripping, so positions match.
_INT = re.compile(r"(?<![\w.])(\d+)(?![\w.])")
LEAD = 20          # characters that count as the start of a reply
BINS = [(0, 40, "<40"), (40, 100, "40-99"), (100, 300, "100-299"), (300, 10**9, "300+")]


def opening(text: str, n: int = 22) -> str:
    return re.sub(r"\d", "N", re.sub(r"\s+", " ", text))[:n]


def load_stop_reasons(cache: Path) -> dict:
    """``{(model, text): stop_reason}`` over the whole cache; "conflict" if a text has both."""
    out = {}
    db = sqlite3.connect(f"file:{cache}?mode=ro", uri=True)
    for (v,) in db.execute("SELECT v FROM kv"):
        d = json.loads(v)
        key = (d.get("model"), d.get("text"))
        out[key] = d.get("stop_reason") if out.get(key, d.get("stop_reason")) == d.get("stop_reason") else "conflict"
    db.close()
    return out


def judge_models(run: Path) -> dict:
    """Judge name -> served model tag, from the run's judge_stats.csv spec ("ollama:llama3.1:8b")."""
    stats = pd.read_csv(run / "judge_stats.csv")
    return {j: spec.split(":", 1)[1] for j, spec in zip(stats["judge"], stats["spec"])}


def audit(run: Path, stops: "dict | None" = None) -> "tuple[list, list, list]":
    counts = collections.defaultdict(collections.Counter)
    openings = collections.defaultdict(collections.Counter)
    contexts = collections.defaultdict(collections.Counter)
    models = judge_models(run) if stops is not None else {}
    texts = ({(v["qid"], v["view"]): v["text"] for v in read_jsonl(run / "variants.jsonl")}
             if stops is not None and (run / "variants.jsonl").exists() else {})
    rejected = collections.defaultdict(set)     # judge -> distinct prompts (rewrite text, docid)
    for r in read_jsonl(run / "judgments.jsonl"):
        raw = r.get("raw") or ""
        t = re.sub(r"<think>.*?</think>", " ", raw, flags=re.S | re.I)
        t = re.sub(r"[*`]", "", t).strip()
        key = (r["judge"], r["status"])
        c = counts[key]
        c["replies"] += 1
        c[next(name for lo, hi, name in BINS if lo <= len(t) < hi)] += 1
        hit = None
        if r.get("label") is not None:
            nums = [m for m in _INT.finditer(t)]
            hit = next((m for m in nums if int(m.group(1)) == r["label"]), None)
            c["parsed_is_first_number"] += bool(nums) and int(nums[0].group(1)) == r["label"]
            c["parsed_within_lead"] += hit is not None and hit.start() < LEAD
        openings[key][opening(t)] += 1
        if stops is not None:
            reason = stops.get((models.get(r["judge"]), raw))
            c[{"length": "cut_off", "stop": "stopped"}.get(reason, "unmatched")] += 1
            if reason == "length" and r.get("label") is not None and not cutoff_accepts(raw, r["label"]):
                c["cutoff_rejected"] += 1
                rejected[r["judge"]].add((texts.get((r.get("qid"), r.get("view"))), r.get("docid"), r.get("qid")))
            if reason == "length" and hit is not None:
                before = re.sub(r"\s+", " ", t[max(0, hit.start() - 28):hit.start()]).lower()
                contexts[key][re.sub(r"\d", "N", before) + "[N]"] += 1
    cols = ["replies", *[b[2] for b in BINS], "parsed_is_first_number", "parsed_within_lead"]
    if stops is not None:
        cols += ["cut_off", "stopped", "unmatched", "cutoff_rejected"]
    rows = [{"run": str(run), "judge": j, "status": s, **{k: c.get(k, 0) for k in cols}}
            for (j, s), c in sorted(counts.items())]
    top = [{"run": str(run), "judge": j, "status": s, "rank": i + 1, "opening": o, "replies": n}
           for (j, s), oc in sorted(openings.items()) for i, (o, n) in enumerate(oc.most_common(10))]
    ctx = [{"run": str(run), "judge": j, "status": s, "rank": i + 1, "context": o, "replies": n}
           for (j, s), oc in sorted(contexts.items()) for i, (o, n) in enumerate(oc.most_common(10))]
    prompts = [{"run": str(run), "judge": j, "cutoff_rejected_prompts": len(p)} for j, p in sorted(rejected.items())]
    return rows, top, ctx, prompts


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", type=Path, nargs="+", help="saved judge runs (each with judgments.jsonl)")
    ap.add_argument("--cache", type=Path, help="the runs' LLM cache (llm_cache in their config.yaml)")
    args = ap.parse_args()
    stops = load_stop_reasons(args.cache) if args.cache else None
    run = RunDir("results", "parse-audit", {"source_runs": [str(r) for r in args.runs], "lead_chars": LEAD,
                                            "cache": str(args.cache) if args.cache else None})
    rows, top, ctx, prompts = [], [], [], []
    for r in args.runs:
        a, b, c, d = audit(r, stops)
        rows += a
        top += b
        ctx += c
        prompts += d
    pd.DataFrame(rows).to_csv(run.file("parse_audit.csv"), index=False)
    pd.DataFrame(top).to_csv(run.file("reply_openings.csv"), index=False)
    if stops is not None:
        pd.DataFrame(ctx).to_csv(run.file("cutoff_contexts.csv"), index=False)
        pd.DataFrame(prompts).to_csv(run.file("cutoff_rejected_prompts.csv"), index=False)
    print(f"-> {run.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
