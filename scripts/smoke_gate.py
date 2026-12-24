"""Go/no-go for the RQ1 v2 judging, from the latest smoke test of the two new models.

    python3 scripts/smoke_gate.py [results/smoke-v2-models/<timestamp>]

Exits 1, which stops the GPU queue before `make full-v2`, unless:
- gpt-oss-20b, at the configured output budget, returns a parsed label for every pilot prompt,
  without an error or a truncated reply (finish reason "length");
- its median latency per call is at most MAX_MEDIAN_S, so that about 10,800 calls finish in days,
  not weeks;
- OLMo 2 returns a usable paraphrase on at least 6 of its 8 calls.
"""

import json
import statistics
import sys
from pathlib import Path

MAX_MEDIAN_S = 30.0
MIN_OLMO_OK = 6


def check(report: dict) -> "tuple[bool, list]":
    msgs, ok = [], True
    budget = (report.get("settings") or {}).get("max_tokens")
    main = [g for g in report.get("gpt_oss", []) if g.get("max_tokens") == budget]
    replies = [r for r in report.get("gpt_oss_replies", []) if r.get("max_tokens") == budget]
    parsed = sum(g.get("value") is not None for g in main)
    errors = [g["status"] for g in main if str(g.get("status", "")).startswith("error")]
    truncated = sum(r.get("finish_reason") == "length" for r in replies)
    lat = [g["latency_s"] for g in main if g.get("latency_s") is not None]
    msgs.append(f"gpt-oss at max_tokens={budget}: {parsed}/{len(main)} parsed, {len(errors)} errors, "
                f"{truncated} truncated, latencies {lat}")
    if not main or parsed < len(main) or errors or truncated:
        ok = False
        msgs.append("FAIL: gpt-oss labels do not parse reliably at the configured settings")
    # the first call includes loading the model, so judge speed by the median
    if lat and statistics.median(lat) > MAX_MEDIAN_S:
        ok = False
        msgs.append(f"FAIL: median gpt-oss latency {statistics.median(lat)} s > {MAX_MEDIAN_S} s")
    elif lat:
        msgs.append(f"projected gpt-oss time for 10,810 calls at the median: "
                    f"{statistics.median(lat) * 10810 / 3600:.1f} h")
    olmo = report.get("olmo", [])
    good = sum(1 for o in olmo if not o.get("error") and o.get("clean"))
    msgs.append(f"olmo2: {good}/{len(olmo)} usable paraphrases")
    if good < MIN_OLMO_OK:
        ok = False
        msgs.append(f"FAIL: fewer than {MIN_OLMO_OK} usable OLMo paraphrases")
    return ok, msgs


def main(argv: list) -> int:
    if len(argv) > 1:
        run = Path(argv[1])
    else:
        runs = sorted(Path("results/smoke-v2-models").glob("*/report.json"))
        if not runs:
            print("no smoke report found")
            return 1
        run = runs[-1].parent
    ok, msgs = check(json.loads((run / "report.json").read_text(encoding="utf-8")))
    print(f"smoke gate on {run}:")
    for m in msgs:
        print("  " + m)
    print("  -> " + ("GO" if ok else "NO-GO: the queue stops here"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
