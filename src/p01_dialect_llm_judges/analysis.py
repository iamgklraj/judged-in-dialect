"""The analyses behind RQ1-RQ3, returned as pandas DataFrames.

Inputs are the plain structures the pipeline builds:

    labels  {judge: {(qid, docid, view): label or None}}
    views   dialects.Views (kept query text per (qid, view))
    qrels   {qid: {docid: grade}}
    runs    {view: {system: {qid: [docid, ...]}}}

Uncertainty comes from ``researchkit.stats``: cluster bootstrap CIs with queries as
clusters (bootstrap_ci), paired permutation tests at the query level
(paired_permutation_test), Benjamini-Hochberg within each table (bh_fdr), TOST for
equivalence claims (tost_paired), and Krippendorff's alpha across judges. Sign-flip tests
over at most ``exact_max_queries`` queries enumerate every sign pattern (exact_sign_flip).

The confirmatory RQ1 analysis of the 2026-10-16 plan amendment is ``rq1_did``: the label
shift under a variety rewrite minus the shift under its matched standard-English control,
with ``rq1_did_bounds`` (missing-label bounds) and ``rq1_null`` (null-perturbation noise floor).
"""

from collections import defaultdict

import numpy as np
import pandas as pd
from researchkit import stats
from scipy import stats as st

from . import ppi
from .data import build_pool
from .metrics import (agreement, decision_agreement, label_shift, paired_difference, pairwise_decisions,
                      per_query_ndcg, rank_correlation)

NAN = float("nan")


def _bh(pvalues, q: float) -> np.ndarray:
    """BH-adjusted p-values, leaving NaN (untestable) entries out of the family."""
    p = np.asarray(pvalues, dtype=float)
    out = np.full(len(p), NAN)
    ok = np.isfinite(p)
    if ok.any():
        out[ok] = stats.bh_fdr(p[ok], q=q)[1]
    return out


def _by_query(qids, values) -> "tuple[list, np.ndarray]":
    """Per-query means of item-level values (queries in sorted order)."""
    groups = defaultdict(list)
    for q, v in zip(qids, values):
        groups[q].append(float(v))
    keys = sorted(groups)
    return keys, np.array([np.mean(groups[k]) for k in keys])


def _perm(a, b, ev) -> float:
    return stats.paired_permutation_test(a, b, n_perm=ev["n_perm"], seed=ev["seed"]) if len(a) >= 2 else NAN


# ---------------------------------------------------------------- RQ1: need and passage fixed

def rq1_tables(labels: dict, pairs: list, views, ev: dict) -> "tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]":
    """(agreement, shift, judge_agreement) over the judged pairs of the need-fixed experiment.

    agreement: each judge x view against NIST labels, on every pair whose view was kept.
    shift: each judge x non-SAE view against the same judge's SAE labels, on pairs whose
      query the view actually rewrote; mean shift with a cluster-bootstrap CI, a
      query-level permutation test of the shift and of accuracy, TOST equivalence of the
      per-query mean labels within +-``equivalence_margin``, and BH across the table.
    judge_agreement: Krippendorff's alpha (nominal) across the individual judges per view.
    """
    t, margin = ev["rel_threshold"], ev["equivalence_margin"]
    agree, shift, inter = [], [], []
    for judge, lab in labels.items():
        for view in views.names:
            items = [(q, d, g, lab.get((q, d, view))) for q, d, g in pairs if views.get(q, view) is not None]
            if not items:
                continue
            ok = [it for it in items if it[3] is not None]
            agree.append({"judge": judge, "view": view, "kind": views.kind[view], "pairs": len(items),
                          "unparsed": len(items) - len(ok),
                          **agreement([it[3] for it in ok], [it[2] for it in ok], t)})
            if view == "sae":
                continue
            trip = [(q, lab[(q, d, view)], lab[(q, d, "sae")], g) for q, d, g in pairs
                    if (q, view) in views.changed and lab.get((q, d, view)) is not None
                    and lab.get((q, d, "sae")) is not None]
            row = {"judge": judge, "view": view, "kind": views.kind[view], "queries": len({x[0] for x in trip})}
            if not trip:
                shift.append({**row, **label_shift([], [], t)})
                continue
            qs = [x[0] for x in trip]
            v, s, g = (np.array([x[i] for x in trip], dtype=float) for i in (1, 2, 3))
            if len(set(qs)) >= 2:
                _, lo, hi = stats.bootstrap_ci(v - s, n_boot=ev["n_boot"], alpha=ev["alpha"], seed=ev["seed"],
                                               clusters=qs)
            else:
                lo = hi = NAN
            uq, mv = _by_query(qs, v)
            _, ms = _by_query(qs, s)
            _, acc_v = _by_query(qs, v == g)
            _, acc_s = _by_query(qs, s == g)
            a_v, a_s = agreement(v, g, t), agreement(s, g, t)
            shift.append({**row, **label_shift(v, s, t), "ci_lo": lo, "ci_hi": hi,
                          "p_shift": _perm(mv, ms, ev),
                          "p_equivalent": stats.tost_paired(mv, ms, -margin, margin) if len(uq) >= 3 else NAN,
                          "accuracy_variant": a_v["accuracy"], "accuracy_sae": a_s["accuracy"],
                          "p_accuracy": _perm(acc_v, acc_s, ev),
                          "kappa_variant": a_v["kappa"], "kappa_sae": a_s["kappa"],
                          "fnr_variant": a_v["fnr"], "fnr_sae": a_s["fnr"]})
    individual = [j for j in labels if not j.startswith("ensemble")]
    if len(individual) >= 2:
        for view in views.names:
            keys = [(q, d, view) for q, d, _ in pairs if views.get(q, view) is not None]
            ratings = [[labels[j].get(k) for j in individual] for k in keys]
            if ratings:
                inter.append({"view": view, "kind": views.kind[view], "judges": len(individual), "items": len(ratings),
                              "krippendorff_alpha_nominal": stats.krippendorff_alpha_nominal(ratings)})
    shift_df = pd.DataFrame(shift)
    if len(shift_df) and "p_shift" in shift_df:
        # BH within the original table (varieties + ablations); control views form their own
        # family, so adding them leaves the variety and ablation rows' adjusted p unchanged.
        shift_df["p_shift_bh"] = shift_df["p_accuracy_bh"] = NAN
        for _, idx in shift_df.groupby(shift_df["kind"] == "control").groups.items():
            shift_df.loc[idx, "p_shift_bh"] = _bh(shift_df.loc[idx, "p_shift"], ev["fdr_q"])
            shift_df.loc[idx, "p_accuracy_bh"] = _bh(shift_df.loc[idx, "p_accuracy"], ev["fdr_q"])
    return pd.DataFrame(agree), shift_df, pd.DataFrame(inter)


