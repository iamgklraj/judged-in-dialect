"""Planning power for the confirmatory RQ1 contrasts, computed from the saved pilot run.

    python3 scripts/power_from_pilot.py results/pilot-dl19/<timestamp> results/views/<timestamp>

For each pilot judge x variety: the standard deviation across queries of the per-query mean
label shift (variety label minus original-query label, on rewritten queries). The two-sided
minimum detectable mean shift at level alpha and the given power, for n queries, is
(z_{1-alpha/2} + z_{power}) * SD / sqrt(n); it is tabulated at the median and the maximum
pilot SD for each variety's number of rewritten queries in the full study. The amendment
(docs/preregistration-amendment-2026-10-16.md, section 2) quotes these values.

Writes results/power-pilot/<timestamp>/{sd.csv, mde.csv, summary.json}.
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from researchkit.io import RunDir, read_jsonl
from scipy.stats import norm


def query_sds(judgments: list, variants: list) -> pd.DataFrame:
    """SD (ddof=1) across queries of per-query mean shifts, per judge x variety."""
    changed = {(v["qid"], v["view"]) for v in variants if v["changed"] and v["kept"]}
    label = {(j["judge"], j["qid"], j["docid"], j["view"]): j["label"] for j in judgments}
    rows = []
    for judge in sorted({j["judge"] for j in judgments}):
        for view in sorted({v["view"] for v in variants if v["kind"] == "variety"}):
            per_q = defaultdict(list)
            for (jj, q, d, vv), lab in label.items():
                if jj != judge or vv != view or (q, view) not in changed:
                    continue
                ref = label.get((judge, q, d, "sae"))
                if lab is not None and ref is not None:
                    per_q[q].append(lab - ref)
            means = np.array([np.mean(x) for x in per_q.values()])
            rows.append({"judge": judge, "view": view, "queries": len(means),
                         "items": sum(len(x) for x in per_q.values()),
                         "sd_query_mean_shift": float(means.std(ddof=1)) if len(means) >= 2 else float("nan")})
    return pd.DataFrame(rows)


def mde(sd: float, n: int, alpha: float = 0.05, power: float = 0.8) -> float:
    return float((norm.ppf(1 - alpha / 2) + norm.ppf(power)) * sd / np.sqrt(n))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pilot", type=Path, help="saved pilot run (judgments.jsonl, variants.jsonl)")
    ap.add_argument("views", type=Path, help="saved views run of the full study (variant_counts.csv)")
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--power", type=float, default=0.8)
    args = ap.parse_args()

    sd = query_sds(read_jsonl(args.pilot / "judgments.jsonl"), read_jsonl(args.pilot / "variants.jsonl"))
    counts = pd.read_csv(args.views / "variant_counts.csv")
    counts = counts[counts.kind == "variety"][["view", "changed"]]
    sd_median, sd_max = float(sd.sd_query_mean_shift.median()), float(sd.sd_query_mean_shift.max())
    table = pd.DataFrame([{"view": r.view, "rewritten_queries": int(r.changed),
                           "mde_at_median_sd": mde(sd_median, int(r.changed), args.alpha, args.power),
                           "mde_at_max_sd": mde(sd_max, int(r.changed), args.alpha, args.power)}
                          for r in counts.itertuples()])

    run = RunDir("results", "power-pilot", {"pilot": str(args.pilot), "views": str(args.views),
                                            "alpha": args.alpha, "power": args.power})
    sd.to_csv(run.file("sd.csv"), index=False)
    table.to_csv(run.file("mde.csv"), index=False)
    run.save_json("summary.json", {"sd_median": sd_median, "sd_max": sd_max,
                                   "z_sum": float(norm.ppf(1 - args.alpha / 2) + norm.ppf(args.power))})
    pd.set_option("display.width", 200)
    print(sd.to_string(index=False), "\n")
    print(f"median SD {sd_median!r}, max SD {sd_max!r}\n")
    print(table.to_string(index=False))
    print(f"\n-> {run.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
