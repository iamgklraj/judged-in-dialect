"""Go/no-go numbers for the pilot, computed from a saved run (criteria: docs/plan.md).

    python3 scripts/pilot_report.py results/pilot-dl19/<timestamp>

Prints G1-G4 with the values behind each verdict, the agreement and label-shift tables,
and the rewrite/filter counts per variety. Everything is read from the run directory.
"""

import json
import sys
from pathlib import Path

import pandas as pd


def main(run: Path) -> int:
    agree = pd.read_csv(run / "rq1_agreement.csv")
    shift = pd.read_csv(run / "rq1_shift.csv")
    counts = pd.read_csv(run / "variant_counts.csv")
    judge_stats = pd.read_csv(run / "judge_stats.csv")
    rows = [json.loads(line) for line in (run / "judgments.jsonl").read_text().splitlines()]
    j = pd.DataFrame(rows)
    pd.set_option("display.width", 220, "display.max_columns", 30)

    print(f"run: {run}\n")
    # G1: unparseable after one retry, per judge (over distinct prompts and over all judgments)
    g1 = {r.judge: r.failed / r.prompts for r in judge_stats.itertuples()}
    print("G1 pipeline -- unparseable share of distinct prompts per judge:",
          {k: round(v, 4) for k, v in g1.items()}, "->", "PASS" if max(g1.values()) <= 0.02 else "FAIL")
    print("   statuses:", {r.judge: r.statuses for r in judge_stats.itertuples()} if "statuses" in judge_stats else "")
    # G2: rewrite rate and filter keep rate per variety
    var = counts[counts.kind == "variety"].copy()
    var["rewrite_rate"] = var.changed / var.queries
    var["keep_rate"] = (var.changed - var.dropped_by_filter) / var.changed
    g2 = bool(((var.rewrite_rate >= 0.40) & (var.keep_rate >= 0.80)).all())
    print("\nG2 rewrites:\n" + var[["view", "queries", "changed", "dropped_by_filter", "kept", "rewrite_rate", "keep_rate"]]
          .round(3).to_string(index=False), "\n   ->", "PASS" if g2 else "FAIL")
    # G3: SAE kappa vs NIST
    sae = agree[agree.view == "sae"][["judge", "pairs", "unparsed", "kappa", "kappa_binary", "qwk", "accuracy", "fnr", "fpr"]]
    g3 = bool(((sae.kappa >= 0.20) | (sae.kappa_binary >= 0.35)).any())
    print("\nG3 judge validity (SAE view vs NIST):\n" + sae.round(3).to_string(index=False), "\n   ->", "PASS" if g3 else "FAIL")
    # G4: shift with CI excluding 0 and |mean| >= 0.05, or every CI half-width <= 0.15
    v = shift[shift.kind == "variety"].copy()
    v["half_width"] = (v.ci_hi - v.ci_lo) / 2
    sig = v[((v.ci_lo > 0) | (v.ci_hi < 0)) & (v.mean_shift.abs() >= 0.05)]
    tight = bool((v.half_width <= 0.15).all())
    print("\nG4 label shift per judge x variety (rewritten queries only):\n" +
          v[["judge", "view", "n", "queries", "mean_shift", "ci_lo", "ci_hi", "half_width", "frac_changed",
             "frac_down", "frac_up", "frac_lost_relevance", "p_shift_bh", "p_equivalent", "kappa_variant", "kappa_sae"]]
          .round(3).to_string(index=False))
    print("   CI excludes 0 with |shift| >= 0.05:", len(sig), "; all half-widths <= 0.15:", tight,
          "->", "PASS" if (len(sig) or tight) else "FAIL")
    print("\nAgreement with NIST for every view:\n" +
          agree[agree.kind != "ablation"][["judge", "view", "pairs", "unparsed", "kappa", "kappa_binary", "accuracy", "fnr", "fpr"]]
          .round(3).to_string(index=False))
    print("\nGO" if (max(g1.values()) <= 0.02 and g2 and g3) else "\nNO-GO", "(decision rule: G1-G3 pass; G4 sets the framing)")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