# ---------------------------------------------------------------- RQ1: shift beyond plain rewording

CONFIRMATORY_VARIETIES = ("aave", "indian", "singapore", "nigerian", "appalachian")
IMPUTATIONS = ("drop", "original", "zero", "three")
_FILL = {"zero": 0, "three": 3}


def exact_sign_flip(d) -> float:
    """Exact two-sided sign-flip p-value for mean(d) == 0: the share of all 2^n sign patterns
    whose |mean| is at least the observed |mean| (the observed pattern included)."""
    d = np.asarray(d, dtype=float)
    n = len(d)
    if n == 0:
        return NAN
    if n > 24:
        raise ValueError(f"exact sign-flip enumeration is for at most 24 values, got {n}")
    observed, bits, hits = abs(d.mean()) - 1e-12, np.arange(n), 0
    for start in range(0, 1 << n, 1 << 16):
        codes = np.arange(start, min(start + (1 << 16), 1 << n))[:, None]
        hits += int(np.sum(np.abs((1.0 - 2.0 * ((codes >> bits) & 1)) @ d) / n >= observed))
    return hits / float(1 << n)


def _sign_flip(a, b, ev) -> "tuple[float, str]":
    """Two-sided query-level sign-flip test of mean(a - b) == 0: exact enumeration for at most
    ``exact_max_queries`` queries (default 20), else ``n_perm`` random flips."""
    if len(a) < 2:
        return NAN, ""
    if len(a) <= int(ev.get("exact_max_queries", 20)):
        return exact_sign_flip(np.asarray(a, dtype=float) - np.asarray(b, dtype=float)), "exact"
    return _perm(a, b, ev), "monte_carlo"


def _did_queries(views, variety: str, control: str, human: "dict | None") -> "tuple[set, int]":
    """Queries whose variety rewrite and control both changed the query (and were kept), minus
    those the author did not label same need for both (when ``human`` is given)."""
    both = {q for q, v in views.changed if v == variety and (q, control) in views.changed}
    if human is None:
        return both, 0
    kept = {q for q in both if human.get((q, variety)) is True and human.get((q, control)) is True}
    return kept, len(both) - len(kept)


def _did_items(lab: dict, pairs: list, queries: set, variety: str, control: str, imputation: str = "drop"):
    """(qids, delta_variety, delta_control, labels imputed, items lacking a label) for one judge.
    ``imputation`` handles a missing (unparsed) label: drop the item, or set the label to the
    item's original-query label ('original'; items without one stay dropped), to 0 or to 3."""
    qs, dv, dc, imputed, missing = [], [], [], 0, 0
    for q, d, _ in pairs:
        if q not in queries:
            continue
        s, v, c = (lab.get((q, d, x)) for x in ("sae", variety, control))
        gaps = (s is None) + (v is None) + (c is None)
        missing += gaps > 0
        if gaps and imputation != "drop":
            fill = s if imputation == "original" else _FILL[imputation]
            if fill is not None:
                s, v, c = (fill if x is None else x for x in (s, v, c))
                imputed += gaps
        if None in (s, v, c):
            continue
        qs.append(q)
        dv.append(v - s)
        dc.append(c - s)
    return qs, np.array(dv, dtype=float), np.array(dc, dtype=float), imputed, missing


def _family(judge: str, variety: str, confirmatory_judges, confirmatory_varieties) -> str:
    if variety not in confirmatory_varieties:
        return "descriptive"
    if confirmatory_judges is not None and judge not in confirmatory_judges:
        return "sensitivity"
    return "confirmatory"


