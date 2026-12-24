r"""Write paper/results_values.tex and paper/results_skeleton.tex from a postlabel manifest.

    .venv/bin/python scripts/fill_results.py [--manifest results/postlabel-manifest-<ts>.env] [--out paper]

The manifest (written by scripts/postlabel.sh) holds VAR=path lines naming run folders:
MC_RUN, V2A3, V2REG, V2A3ALL, SEC, MITA3, MITREG, RQ2A3, NULLA3, RQ2REG, NULLREG, GAPA3, GAPREG,
SEL, A3S, PARSE (and FILT_LLM, FILT_LEX with --with-filters).

Every real number is truncated (never rounded) to 3 decimals by paper_tables.fmt; counts are
integers. Each macro is preceded by a "% run: <path>" comment. A missing run, file or column gives
\textbf{[MISSING: file:col]} instead of a crash. This script prints no values.

Macros (V = variety: Aave Indian Singapore Nigerian Appalachian Chicano; P = ensemble-median judge):
Meaning check (MC_RUN):
  \mcItemsLabelled            labelled rewrites, changed_share.csv kind=variety, variety=all
  \mcShareChangedAll, \mcShareChangedAllLo/Hi    share labelled changed (exact CI)
  \mcShareChangedV                               per variety
  \mcConfirmatoryPairs, \mcExcludedPairs         confirmatory.csv variety=all
  \kappaAuthorVolunteer(Lo/Hi), \kappaAuthorAudit(Lo/Hi)   kappa.csv, method unsure_as_category
  \kappaAuthorVolunteerDropped(Lo/Hi), \kappaAuthorAuditDropped(Lo/Hi)   method unsure_dropped
RQ1 confirmatory (V2A3/rq1_did.csv, family=confirmatory; BH at q=0.05):
  \rqOneNContrasts, \rqOneNSig, \rqOneNEquiv, \rqOneDidMin, \rqOneDidMax, \rqOneMdeMax,
  \rqOneItemsMissing (sum items_missing_label), \rqOneDidPV, \rqOneDidPVLo/Hi, \rqOnePbhPV
  \rqOneNullMeanP, \rqOneNullChurnP   (rq1_null.csv, judge=ensemble-median)
RQ1 secondary (SEC/rq1_secondary.csv, judge=ensemble-median, kind=variety): \rqOneQwkDiffMin, \rqOneQwkDiffMax
Amendment 2 (MITA3): \mitNEffects, \mitNRejectsMOne, \mitNRejectsMTwo, \mitNRemovesMOne, \mitNRemovesMTwo
  (mitigation_effects.csv); \ptwoNContrasts, \ptwoNAgree (prompt_robustness.csv, agree)
RQ2 (NULLA3/rq2_rank_correlation.csv, view != sae): \rqTwoTauMin, \rqTwoTauMax
RQ2 gaps (GAPA3): \rqTwoNGaps, \rqTwoNGapsSig (rq2_gaps.csv p_bh < 0.05),
  \rqTwoValidatedNotJudged (queries.csv sum)
Judge selection (SEL/selection.csv): \selChosenDLNineteen (judges with chosen_dl19 true)
RQ3 (rq3_ppi.csv coverage): \rqThreeCoverageMin/Max (RQ2A3), \rqThreeGapCoverageMin/Max (GAPA3), \rqThreeNominal
Amendment 3 (A3S): \aThreeContrasts, \aThreeAgree, \aThreeDiffer (a3_summary.csv sums),
  \aThreeGOneFlags (cutoff_accounting.csv g1_flag=yes), \aThreeUnexpected (sum unexpected_changes)
"""

import argparse
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper_tables import fmt, read_csv  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
VARIETIES = {"aave": "Aave", "indian": "Indian", "singapore": "Singapore", "nigerian": "Nigerian",
             "appalachian": "Appalachian", "chicano": "Chicano"}
PRIMARY = "ensemble-median"
Q = 0.05


