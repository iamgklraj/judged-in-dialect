#!/usr/bin/env python
"""RQ2's judge-selection robustness (analysis plan amendment 1, section 2): the RQ2 judges chosen on TREC
DL 2019 alone, and RQ2 evaluated on TREC DL 2020 alone.

    python scripts/rq2_judge_selection.py --rq1 results/full-rq1-v2-a3-human/<ts> \\
        --rq2 results/full-rq2-null-a3/<ts> \\
        --human-labels data/processed/trec-dl-2019-2020/meaning_check/human_labels.csv

What amendment 1 (docs/preregistration-amendment-2026-10-16.md) specifies, and this script implements:
  section 2, RQ2:  "Judge-selection robustness. Judges are chosen on DL 2019 and evaluated on DL 2020."
The choice it repeats is the plan's (docs/plan.md, "Full study design", fixed 2026-10-14):
  "the two most valid judges from RQ1 (highest SAE kappa) judge the depth-10 pools"
That choice was made on all 97 queries, from results/full-rq1-nofilter/20261014T181702Z
(rq1_agreement.csv), and gave the RQ2 judges of configs/full_rq2.yaml. RQ2 then evaluates them on the
same queries. Choosing on 2019 and evaluating on 2020 removes that overlap. Implementation note:
docs/amendment-1-rq2-implementation-notes-2026-10-21.md.

1. Choose on DL 2019 (from --rq1, an RQ1 run).
   - The criterion: per candidate judge, Cohen's kappa on the four grades, against NIST, on the
     original queries ('sae'). It is computed over the RQ1 pairs of the DL 2019 queries that have a
     parsed label: the 'kappa' of rq1_agreement.csv, computed the same way (metrics.agreement) on
     DL 2019 alone.
   - The --select highest are chosen (default 2, "the two most valid judges"). Ties go to the higher
     binary kappa, then the judge name.
   - The candidates (--candidates) default to the four judges of the plan, those of the run that made
     the choice: llama3.1-8b, gemma3-12b, phi4-14b, qwen2.5-14b. gpt-oss-20b was added by amendment 1
     after the choice, and judged no RQ2 pool.
   - The same ranking on all queries of the run is reported beside it, as are the RQ2 run's own judges
     (the registered choice).
2. Evaluate on DL 2020 (from --rq2, an RQ2 run), for each chosen judge the RQ2 run judged. These are
   RQ2's analyses with the pipeline's own functions and the run's settings, on the DL 2020 queries only:
   - system orderings and significance decisions against NIST (analysis.rq2_rankings), with the
     null-perturbation noise floor when the run judged it (pool.null_view);
   - the measured gaps under the five label conditions (analysis.rq2_gaps, analysis.gap_inflation).
     With --human-labels they are on the human-validated rewrites, the confirmatory rule of
     scripts/rq2_human_gaps.py. With --no-human-labels they use the run's kept rewrites.
   A chosen judge without RQ2 labels cannot be evaluated without new judging. It is reported, not
   evaluated. RQ3 is not part of this bullet of RQ2, so it is not computed.
The TREC DL year of each query comes from the data manifest (--manifest; default: next to the RQ1 run's
data.queries), as in scripts/rq1_secondary.py.

Writes results/rq2-judge-selection/<UTC timestamp>/:
  selection.csv                 per candidate judge:
                                - items, kappa and binary kappa on DL 2019, and on all queries;
                                - the rank and choice in each;
                                - whether the RQ2 run judged it, and whether it was evaluated
  rq2_systems_dl20.csv, rq2_rank_correlation_dl20.csv, rq2_significance_dl20.csv,
  rq2_unjudged_dl20.csv         analysis.rq2_rankings on the DL 2020 queries
  rq2_gaps_dl20.csv, rq2_gap_inflation_dl20.csv
                                analysis.rq2_gaps and gap_inflation on the DL 2020 queries
  queries.csv                   the year split: RQ1 queries and pairs and RQ2 queries per year (view
                                "(all)"), and the DL 2020 gap queries per variety
  summary.md
It makes no model call and prints only the output folder.
"""