def _did_cells(labels: dict, views):
    for judge, lab in labels.items():
        for variety in views.varieties()[1:]:
            control = f"ctrl:{variety}"
            if control in views.kind:
                yield judge, lab, variety, control


def rq1_did(labels: dict, pairs: list, views, ev: dict, human: "dict | None" = None,
            confirmatory_judges=None, confirmatory_varieties=CONFIRMATORY_VARIETIES) -> pd.DataFrame:
    """The confirmatory RQ1 contrast (analysis plan amendment 1, section 2). Per judge J and
    variety v:

        DiD = mean over items of [delta_v(q, d) - delta_ctrl(v)(q, d)]

    where delta is the label under the rewrite minus the label under the original query, same
    judge and passage, and ``ctrl:<v>`` is the matched standard-English control. Items are the
    RQ1 pairs of the queries that the variety rewrite and the control both changed (and that
    a meaning filter kept, if one applies). When ``human`` ({(qid, view): same need?}) is
    given, both must be labelled same need. An item needs all three labels.

    Columns: queries, items, did with a 95% query-cluster bootstrap CI (n_boot), p from a
    two-sided query-level sign-flip test (n_perm flips; exact for <= exact_max_queries
    queries), p_bh (Benjamini-Hochberg across the 'confirmatory' family:
    ``confirmatory_varieties`` x ``confirmatory_judges``), p_tost with the 90% t-interval
    (TOST against +-equivalence_margin on per-query means), and the realized minimum
    detectable effect mde = (z_{1-alpha/2} + z_{mde_power}) * SE, about 2.8 * SE, with SE the
    SD of the per-query means over sqrt(queries). ``equivalent`` needs TOST p < alpha and
    mde <= margin. Rows outside the family are 'descriptive' (a variety outside
    ``confirmatory_varieties``, e.g. Chicano English) or 'sensitivity' (a judge outside
    ``confirmatory_judges``, e.g. the four-judge median); neither enters BH.
    """
    margin, alpha = ev["equivalence_margin"], ev["alpha"]
    z = st.norm.ppf(1 - alpha / 2) + st.norm.ppf(float(ev.get("mde_power", 0.8)))
    rows = []
    for judge, lab, variety, control in _did_cells(labels, views):
        queries, dropped = _did_queries(views, variety, control, human)
        qs, dv, dc, _, missing = _did_items(lab, pairs, queries, variety, control)
        row = {"judge": judge, "variety": variety, "control": control,
               "family": _family(judge, variety, confirmatory_judges, confirmatory_varieties),
               "queries": len(set(qs)), "items": len(qs), "did": NAN, "ci_lo": NAN, "ci_hi": NAN, "p": NAN,
               "p_method": "", "p_bh": NAN, "p_tost": NAN, "ci90_lo": NAN, "ci90_hi": NAN, "mde": NAN,
               "equivalence_claimable": False, "equivalent": False, "did_query_mean": NAN, "se": NAN,
               "delta_variety": NAN, "delta_control": NAN, "queries_eligible": len(queries) + dropped,
               "queries_excluded_human": dropped, "items_missing_label": missing}
        if qs:
            did = dv - dc
            row.update(did=float(did.mean()), delta_variety=float(dv.mean()), delta_control=float(dc.mean()))
            uq, mv = _by_query(qs, dv)
            _, mc = _by_query(qs, dc)
            dq = mv - mc
            row["did_query_mean"] = float(dq.mean())
            if len(uq) >= 2:
                _, row["ci_lo"], row["ci_hi"] = stats.bootstrap_ci(did, n_boot=ev["n_boot"], alpha=alpha,
                                                                   seed=ev["seed"], clusters=qs)
                row["p"], row["p_method"] = _sign_flip(mv, mc, ev)
                se = float(dq.std(ddof=1) / np.sqrt(len(dq)))
                half = float(st.t.ppf(1 - alpha, len(dq) - 1)) * se
                row.update(se=se, mde=float(z * se), ci90_lo=float(dq.mean() - half), ci90_hi=float(dq.mean() + half),
                           equivalence_claimable=bool(z * se <= margin))
            if len(uq) >= 3:
                row["p_tost"] = stats.tost_paired(mv, mc, -margin, margin)
                row["equivalent"] = bool(row["p_tost"] < alpha and row["equivalence_claimable"])
        rows.append(row)
    df = pd.DataFrame(rows)
    if len(df):
        fam = df["family"] == "confirmatory"
        df.loc[fam, "p_bh"] = _bh(df.loc[fam, "p"], ev["fdr_q"])
    return df