def truthy(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().str.lower().isin(["true", "yes", "1", "1.0"])


def tex_escape(s: str) -> str:
    return re.sub(r"([_&%#$])", r"\\\1", s)


class Values:
    def __init__(self, runs: dict):
        self.runs, self.lines, self.names = runs, [], []

    def _csv(self, var, name):
        run = self.runs.get(var)
        if not run:
            return None, f"{var}/{name}"
        path = Path(run) / name
        if not path.is_absolute():
            path = ROOT / path
        if not path.is_file():
            return None, f"{run}/{name}"
        try:
            return read_csv(path), f"{run}/{name}"
        except Exception:  # an unreadable table is reported as missing, not a crash
            return None, f"{run}/{name}"

    def put(self, macro, var, name, col, compute, kind="real"):
        """compute(df) -> value; any KeyError/IndexError/ValueError or NaN marks it missing."""
        df, where = self._csv(var, name)
        value = None
        if df is not None:
            try:
                value = compute(df)
            except (KeyError, IndexError, ValueError, TypeError):
                value = None
        if value is None or (not isinstance(value, str) and pd.isna(value)):
            text = r"\textbf{[MISSING: " + tex_escape(f"{name}:{col}") + "]}"
        elif kind == "int":
            text = str(int(value))
        elif kind == "text":
            text = value
        else:
            text = fmt(float(value))
        self.names.append(macro)
        self.lines += [f"% run: {where} [{col}]", f"\\newcommand{{\\{macro}}}{{{text}}}"]


def one(df, **where):
    for k, v in where.items():
        df = df[df[k].astype(str) == v]
    if len(df) != 1:
        raise ValueError(f"{len(df)} rows for {where}")
    return df.iloc[0]


def kappa_row(df, comparison, method):
    return one(df, comparison=comparison, method=method)


def build(runs: dict) -> Values:
    v = Values(runs)
    # meaning check
    v.put("mcItemsLabelled", "MC_RUN", "changed_share.csv", "labelled",
          lambda d: one(d, kind="variety", variety="all")["labelled"], "int")
    for suf, col in (("", "share_changed"), ("Lo", "ci_lo"), ("Hi", "ci_hi")):
        v.put("mcShareChangedAll" + suf, "MC_RUN", "changed_share.csv", col,
              lambda d, c=col: one(d, kind="variety", variety="all")[c])
    for key, name in VARIETIES.items():
        v.put("mcShareChanged" + name, "MC_RUN", "changed_share.csv", "share_changed",
              lambda d, k=key: one(d, kind="variety", variety=k)["share_changed"])
    v.put("mcConfirmatoryPairs", "MC_RUN", "confirmatory.csv", "confirmatory_pairs",
          lambda d: one(d, variety="all")["confirmatory_pairs"], "int")
    v.put("mcExcludedPairs", "MC_RUN", "confirmatory.csv", "excluded",
          lambda d: one(d, variety="all")["excluded"], "int")
    kd, _ = v._csv("MC_RUN", "kappa.csv")
    for macro, comp in (("kappaAuthorVolunteer", "volunteer"), ("kappaAuthorAudit", "audit")):
        if kd is not None and "comparison" in kd and not (kd["comparison"].astype(str) == comp).any():
            # no rows for this comparison (deviation D-V1: no second rater), so no macro is defined
            v.lines.append(f"% {macro}*: not defined; kappa.csv has no '{comp}' rows (deviation D-V1)")
            continue
        for msuf, method in (("", "unsure_as_category"), ("Dropped", "unsure_dropped")):
            for suf, col in (("", "kappa"), ("Lo", "ci_lo"), ("Hi", "ci_hi")):
                v.put(macro + msuf + suf, "MC_RUN", "kappa.csv", col,
                      lambda d, c=col, k=comp, m=method: kappa_row(d, k, m)[c])
    # RQ1 confirmatory
    conf = lambda d: d[d["family"] == "confirmatory"]  # noqa: E731
    v.put("rqOneNContrasts", "V2A3", "rq1_did.csv", "family", lambda d: len(conf(d)), "int")
    v.put("rqOneNSig", "V2A3", "rq1_did.csv", "p_bh", lambda d: int((conf(d)["p_bh"] < Q).sum()), "int")
    v.put("rqOneNEquiv", "V2A3", "rq1_did.csv", "equivalent", lambda d: int(truthy(conf(d)["equivalent"]).sum()), "int")
    v.put("rqOneDidMin", "V2A3", "rq1_did.csv", "did", lambda d: conf(d)["did"].min())
    v.put("rqOneDidMax", "V2A3", "rq1_did.csv", "did", lambda d: conf(d)["did"].max())
    v.put("rqOneMdeMax", "V2A3", "rq1_did.csv", "mde", lambda d: conf(d)["mde"].max())
    v.put("rqOneItemsMissing", "V2A3", "rq1_did.csv", "items_missing_label",
          lambda d: conf(d)["items_missing_label"].sum(), "int")
    for key, name in VARIETIES.items():
        for suf, col in (("", "did"), ("Lo", "ci_lo"), ("Hi", "ci_hi")):
            v.put(f"rqOneDidP{name}{suf}", "V2A3", "rq1_did.csv", col,
                  lambda d, k=key, c=col: one(d, judge=PRIMARY, variety=k)[c])
        dd, _ = v._csv("V2A3", "rq1_did.csv")
        if dd is not None and "family" in dd and "variety" in dd and \
                (dd[(dd["variety"].astype(str) == key) & (dd["judge"].astype(str) == PRIMARY)]["family"] == "descriptive").all() and \
                (dd["variety"].astype(str) == key).any():
            # a descriptive variety (Chicano English) is outside the BH family, so it has no p_bh
            v.lines.append(f"% rqOnePbhP{name}: not defined; {key} is descriptive (no BH-corrected p)")
            continue
        v.put(f"rqOnePbhP{name}", "V2A3", "rq1_did.csv", "p_bh",
              lambda d, k=key: one(d, judge=PRIMARY, variety=k)["p_bh"])
    v.put("rqOneNullMeanP", "V2A3", "rq1_null.csv", "mean_delta", lambda d: one(d, judge=PRIMARY)["mean_delta"])
    v.put("rqOneNullChurnP", "V2A3", "rq1_null.csv", "churn", lambda d: one(d, judge=PRIMARY)["churn"])
    sec = lambda d: d[(d["judge"] == PRIMARY) & (d["kind"] == "variety")]["qwk_diff"]  # noqa: E731
    v.put("rqOneQwkDiffMin", "SEC", "rq1_secondary.csv", "qwk_diff", lambda d: sec(d).min())
    v.put("rqOneQwkDiffMax", "SEC", "rq1_secondary.csv", "qwk_diff", lambda d: sec(d).max())
    # amendment 2
    v.put("mitNEffects", "MITA3", "mitigation_effects.csv", "mitigation", lambda d: len(d), "int")
    for m, name in (("m1", "MOne"), ("m2", "MTwo")):
        sel = lambda d, m=m: d[d["mitigation"].astype(str).str.lower() == m]  # noqa: E731
        v.put(f"mitNRejects{name}", "MITA3", "mitigation_effects.csv", "rejects",
              lambda d, s=sel: int(truthy(s(d)["rejects"]).sum()) if len(s(d)) else None, "int")
        v.put(f"mitNRemoves{name}", "MITA3", "mitigation_effects.csv", "removes",
              lambda d, s=sel: int(truthy(s(d)["removes"]).sum()) if len(s(d)) else None, "int")
    v.put("ptwoNContrasts", "MITA3", "prompt_robustness.csv", "agree", lambda d: len(d), "int")
    v.put("ptwoNAgree", "MITA3", "prompt_robustness.csv", "agree", lambda d: int(truthy(d["agree"]).sum()), "int")
    # RQ2
    tau = lambda d: d[d["view"].astype(str) != "sae"]["tau_vs_nist"]  # noqa: E731
    v.put("rqTwoTauMin", "NULLA3", "rq2_rank_correlation.csv", "tau_vs_nist", lambda d: tau(d).min())
    v.put("rqTwoTauMax", "NULLA3", "rq2_rank_correlation.csv", "tau_vs_nist", lambda d: tau(d).max())
    v.put("rqTwoNGaps", "GAPA3", "rq2_gaps.csv", "gap", lambda d: len(d), "int")
    v.put("rqTwoNGapsSig", "GAPA3", "rq2_gaps.csv", "p_bh", lambda d: int((d["p_bh"] < Q).sum()), "int")
    v.put("rqTwoValidatedNotJudged", "GAPA3", "queries.csv", "validated_not_judged",
          lambda d: d["validated_not_judged"].sum(), "int")
    v.put("selChosenDLNineteen", "SEL", "selection.csv", "chosen_dl19",
          lambda d: tex_escape(", ".join(d[truthy(d["chosen_dl19"])]["judge"].astype(str))) or None, "text")
    # RQ3
    for macro, var in (("rqThreeCoverage", "RQ2A3"), ("rqThreeGapCoverage", "GAPA3")):
        v.put(macro + "Min", var, "rq3_ppi.csv", "coverage", lambda d: d["coverage"].min())
        v.put(macro + "Max", var, "rq3_ppi.csv", "coverage", lambda d: d["coverage"].max())
    v.put("rqThreeNominal", "RQ2A3", "rq3_ppi.csv", "nominal", lambda d: d["nominal"].iloc[0])
    # amendment 3
    for macro, col in (("aThreeContrasts", "contrasts"), ("aThreeAgree", "agree")):
        v.put(macro, "A3S", "a3_summary.csv", col, lambda d, c=col: d[c].sum(), "int")
    # the 'differ' column lists the differing cells as text, so the count is contrasts - agree
    v.put("aThreeDiffer", "A3S", "a3_summary.csv", "contrasts-agree",
          lambda d: (d["contrasts"] - d["agree"]).sum(), "int")
    v.put("aThreeGOneFlags", "A3S", "cutoff_accounting.csv", "g1_flag", lambda d: int(truthy(d["g1_flag"]).sum()), "int")
    v.put("aThreeUnexpected", "A3S", "cutoff_accounting.csv", "unexpected_changes",
          lambda d: d["unexpected_changes"].sum(), "int")
    # prose macros for the Results and Conclusion (scripts/fill_results_prose.py, added 2026-12-21)
    if "RETEST" not in v.runs:  # the cited test-retest run: the newest under results/test-retest/
        rt = sorted((ROOT / "results" / "test-retest").glob("*/retest.csv"))
        if rt:
            v.runs["RETEST"] = str(rt[-1].parent.relative_to(ROOT))
    from fill_results_prose import add_prose
    add_prose(v)
    return v


SKELETON = r"""%% Results draft generated by scripts/fill_results.py. Neutral wording only: direction
%% words are chosen later from docs/prewritten-outcome-text-2026-12-02.md. Needs results_values.tex.
%% Not yet \input from main.tex.
\subsection{RQ1: Label shift under English-variety rewrites}
Of the \rqOneNContrasts{} confirmatory contrasts, \rqOneNSig{} were significant after
Benjamini--Hochberg correction ($q=0.05$) and \rqOneNEquiv{} were classified equivalent
within the $\pm0.1$ margin. The difference-in-differences estimates ranged from \rqOneDidMin{}
to \rqOneDidMax{}; the largest minimum detectable effect was \rqOneMdeMax{}, and
\rqOneItemsMissing{} items lacked a label. For the median judge, the null perturbation gave a mean
shift of \rqOneNullMeanP{} and a churn of \rqOneNullChurnP{}.
\input{tables/tab_rq1_did}
\input{tables/tab_rq1_null}
\input{tables/tab_rq1_shift}
\input{tables/tab_rq1_churn}
\input{tables/tab_rq1_agreement}
\input{tables/tab_rq1_interjudge}
\input{tables/tab_rq1_ablation}
\input{tables/tab_rq1_secondary}
For the median judge, the QWK difference against the original queries ranged from
\rqOneQwkDiffMin{} to \rqOneQwkDiffMax{} across varieties.

Of the \mitNEffects{} mitigation contrasts, the BH test rejected \mitNRejectsMOne{} for M1 and
\mitNRejectsMTwo{} for M2; the removal criterion was met \mitNRemovesMOne{} and \mitNRemovesMTwo{}
times. Under the paraphrased prompt, \ptwoNAgree{} of \ptwoNContrasts{} contrasts agreed with the
standard prompt.

\subsection{RQ2: System orderings and measured dialect gaps}
Kendall's $\tau$ against the NIST ordering ranged from \rqTwoTauMin{} to \rqTwoTauMax{} across judges
and varieties. Of the \rqTwoNGaps{} gaps on the human-validated rewrites, \rqTwoNGapsSig{} were
significant after correction; \rqTwoValidatedNotJudged{} validated rewrites had been dropped by the
LLM filter. The judges chosen on DL 2019 were \selChosenDLNineteen{}.

\subsection{RQ3: Prediction-powered correction}
Interval coverage (nominal \rqThreeNominal{}) ranged from \rqThreeCoverageMin{} to
\rqThreeCoverageMax{} for the system-mean target and from \rqThreeGapCoverageMin{} to
\rqThreeGapCoverageMax{} for the gap target.

\subsection{Sensitivity to the cut-off rule}
Of \aThreeContrasts{} contrasts compared between the amended and the as-registered analysis,
\aThreeAgree{} agreed and \aThreeDiffer{} differed. \aThreeGOneFlags{} judge--view cells reached the
2\% flag, and \aThreeUnexpected{} labels changed unexpectedly.
\input{tables/tab_a3_sensitivity}
"""


def read_manifest(path: Path) -> dict:
    runs = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^([A-Z0-9_]+)=(.*)$", line.strip())
        if m and m.group(2):
            runs[m.group(1)] = m.group(2).strip().strip('"')
    return runs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--manifest", type=Path, help="default: newest results/postlabel-manifest-*.env")
    ap.add_argument("--out", type=Path, default=ROOT / "paper", help="folder for the two .tex files")
    args = ap.parse_args(argv)
    manifest = args.manifest
    if manifest is None:
        found = sorted((ROOT / "results").glob("postlabel-manifest-*.env"))
        if not found:
            ap.error("no results/postlabel-manifest-*.env; pass --manifest")
        manifest = found[-1]
    runs = read_manifest(manifest)
    values = build(runs)
    head = ["% Generated by scripts/fill_results.py; do not edit. Values truncated to 3 decimals.",
            f"% manifest: {manifest}", "% Macro list: see the docstring of scripts/fill_results.py.", ""]
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "results_values.tex").write_text("\n".join(head + values.lines) + "\n", encoding="utf-8")
    (args.out / "results_skeleton.tex").write_text(SKELETON, encoding="utf-8")
    missing = sum("[MISSING:" in line for line in values.lines)
    print(f"wrote {args.out / 'results_values.tex'} ({len(values.names)} macros, {missing} missing) "
          f"and {args.out / 'results_skeleton.tex'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