import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(PROJECT / "vendor"))

from researchkit import RunDir  # noqa: E402

from p01_dialect_llm_judges import analysis, data, metrics, pipeline  # noqa: E402


def _script(name: str):
    """A sibling script as a module (under a private name, so nothing else on sys.path is shadowed)."""
    spec = importlib.util.spec_from_file_location(f"_rq2_judge_selection_{name}", PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rs = _script("rq1_secondary")      # load_run, query_collections, default_manifest
hg = _script("rq2_human_gaps")     # load_rq2_run, human_labels, restrict, gap_queries
ORIGINAL = "sae"
CHOOSE_ON, EVALUATE_ON = "DL19", "DL20"
DEFAULT_CANDIDATES = ("llama3.1-8b", "gemma3-12b", "phi4-14b", "qwen2.5-14b")
SELECTION_COLUMNS = ["judge", "items_dl19", "unparsed_dl19", "kappa_dl19", "kappa_binary_dl19", "rank_dl19",
                     "chosen_dl19", "items_all", "unparsed_all", "kappa_all", "kappa_binary_all", "rank_all",
                     "chosen_all", "rq2_judge", "evaluated_dl20"]


# ---------------------------------------------------------------- 1. the choice

def agreement_on(lab: dict, pairs: list, queries: set, t: int) -> dict:
    """Cohen's kappa (four grades and binary) of one judge against NIST on the original queries, over
    the RQ1 pairs of ``queries`` with a parsed label (rq1_tables' agreement for the 'sae' view)."""
    items = [(lab.get((q, d, ORIGINAL)), g) for q, d, g in pairs if q in queries]
    ok = [(x, g) for x, g in items if x is not None]
    a = metrics.agreement([x for x, _ in ok], [g for _, g in ok], t)
    return {"items": len(ok), "unparsed": len(items) - len(ok), "kappa": a["kappa"], "kappa_binary": a["kappa_binary"]}


def _ranks(rows: list, scope: str, select: int) -> None:
    """Rank 1 = highest kappa; ties: higher binary kappa, then the judge name. A NaN kappa ranks last."""
    def key(r):
        k, b = r[f"kappa_{scope}"], r[f"kappa_binary_{scope}"]
        return (k != k, -(k if k == k else 0.0), -(b if b == b else 0.0), r["judge"])
    for i, r in enumerate(sorted(rows, key=key), 1):
        r[f"rank_{scope}"] = i
        r[f"chosen_{scope}"] = bool(i <= select and r[f"kappa_{scope}"] == r[f"kappa_{scope}"])


def choose(labels: dict, pairs: list, years: dict, candidates: list, t: int, select: int) -> pd.DataFrame:
    """The candidates ranked by their agreement with NIST on the original queries: on DL 2019 (the
    choice) and on every query of the run (for reference)."""
    dl19 = {q for q, _, _ in pairs if years.get(q) == CHOOSE_ON}
    every = {q for q, _, _ in pairs}
    rows = []
    for j in candidates:
        r = {"judge": j}
        for scope, qs in (("dl19", dl19), ("all", every)):
            a = agreement_on(labels[j], pairs, qs, t)
            r.update({f"items_{scope}": a["items"], f"unparsed_{scope}": a["unparsed"], f"kappa_{scope}": a["kappa"],
                      f"kappa_binary_{scope}": a["kappa_binary"]})
        rows.append(r)
    for scope in ("dl19", "all"):
        _ranks(rows, scope, select)
    return pd.DataFrame(rows).sort_values("rank_dl19").reset_index(drop=True)


# ---------------------------------------------------------------- 2. the evaluation on DL 2020

def evaluate(run: dict, judges: list, years: dict, views_gaps) -> dict:
    """RQ2's orderings, significance decisions and gaps for ``judges`` on the DL 2020 queries, with the
    run's settings. ``views_gaps``: the views of the gap analysis (human-validated or the run's)."""
    ev, cfg, views = run["ev"], run["cfg"], run["views"]
    dl20 = sorted(q for q in run["qrels"] if years.get(q) == EVALUATE_ON)
    qrels20 = {q: run["qrels"][q] for q in dl20}
    labels = {j: run["labels"][j] for j in judges}
    depth = int((cfg.get("pool") or {}).get("depth", ev["k"]))
    pool20 = data.build_pool(run["runs"][ORIGINAL], depth, set(dl20) & set(run["queries"]))
    null = (cfg.get("pool") or {}).get("null_view") and pipeline.NULL_VIEW in views.controls()
    out = {"dl20": dl20}
    if labels and pool20:
        systems, corr, sig, unj, _ = analysis.rq2_rankings(labels, qrels20, run["runs"][ORIGINAL], pool20, views, ev,
                                                           extra_views=[pipeline.NULL_VIEW] if null else ())
        gaps, _ = analysis.rq2_gaps(labels, qrels20, run["runs"], views_gaps, ev)
        out.update(systems=systems, corr=corr, sig=sig, unj=unj, gaps=gaps, inflation=analysis.gap_inflation(gaps))
    return out


def split_table(pairs: list, years: dict, run: dict, views_gaps) -> pd.DataFrame:
    rows = []
    for year in (CHOOSE_ON, EVALUATE_ON):
        rows.append({"collection": year, "view": "(all)", "rq1_queries": len({q for q, _, _ in pairs if years.get(q) == year}),
                     "rq1_pairs": sum(years.get(q) == year for q, _, _ in pairs),
                     "rq2_queries": sum(years.get(q) == year for q in run["qrels"]), "gap_queries": np.nan})
    qrels20 = {q: g for q, g in run["qrels"].items() if years.get(q) == EVALUATE_ON}
    for v in run["views"].varieties()[1:]:
        rows.append({"collection": EVALUATE_ON, "view": v, "rq1_queries": np.nan, "rq1_pairs": np.nan,
                     "rq2_queries": np.nan, "gap_queries": len(hg.gap_queries(views_gaps, qrels20, run["runs"], v))})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- summary.md

def summary_markdown(info: dict, selection: pd.DataFrame, res: dict) -> str:
    md = pipeline._md_table
    parts = ["# RQ2 judge-selection robustness: chosen on TREC DL 2019, evaluated on TREC DL 2020\n\n"
             "Analysis plan amendment 1, section 2: \"Judges are chosen on DL 2019 and evaluated on DL 2020.\" "
             "The criterion is the plan's: \"the two most valid judges from RQ1 (highest SAE kappa)\". Implementation "
             "note: docs/amendment-1-rq2-implementation-notes-2026-10-21.md.\n"]
    if info["simulated"]:
        parts.append("\n> **Simulated runs** (synthetic data and/or `mock` judges). These numbers only show that the "
                     "analysis works; they say nothing about real LLM judges.\n")
    parts.append(f"\n- RQ1 run (the choice): `{info['rq1']}`; RQ2 run (the evaluation): `{info['rq2']}`\n"
                 f"- years: `{info['manifest']}`; candidates: {', '.join(info['candidates'])}; chosen: {info['select']}\n"
                 f"- chosen on DL 2019: {', '.join(info['chosen']) or 'none'}; on all queries of the RQ1 run: "
                 f"{', '.join(info['chosen_all'])}; the RQ2 run's judges (the registered choice): "
                 f"{', '.join(info['registered'])}\n"
                 f"- the DL 2019 choice {'equals' if set(info['chosen']) == set(info['registered']) else 'differs from'} "
                 "the registered choice\n"
                 f"- evaluated on DL 2020: {', '.join(info['evaluated']) or 'none'}"
                 + (f"; not evaluable (no RQ2 labels): {', '.join(info['not_evaluable'])}" if info["not_evaluable"] else "")
                 + "\n"
                 f"- gaps: {info['gap_rule']}\n"
                 f"- statistics: the RQ2 run's settings ({info['n_boot']:,} resamples, {info['n_perm']:,} permutations, "
                 f"seed {info['seed']})\n")
    parts += ["\n## The choice\n\n", md(selection, ["judge", "items_dl19", "kappa_dl19", "kappa_binary_dl19", "rank_dl19",
                                                    "chosen_dl19", "kappa_all", "rank_all", "chosen_all", "rq2_judge",
                                                    "evaluated_dl20"])]
    corr = res.get("corr")
    if corr is not None and len(corr):
        parts += ["\n## DL 2020: system orderings against NIST (condensed lists) and the judge's own original-query "
                  "ordering\n\n", md(corr, ["judge", "view", "queries", "tau_vs_nist_condensed", "tau_ap_vs_nist_condensed",
                                           "discordant_vs_nist_condensed", "tau_vs_judge_sae"])]
        parts += ["\n## DL 2020: significance decisions against NIST\n\n",
                  md(res["sig"], ["judge", "view", "queries", "agreement", "agreement_vs_nist_condensed", "missed",
                                  "spurious", "reversed"])]
    gaps = res.get("gaps")
    if gaps is not None and len(gaps):
        mean_gap = gaps.groupby(["view", "judge", "condition"], as_index=False, sort=False).agg(
            queries=("queries", "first"), gap=("gap", "mean"))
        parts += ["\n## DL 2020: measured gap in nDCG@10, mean over systems\n\n", md(mean_gap, ["view", "judge",
                                                                                              "condition", "queries",
                                                                                              "gap"])]
    parts.append("\nFiles: " + ", ".join(f"`{f}`" for f in info["files"]) + ".\n")
    return "".join(parts)


# ---------------------------------------------------------------- command line

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rq1", type=Path, required=True, help="an RQ1 run whose original-query labels make the choice")
    ap.add_argument("--rq2", type=Path, required=True, help="an RQ2 run (with pool) for the DL 2020 evaluation")
    human_arg = ap.add_mutually_exclusive_group(required=True)
    human_arg.add_argument("--human-labels", type=Path, help="the author's labels: the gaps on the human-validated "
                                                             "rewrites (scripts/rq2_human_gaps.py's rule)")
    human_arg.add_argument("--no-human-labels", action="store_true", help="gaps on the RQ2 run's kept rewrites")
    ap.add_argument("--manifest", type=Path, help="manifest.json of the merged TREC DL 2019+2020 data; default: the "
                                                  "one next to the RQ1 run's data.queries")
    ap.add_argument("--candidates", help="comma-separated candidate judges (default: " + ", ".join(DEFAULT_CANDIDATES) + ")")
    ap.add_argument("--select", type=int, default=2, help="how many judges are chosen (default 2)")
    ap.add_argument("--results-dir", default="results", help="outputs go to <results-dir>/rq2-judge-selection/<UTC>/")
    args = ap.parse_args(argv)

    rq1 = rs.load_run(args.rq1)
    pairs, labels1 = rq1["pairs"], rq1["labels"]
    if not pairs:
        raise SystemExit(f"--rq1 {args.rq1}: the run has no RQ1 pairs")
    manifest = args.manifest or rs.default_manifest(rq1["cfg"])
    if manifest is None:
        raise SystemExit("no data manifest to tell TREC DL 2019 from 2020: pass --manifest")
    years = rs.query_collections(manifest)
    if not any(years.get(q) == CHOOSE_ON for q, _, _ in pairs):
        raise SystemExit(f"--rq1 {args.rq1}: no RQ1 pair of a {CHOOSE_ON} query in {manifest}")
    candidates = args.candidates.split(",") if args.candidates else list(DEFAULT_CANDIDATES)
    lacking = [j for j in candidates if j not in labels1]
    if lacking:
        raise SystemExit(f"--rq1 {args.rq1}: no labels for candidate(s) {lacking}")
    ev1 = {**pipeline.EVAL_DEFAULTS, **(rq1["cfg"].get("evaluation") or {})}
    selection = choose(labels1, pairs, years, candidates, int(ev1["rel_threshold"]), args.select)

    run = hg.load_rq2_run(args.rq2)
    registered = [j for j in run["labels"] if not j.startswith("ensemble")]
    chosen = list(selection.loc[selection["chosen_dl19"], "judge"])
    evaluated = [j for j in chosen if j in run["labels"]]
    selection["rq2_judge"] = selection["judge"].isin(registered)
    selection["evaluated_dl20"] = selection["judge"].isin(evaluated)
    loaded = None
    if args.human_labels:
        if not args.human_labels.is_file():
            raise SystemExit(f"--human-labels {args.human_labels}: no such file")
        human, loaded = hg.human_labels(args.human_labels, run["records"])
        views_gaps, _ = hg.restrict(run["records"], human, args.human_labels)
        gap_rule = (f"on the human-validated rewrites (`{args.human_labels}`: changed, labelled same need by the "
                    "author, and judged by the run)")
    else:
        views_gaps = run["views"]
        gap_rule = "on the RQ2 run's kept rewrites (--no-human-labels; not the confirmatory rule)"
    if not any(years.get(q) == EVALUATE_ON for q in run["qrels"]):
        raise SystemExit(f"--rq2 {args.rq2}: no {EVALUATE_ON} query in {manifest}")
    res = evaluate(run, evaluated, years, views_gaps)

    out = RunDir(args.results_dir, "rq2-judge-selection", {
        "analysis": "rq2_judge_selection", "rq1_run": str(args.rq1), "rq2_run": str(args.rq2),
        "manifest": str(manifest), "human_labels": str(args.human_labels) if args.human_labels else None,
        "candidates": candidates, "select": args.select, "chosen_dl19": chosen, "evaluated_dl20": evaluated,
        "n_boot": int(run["ev"]["n_boot"]), "n_perm": int(run["ev"]["n_perm"]), "seed": int(run["ev"]["seed"]),
        "amendment": "docs/preregistration-amendment-2026-10-16.md, section 2 (judge-selection robustness)"})
    files = []
    tables = {"selection.csv": selection[SELECTION_COLUMNS], "rq2_systems_dl20.csv": res.get("systems"),
              "rq2_rank_correlation_dl20.csv": res.get("corr"), "rq2_significance_dl20.csv": res.get("sig"),
              "rq2_unjudged_dl20.csv": res.get("unj"), "rq2_gaps_dl20.csv": res.get("gaps"),
              "rq2_gap_inflation_dl20.csv": res.get("inflation"),
              "queries.csv": split_table(pairs, years, run, views_gaps)}
    for name, df in tables.items():
        if df is not None and len(df):
            df.to_csv(out.file(name), index=False)
            files.append(name)
    files.append("summary.md")
    info = {"rq1": str(args.rq1), "rq2": str(args.rq2), "manifest": str(manifest), "candidates": candidates,
            "select": args.select, "chosen": chosen, "chosen_all": list(selection.loc[selection["chosen_all"], "judge"]),
            "registered": registered, "evaluated": evaluated, "not_evaluable": [j for j in chosen if j not in evaluated],
            "gap_rule": gap_rule, "n_boot": int(run["ev"]["n_boot"]), "n_perm": int(run["ev"]["n_perm"]),
            "seed": int(run["ev"]["seed"]), "files": files, "human": loaded,
            "simulated": pipeline._is_simulated(run["cfg"]) or pipeline._is_simulated(rq1["cfg"])}
    out.file("summary.md").write_text(summary_markdown(info, selection, res), encoding="utf-8")
    print(f"-> {out.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