def rq1_did_bounds(labels: dict, pairs: list, views, ev: dict, human: "dict | None" = None,
                   confirmatory_judges=None, confirmatory_varieties=CONFIRMATORY_VARIETIES) -> pd.DataFrame:
    """The DiD of ``rq1_did`` when a missing (still unparsed after the retry) label is dropped,
    or set to the item's original-query label, to 0, or to 3 (amendment 1, section 3), with
    the bootstrap CI and the sign-flip p of each."""
    rows = []
    for judge, lab, variety, control in _did_cells(labels, views):
        queries, _ = _did_queries(views, variety, control, human)
        for imputation in IMPUTATIONS:
            qs, dv, dc, imputed, _ = _did_items(lab, pairs, queries, variety, control, imputation)
            row = {"judge": judge, "variety": variety, "family": _family(judge, variety, confirmatory_judges,
                                                                         confirmatory_varieties),
                   "imputation": imputation, "queries": len(set(qs)), "items": len(qs), "labels_imputed": imputed,
                   "did": float((dv - dc).mean()) if qs else NAN, "ci_lo": NAN, "ci_hi": NAN, "p": NAN}
            if len(set(qs)) >= 2:
                _, row["ci_lo"], row["ci_hi"] = stats.bootstrap_ci(dv - dc, n_boot=ev["n_boot"], alpha=ev["alpha"],
                                                                   seed=ev["seed"], clusters=qs)
                _, mv = _by_query(qs, dv)
                _, mc = _by_query(qs, dc)
                row["p"] = _sign_flip(mv, mc, ev)[0]
            rows.append(row)
    return pd.DataFrame(rows)


def rq1_null(labels: dict, pairs: list, views, ev: dict, view: str = "null") -> pd.DataFrame:
    """Noise floor (amendment A1): per judge, how the null perturbation ("what is" -> "what's",
    else a toggled trailing "?") moves the labels on the RQ1 pairs. mean_delta = mean of
    label(null) - label(original) with a 95% query-cluster bootstrap CI and a query-level
    sign-flip p; churn = share of items whose label changed, with its 95% CI."""
    rows = []
    for judge, lab in labels.items():
        trip = [(q, lab.get((q, d, view)), lab.get((q, d, "sae"))) for q, d, _ in pairs if (q, view) in views.changed]
        ok = [t for t in trip if t[1] is not None and t[2] is not None]
        row = {"judge": judge, "view": view, "queries": len({t[0] for t in ok}), "items": len(ok),
               "items_missing_label": len(trip) - len(ok), "mean_delta": NAN, "ci_lo": NAN, "ci_hi": NAN, "p": NAN,
               "p_method": "", "churn": NAN, "churn_ci_lo": NAN, "churn_ci_hi": NAN, "frac_up": NAN, "frac_down": NAN}
        if ok:
            qs = [t[0] for t in ok]
            delta = np.array([t[1] - t[2] for t in ok], dtype=float)
            row.update(mean_delta=float(delta.mean()), churn=float(np.mean(delta != 0)),
                       frac_up=float(np.mean(delta > 0)), frac_down=float(np.mean(delta < 0)))
            if len(set(qs)) >= 2:
                kw = {"n_boot": ev["n_boot"], "alpha": ev["alpha"], "seed": ev["seed"], "clusters": qs}
                _, row["ci_lo"], row["ci_hi"] = stats.bootstrap_ci(delta, **kw)
                _, row["churn_ci_lo"], row["churn_ci_hi"] = stats.bootstrap_ci((delta != 0).astype(float), **kw)
                _, mn = _by_query(qs, [t[1] for t in ok])
                _, ms = _by_query(qs, [t[2] for t in ok])
                row["p"], row["p_method"] = _sign_flip(mn, ms, ev)
        rows.append(row)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- RQ2: system rankings on SAE runs

def _resample_means(scores: np.ndarray, idx: np.ndarray, chunk: int = 1000) -> np.ndarray:
    """Column means of ``scores`` (queries x systems) on each query resample (each row of ``idx``)."""
    parts = [scores[idx[i:i + chunk]].mean(axis=1) for i in range(0, len(idx), chunk)]
    return np.concatenate(parts) if parts else np.empty((0, scores.shape[1]))


def ordering_bootstrap(ref: np.ndarray, est: np.ndarray, idx: np.ndarray) -> "tuple[np.ndarray, np.ndarray]":
    """Kendall's tau (tau-b) and tau_AP of the system ordering by mean ``est`` score against the
    ordering by mean ``ref`` score, on every query resample: what ``metrics.rank_correlation``
    gives for the resampled means (tau NaN when a scoring is constant). ``ref`` and ``est`` are
    queries x systems per-query scores with the systems in name order, so ties go to the name
    as in ``metrics.ranking_of``; each row of ``idx`` holds the query rows of one resample."""
    r, e = _resample_means(ref, idx), _resample_means(est, idx)
    n = r.shape[1]
    i, j = np.triu_indices(n, 1)
    sx, sy = np.sign(r[:, i] - r[:, j]), np.sign(e[:, i] - e[:, j])
    den = np.sqrt((len(i) - (sx == 0).sum(axis=1)) * (len(i) - (sy == 0).sum(axis=1)))
    with np.errstate(invalid="ignore", divide="ignore"):
        tau = np.where(den > 0, (sx * sy).sum(axis=1) / den, NAN)
    rank_ref = np.argsort(np.argsort(-r, axis=1, kind="stable"), axis=1)       # each system's place under ref
    placed = np.take_along_axis(rank_ref, np.argsort(-e, axis=1, kind="stable"), axis=1)  # ... in est order
    above = (placed[:, :, None] < placed[:, None, :]) & np.triu(np.ones((n, n), dtype=bool), 1)
    tau_ap = 2.0 * (above.sum(axis=1)[:, 1:] / np.arange(1, n)).sum(axis=1) / (n - 1) - 1.0
    return tau, tau_ap


def _ordering_cis(ref: np.ndarray, est: np.ndarray, idx: np.ndarray, alpha: float) -> dict:
    """{"tau": (lo, hi), "tau_ap": (lo, hi)}: percentile bootstrap CIs (level 1 - alpha) over the
    query resamples ``idx``, leaving out resamples where the measure is undefined."""
    out = {}
    for name, boots in zip(("tau", "tau_ap"), ordering_bootstrap(ref, est, idx)):
        boots = boots[np.isfinite(boots)]
        lo, hi = np.quantile(boots, [alpha / 2, 1 - alpha / 2]) if len(boots) else (NAN, NAN)
        out[name] = (float(lo), float(hi))
    return out


def _discordant(ref: dict, est: dict) -> int:
    """System pairs that the two scorings order in opposite directions (a pair tied under either
    scoring is not discordant)."""
    systems = sorted(ref)
    return sum((ref[a] - ref[b]) * (est[a] - est[b]) < 0 for i, a in enumerate(systems) for b in systems[i + 1:])


def _ordering_columns(name: str, ref_pq: dict, ref_mean: dict, est: np.ndarray, est_mean: dict, idx: np.ndarray,
                      alpha: float) -> dict:
    """tau_vs_<name>_ci_lo/_ci_hi, tau_ap_vs_<name>_ci_lo/_ci_hi and discordant_vs_<name> of the
    ordering ``est`` (queries x systems, name order) against the reference ``ref_pq``."""
    ci = _ordering_cis(np.column_stack([ref_pq[s] for s in sorted(ref_pq)]), est, idx, alpha)
    return {f"tau_vs_{name}_ci_lo": ci["tau"][0], f"tau_vs_{name}_ci_hi": ci["tau"][1],
            f"tau_ap_vs_{name}_ci_lo": ci["tau_ap"][0], f"tau_ap_vs_{name}_ci_hi": ci["tau_ap"][1],
            f"discordant_vs_{name}": _discordant(ref_mean, est_mean)}


def rq2_rankings(labels: dict, qrels: dict, sae_runs: dict, pool: dict, views, ev: dict, extra_views=()):
    """Evaluate the ~20 SAE-query runs with each judge's labels on the depth-k pool, judged
    under each variety view (need and documents fixed; only the query text the judge reads
    changes). Returns (systems, correlations, significance, unjudged, per_query) where
    per_query[(judge, view, system)] = (NIST per-query nDCG, judge per-query nDCG).

    correlations: per judge and view, Kendall's tau (tau-b) and tau_AP of the judge's system
    ordering (mean nDCG@k under its labels for the view) against the NIST ordering and against
    the judge's own ordering under the original queries (*_vs_judge_sae). The NIST ordering of
    amendment 1 (section 2) is on condensed lists (*_vs_nist_condensed): unjudged passages are
    removed before scoring, with the NIST ideal DCG, as rq2_gaps' nist/qrels_condensed
    condition. *_vs_nist (unjudged passages count as non-relevant) is the sensitivity analysis.
    Each measure has a 95% query-bootstrap percentile CI (*_ci_lo, *_ci_hi: n_boot resamples
    of the queries, the same resamples for every measure of a row), and discordant_vs_* counts
    the system pairs that the two orderings put in opposite order. systems has ndcg_nist and
    ndcg_nist_condensed; significance compares the judge's pairwise decisions with those under
    NIST labels (agreement, missed, ...), under NIST condensed lists (*_vs_nist_condensed) and
    under its own original-query labels (agreement_vs_judge_sae).

    ``extra_views`` adds rows for views that are not varieties, judged on the same pool: the
    null perturbation (``pool.null_view``), whose tau_vs_judge_sae / tau_ap_vs_judge_sae (the
    judge's null-query ordering against its own original-query ordering, with their CIs and
    discordant_vs_judge_sae) and agreement_vs_judge_sae are the RQ2 noise floor (amendment 1,
    section 2). Those rows stay out of per_query (so RQ3 is unchanged), and their
    unjudged-document tests form their own BH family (so the variety rows keep their adjusted p)."""
    k, t = ev["k"], ev["rel_threshold"]
    systems = sorted(sae_runs)
    sys_rows, corr_rows, sig_rows, unj_rows, per_query = [], [], [], [], {}
    gold_decisions, condensed_decisions, sae_decisions = {}, {}, {}
    extra = [v for v in extra_views if v not in views.varieties()]
    for judge, lab in labels.items():
        for view in views.varieties() + extra:
            qids = [q for q in sorted(pool) if views.get(q, view) is not None]
            if len(qids) < 2 or len(systems) < 2:
                continue

            def labels_for(v):
                return {q: {d: lab[(q, d, v)] for d in pool[q] if lab.get((q, d, v)) is not None} for q in qids}

            gold_pq = {s: per_query_ndcg(sae_runs[s], qrels, qids, k) for s in systems}
            # condensed lists with the NIST ideal DCG: the call of rq2_gaps' nist/qrels_condensed condition
            condensed_pq = {s: per_query_ndcg(sae_runs[s], qrels, qids, k, True, ideal=qrels) for s in systems}
            judge_pq = {s: per_query_ndcg(sae_runs[s], labels_for(view), qids, k) for s in systems}
            judge_sae_pq = {s: per_query_ndcg(sae_runs[s], labels_for("sae"), qids, k) for s in systems}
            gold_mean = {s: float(gold_pq[s].mean()) for s in systems}
            condensed_mean = {s: float(condensed_pq[s].mean()) for s in systems}
            judge_mean = {s: float(judge_pq[s].mean()) for s in systems}
            sae_mean = {s: float(judge_sae_pq[s].mean()) for s in systems}
            for s in systems:
                sys_rows.append({"judge": judge, "view": view, "system": s, "queries": len(qids),
                                 "ndcg_nist": gold_mean[s], "ndcg_judge": judge_mean[s], "ndcg_judge_sae": sae_mean[s],
                                 "ndcg_nist_condensed": condensed_mean[s]})
                if view not in extra:
                    per_query[(judge, view, s)] = (gold_pq[s], judge_pq[s])
            c_gold, c_sae = rank_correlation(gold_mean, judge_mean), rank_correlation(sae_mean, judge_mean)
            c_condensed = rank_correlation(condensed_mean, judge_mean)
            row = {"judge": judge, "view": view, "queries": len(qids), "systems": len(systems),
                   "tau_vs_nist": c_gold["kendall_tau"], "tau_ap_vs_nist": c_gold["tau_ap"],
                   "tau_ap_sym_vs_nist": c_gold["tau_ap_symmetric"],
                   "tau_vs_judge_sae": c_sae["kendall_tau"], "tau_ap_vs_judge_sae": c_sae["tau_ap"]}
            idx = np.random.default_rng(ev["seed"]).integers(0, len(qids), size=(int(ev["n_boot"]), len(qids)))
            est = np.column_stack([judge_pq[s] for s in systems])
            row.update(_ordering_columns("nist", gold_pq, gold_mean, est, judge_mean, idx, ev["alpha"]))
            row.update(_ordering_columns("judge_sae", judge_sae_pq, sae_mean, est, judge_mean, idx, ev["alpha"]))
            row.update({"tau_vs_nist_condensed": c_condensed["kendall_tau"],
                        "tau_ap_vs_nist_condensed": c_condensed["tau_ap"],
                        "tau_ap_sym_vs_nist_condensed": c_condensed["tau_ap_symmetric"]})
            row.update(_ordering_columns("nist_condensed", condensed_pq, condensed_mean, est, judge_mean, idx,
                                         ev["alpha"]))
            corr_rows.append(row)
            key = tuple(qids)
            if key not in gold_decisions:
                gold_decisions[key] = pairwise_decisions(gold_pq, ev["n_perm"], ev["fdr_q"], ev["seed"])
            if key not in condensed_decisions:
                condensed_decisions[key] = pairwise_decisions(condensed_pq, ev["n_perm"], ev["fdr_q"], ev["seed"])
            if (judge, key) not in sae_decisions:
                sae_decisions[(judge, key)] = pairwise_decisions(judge_sae_pq, ev["n_perm"], ev["fdr_q"], ev["seed"])
            dec = pairwise_decisions(judge_pq, ev["n_perm"], ev["fdr_q"], ev["seed"])
            vs_condensed = decision_agreement(condensed_decisions[key], dec)
            sig_rows.append({"judge": judge, "view": view, "queries": len(qids),
                             **decision_agreement(gold_decisions[key], dec),
                             "agreement_vs_judge_sae": decision_agreement(sae_decisions[(judge, key)], dec)["agreement"],
                             "agreement_vs_nist_condensed": vs_condensed["agreement"],
                             "significant_nist_condensed": vs_condensed["significant_reference"],
                             "missed_vs_nist_condensed": vs_condensed["missed"],
                             "spurious_vs_nist_condensed": vs_condensed["spurious"],
                             "reversed_vs_nist_condensed": vs_condensed["reversed"]})
            if view == "sae":
                continue
            un = [(q, lab.get((q, d, view)), lab.get((q, d, "sae"))) for q in qids for d in pool[q]
                  if d not in qrels.get(q, {})]
            un = [(q, a, b) for q, a, b in un if a is not None and b is not None]
            if un:
                qs = [u[0] for u in un]
                a, b = np.array([u[1] for u in un], dtype=float), np.array([u[2] for u in un], dtype=float)
                _, ra = _by_query(qs, a >= t)
                _, rb = _by_query(qs, b >= t)
                unj_rows.append({"judge": judge, "view": view, "unjudged_docs": len(un), "queries": len(set(qs)),
                                 "relevant_rate_view": float(np.mean(a >= t)), "relevant_rate_sae": float(np.mean(b >= t)),
                                 "mean_shift": float(np.mean(a - b)), "p": _perm(ra, rb, ev)})
    unj = pd.DataFrame(unj_rows)
    if len(unj) and extra and unj["view"].isin(extra).any():
        unj["p_bh"] = NAN
        for mask in (~unj["view"].isin(extra), unj["view"].isin(extra)):
            unj.loc[mask, "p_bh"] = _bh(unj.loc[mask, "p"], ev["fdr_q"])
    elif len(unj):
        unj["p_bh"] = _bh(unj["p"], ev["fdr_q"])
    return pd.DataFrame(sys_rows), pd.DataFrame(corr_rows), pd.DataFrame(sig_rows), unj, per_query


# ---------------------------------------------------------------- RQ2: measured dialect gaps

GAP_CONDITIONS = ("judge_naive", "judge_sae_need", "hybrid_naive", "hybrid_sae_need")


def rq2_gaps(labels: dict, qrels: dict, runs: dict, views, ev: dict):
    """Dialect gap = mean over queries of nDCG@k(SAE-query run) - nDCG@k(variant-query run),
    per system and variety, under each label condition:

      nist/qrels             NIST labels, unjudged = 0 (labels held fixed, the usual audit)
      nist/qrels_condensed   NIST labels on condensed lists (unjudged removed)
      <judge>/judge_naive    the judge labels each run's passages reading that run's query
      <judge>/judge_sae_need the judge always reads the SAE need (fix 1)
      <judge>/hybrid_*       NIST labels where they exist, the judge's labels for the rest

    All conditions share the NIST ideal DCG as normalizer, so differences between
    conditions come from labels only. Returns (gaps, per_query) with
    per_query[(view, system, judge, condition)] = per-query gap array (for PPI).
    """
    k = ev["k"]
    sae_runs = runs.get("sae") or {}
    rows, per_query = [], {}
    for view in views.varieties()[1:]:
        v_runs = runs.get(view) or {}
        systems = sorted(set(sae_runs) & set(v_runs))
        if not systems:
            continue
        qids = [q for q in sorted(qrels) if views.get(q, view) is not None and views.get(q, "sae") is not None
                and all(q in sae_runs[s] and q in v_runs[s] for s in systems)]
        if len(qids) < 2:
            continue
        pool_sae, pool_v = build_pool(sae_runs, k, set(qids)), build_pool(v_runs, k, set(qids))
        conditions = {("nist", "qrels"): (qrels, qrels, False), ("nist", "qrels_condensed"): (qrels, qrels, True)}
        for judge, lab in labels.items():
            def judged(pool, v):
                return {q: {d: lab[(q, d, v)] for d in pool.get(q, []) if lab.get((q, d, v)) is not None} for q in qids}

            def hybrid(extra):
                return {q: {**{d: g for d, g in extra[q].items() if d not in qrels.get(q, {})}, **qrels.get(q, {})}
                        for q in qids}

            ls, lv, ln = judged(pool_sae, "sae"), judged(pool_v, view), judged(pool_v, "sae")
            conditions[(judge, "judge_naive")] = (ls, lv, False)
            conditions[(judge, "judge_sae_need")] = (ls, ln, False)
            conditions[(judge, "hybrid_naive")] = (hybrid(ls), hybrid(lv), False)
            conditions[(judge, "hybrid_sae_need")] = (hybrid(ls), hybrid(ln), False)
        for (judge, cond), (ls, lv, condensed) in conditions.items():
            for s in systems:
                a = per_query_ndcg(sae_runs[s], ls, qids, k, condensed, ideal=qrels)
                b = per_query_ndcg(v_runs[s], lv, qids, k, condensed, ideal=qrels)
                r = paired_difference(a, b, ev["n_boot"], ev["n_perm"], ev["alpha"], ev["seed"])
                rows.append({"view": view, "system": s, "judge": judge, "condition": cond, "queries": len(qids),
                             "ndcg_sae": float(a.mean()), "ndcg_variant": float(b.mean()), "gap": r["mean"],
                             "ci_lo": r["ci_lo"], "ci_hi": r["ci_hi"], "p": r["p"]})
                per_query[(view, s, judge, cond)] = a - b
    df = pd.DataFrame(rows)
    if len(df):
        df["p_bh"] = np.nan
        for _, idx in df.groupby(["judge", "condition"]).groups.items():
            df.loc[idx, "p_bh"] = _bh(df.loc[idx, "p"], ev["fdr_q"])
    return df, per_query


def gap_inflation(gaps: pd.DataFrame) -> pd.DataFrame:
    """One row per (judge, view, system) with every condition's gap side by side, the NIST
    reference gaps, and inflation = naive - SAE-need gap (the judge's own contribution)."""
    if gaps.empty:
        return pd.DataFrame()
    nist = gaps[gaps.judge == "nist"].pivot_table(index=["view", "system"], columns="condition", values="gap")
    nist.columns = [f"nist_{c}" for c in nist.columns]
    out = []
    for judge, g in gaps[gaps.judge != "nist"].groupby("judge"):
        w = g.pivot_table(index=["view", "system"], columns="condition", values="gap").join(nist, how="left")
        w["inflation_judge"] = w["judge_naive"] - w["judge_sae_need"]
        w["inflation_hybrid"] = w["hybrid_naive"] - w["hybrid_sae_need"]
        w.insert(0, "judge", judge)
        out.append(w.reset_index())
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


# ---------------------------------------------------------------- RQ3: prediction-powered inference

def rq3_ppi(ranking_pq: dict, gap_pq: dict, ev: dict, cfg: dict) -> pd.DataFrame:
    """Coverage study of PPI / PPI++ against the LLM-only and human-only estimates.

    target=system_mean: estimate each SAE run's mean NIST nDCG@k from judge labels (under
      a view) plus ``n_labeled`` queries with NIST labels.
    target=gap: estimate each system's dialect gap on NIST condensed lists from the gap
      measured under a judge condition plus ``n_labeled`` NIST-labeled queries.
    Metrics are averaged over systems: bias, |bias|, RMSE, CI coverage (nominal 1 - alpha),
    and CI width.
    """
    sizes, repeats = cfg.get("labeled_queries", [5, 10, 20]), int(cfg.get("repeats", 500))
    alpha = float(cfg.get("alpha", ev["alpha"]))
    groups = defaultdict(list)
    for (judge, view, _system), (y, f) in sorted(ranking_pq.items()):
        groups[("system_mean", judge, view, "-")].append((y, f))
    for (view, system, judge, cond), f in sorted(gap_pq.items()):
        y = gap_pq.get((view, system, "nist", "qrels_condensed"))
        if judge != "nist" and y is not None:
            groups[("gap", judge, view, cond)].append((y, f))
    rows = []
    for (target, judge, view, cond), units in groups.items():
        for n in sizes:
            if not 2 <= n <= len(units[0][0]) - 2:
                continue
            results = [ppi.coverage_study(y, f, n, repeats, alpha, seed=ev["seed"] + i) for i, (y, f) in enumerate(units)]
            for m in ppi.METHODS:
                rs = [r[m] for r in results]
                rows.append({"target": target, "judge": judge, "view": view, "condition": cond, "n_labeled": n,
                             "method": m, "units": len(rs), "nominal": 1 - alpha,
                             "mean_bias": float(np.mean([r["bias"] for r in rs])),
                             "mean_abs_bias": float(np.mean([r["abs_bias"] for r in rs])),
                             "rmse": float(np.sqrt(np.mean([r["rmse"] ** 2 for r in rs]))),
                             "coverage": float(np.mean([r["coverage"] for r in rs])),
                             "width": float(np.mean([r["width"] for r in rs]))})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- nugget judges

def nugget_tables(scores: pd.DataFrame, ev: dict) -> "tuple[pd.DataFrame, pd.DataFrame]":
    """(shift, gaps) from per-answer nugget scores.

    shift: answers generated from the SAE query (fixed), assigned with each variety's
      query vs the SAE query; paired over topics.
    gaps: SAE-query answer judged with the SAE query vs the variant-query answer judged
      with the variant query (naive) or with the SAE query (SAE need).
    """
    shift, gaps = [], []
    if scores.empty:
        return pd.DataFrame(), pd.DataFrame()
    s = scores.dropna(subset=["vital_strict", "all"])
    base = s[(s.answer_view == "sae") & (s.judge_view == "sae")].set_index(["judge", "pipeline", "tid"])
    for (judge, pipe, jv), g in s[(s.answer_view == "sae") & (s.judge_view != "sae")].groupby(["judge", "pipeline", "judge_view"]):
        g = g.set_index(["judge", "pipeline", "tid"]).join(base[["vital_strict", "all"]], rsuffix="_sae", how="inner")
        for metric in ("vital_strict", "all"):
            r = paired_difference(g[metric], g[f"{metric}_sae"], ev["n_boot"], ev["n_perm"], ev["alpha"], ev["seed"])
            shift.append({"judge": judge, "pipeline": pipe, "view": jv, "metric": metric, "topics": r["n"],
                          "mean_shift": r["mean"], "ci_lo": r["ci_lo"], "ci_hi": r["ci_hi"], "p": r["p"]})
    for (judge, pipe, av), g in s[s.answer_view != "sae"].groupby(["judge", "pipeline", "answer_view"]):
        naive = g[g.judge_view == av].set_index(["judge", "pipeline", "tid"])
        need = g[g.judge_view == "sae"].set_index(["judge", "pipeline", "tid"])
        for cond, var in (("naive", naive), ("sae_need", need)):
            j = base[["vital_strict", "all"]].join(var[["vital_strict", "all"]], rsuffix="_variant", how="inner")
            for metric in ("vital_strict", "all"):
                r = paired_difference(j[metric], j[f"{metric}_variant"], ev["n_boot"], ev["n_perm"], ev["alpha"], ev["seed"])
                gaps.append({"judge": judge, "pipeline": pipe, "view": av, "condition": cond, "metric": metric,
                             "topics": r["n"], "gap": r["mean"], "ci_lo": r["ci_lo"], "ci_hi": r["ci_hi"], "p": r["p"]})
    shift_df, gaps_df = pd.DataFrame(shift), pd.DataFrame(gaps)
    for df in (shift_df, gaps_df):
        if len(df):
            df["p_bh"] = _bh(df["p"], ev["fdr_q"])
    return shift_df, gaps_df
