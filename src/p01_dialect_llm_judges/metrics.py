"""Evaluation measures.

* agreement of judge labels with NIST qrels (Cohen's kappa, binary kappa, quadratic-
  weighted kappa, false-negative / false-positive rates) and label shift between views
* nDCG@k from per-query label dicts, with condensed lists for incomplete judgments
* agreement between system orderings: Kendall's tau and the AP rank correlation tau_AP
* agreement of pairwise significance decisions, and paired per-query differences

Statistics come from ``researchkit.stats`` (cohen_kappa, kendall_tau, bootstrap_ci,
paired_permutation_test, bh_fdr); only measures it does not provide are defined here.
"""

import math
from itertools import combinations

import numpy as np
from researchkit import stats

NAN = float("nan")


# ---------------------------------------------------------------- labels

def quadratic_weighted_kappa(a, b, levels=(0, 1, 2, 3)) -> float:
    """Cohen's kappa with quadratic disagreement weights, for ordinal labels."""
    a, b = np.asarray(a, dtype=int), np.asarray(b, dtype=int)
    if len(a) == 0:
        return NAN
    k, index = len(levels), {lv: i for i, lv in enumerate(levels)}
    observed = np.zeros((k, k))
    for x, y in zip(a, b):
        observed[index[int(x)], index[int(y)]] += 1
    weights = np.array([[(i - j) ** 2 for j in range(k)] for i in range(k)], dtype=float) / (k - 1) ** 2
    expected = np.outer(observed.sum(axis=1), observed.sum(axis=0)) / observed.sum()
    denom = float((weights * expected).sum())
    return 1.0 if denom == 0 else 1.0 - float((weights * observed).sum()) / denom


def agreement(pred, gold, rel_threshold: int = 2) -> dict:
    """Judge labels ``pred`` against NIST ``gold`` on the same items. Binary relevance is
    grade >= ``rel_threshold`` (2 for TREC DL passages). fnr = share of relevant items
    the judge calls non-relevant; fpr = share of non-relevant items it calls relevant."""
    p, g = np.asarray(pred, dtype=int), np.asarray(gold, dtype=int)
    if len(p) == 0:
        return {"n": 0, "kappa": NAN, "kappa_binary": NAN, "qwk": NAN, "accuracy": NAN,
                "mean_error": NAN, "fnr": NAN, "fpr": NAN}
    pb, gb = p >= rel_threshold, g >= rel_threshold
    return {"n": int(len(p)),
            "kappa": stats.cohen_kappa(p, g),
            "kappa_binary": stats.cohen_kappa(pb, gb),
            "qwk": quadratic_weighted_kappa(p, g),
            "accuracy": float(np.mean(p == g)),
            "mean_error": float(np.mean(p - g)),
            "fnr": float(np.mean(~pb[gb])) if gb.any() else NAN,
            "fpr": float(np.mean(pb[~gb])) if (~gb).any() else NAN}


def label_shift(variant, reference, rel_threshold: int = 2) -> dict:
    """How labels move from the SAE view (``reference``) to a variant view, item by item."""
    v, r = np.asarray(variant, dtype=float), np.asarray(reference, dtype=float)
    if len(v) == 0:
        return {"n": 0, "mean_shift": NAN, "frac_changed": NAN, "frac_down": NAN, "frac_up": NAN,
                "frac_lost_relevance": NAN, "frac_gained_relevance": NAN}
    d = v - r
    return {"n": int(len(d)), "mean_shift": float(d.mean()), "frac_changed": float(np.mean(d != 0)),
            "frac_down": float(np.mean(d < 0)), "frac_up": float(np.mean(d > 0)),
            "frac_lost_relevance": float(np.mean((r >= rel_threshold) & (v < rel_threshold))),
            "frac_gained_relevance": float(np.mean((r < rel_threshold) & (v >= rel_threshold)))}


# ---------------------------------------------------------------- nDCG

def dcg(gains) -> float:
    return float(sum(g / math.log2(i + 2) for i, g in enumerate(gains)))


def ndcg_at_k(ranking, labels: dict, k: int = 10, condensed: bool = False,
              ideal_labels: "dict | None" = None) -> float:
    """nDCG@k for one query with linear gains (the grade), as trec_eval computes it.

    ``labels`` maps docid -> grade; unjudged documents gain 0 unless ``condensed`` first
    removes them from the ranking (condensed lists, for incomplete judgments). The ideal
    DCG comes from ``ideal_labels`` (default: ``labels``) -- pass the NIST qrels to give
    every label condition one shared normalizer, in which case values above 1 are
    possible. A query whose ideal DCG is 0 scores 0, keeping query sets aligned.
    """
    if condensed:
        ranking = [d for d in ranking if d in labels]
    gains = [max(labels.get(d, 0), 0) for d in ranking[:k]]
    ideal = sorted((max(g, 0) for g in (labels if ideal_labels is None else ideal_labels).values()), reverse=True)
    idcg = dcg(ideal[:k])
    return 0.0 if idcg == 0 else dcg(gains) / idcg


def per_query_ndcg(run: dict, labels: dict, qids, k: int = 10, condensed: bool = False,
                   ideal: "dict | None" = None) -> np.ndarray:
    """nDCG@k for each query in ``qids`` (a query missing from the run scores 0)."""
    return np.array([ndcg_at_k(run.get(q, []), labels.get(q, {}), k, condensed,
                               None if ideal is None else ideal.get(q, {})) for q in qids], dtype=float)


# ---------------------------------------------------------------- system orderings

def ranking_of(scores: dict) -> list:
    """Systems best first; ties broken by name so orderings are deterministic."""
    return sorted(scores, key=lambda s: (-scores[s], s))


def tau_ap(reference: dict, estimate: dict) -> float:
    """AP rank correlation (Yilmaz, Aslam & Robertson, SIGIR 2008) of the ordering induced
    by ``estimate`` against the one induced by ``reference`` (the "truth"). Like Kendall's
    tau it lies in [-1, 1], but swaps near the top cost more. Asymmetric."""
    systems = sorted(reference)
    if sorted(estimate) != systems:
        raise ValueError("reference and estimate must score the same systems")
    if len(systems) < 2:
        return NAN
    true_pos = {s: i for i, s in enumerate(ranking_of(reference))}
    est = ranking_of(estimate)
    total = 0.0
    for i in range(1, len(est)):
        correct = sum(true_pos[est[j]] < true_pos[est[i]] for j in range(i))
        total += correct / i
    return 2.0 * total / (len(est) - 1) - 1.0


def rank_correlation(reference: dict, estimate: dict) -> dict:
    """Kendall's tau (tau-b, via researchkit) and tau_AP between two system scorings."""
    systems = sorted(reference)
    x = [reference[s] for s in systems]
    y = [estimate[s] for s in systems]
    constant = len(set(x)) < 2 or len(set(y)) < 2
    t_ap = tau_ap(reference, estimate)
    t_ap_rev = tau_ap(estimate, reference)
    return {"n_systems": len(systems),
            "kendall_tau": NAN if constant or len(systems) < 2 else stats.kendall_tau(x, y),
            "tau_ap": t_ap, "tau_ap_symmetric": (t_ap + t_ap_rev) / 2}


def pairwise_decisions(per_query: dict, n_perm: int = 10_000, q: float = 0.05, seed: int = 0) -> dict:
    """For every pair of systems: +1 / -1 if the first is significantly better / worse
    (two-sided paired permutation test on per-query scores, Benjamini-Hochberg across all
    pairs at level ``q``), else 0. Returns {(a, b): decision} with a < b by name."""
    systems = sorted(per_query)
    pairs = list(combinations(systems, 2))
    if not pairs:
        return {}
    pvals = [stats.paired_permutation_test(per_query[a], per_query[b], n_perm=n_perm, seed=seed) for a, b in pairs]
    reject, _ = stats.bh_fdr(pvals, q=q)
    return {(a, b): (int(np.sign(np.mean(np.asarray(per_query[a]) - np.asarray(per_query[b])))) if rej else 0)
            for (a, b), rej in zip(pairs, reject)}


def decision_agreement(reference: dict, other: dict) -> dict:
    """Compare two sets of pairwise decisions (same keys). missed = significant under the
    reference but not under ``other``; spurious = the reverse; reversed = both
    significant in opposite directions."""
    keys = sorted(reference)
    r = np.array([reference[k] for k in keys])
    o = np.array([other[k] for k in keys])
    if len(keys) == 0:
        return {"pairs": 0, "agreement": NAN, "significant_reference": 0, "significant_other": 0,
                "missed": 0, "spurious": 0, "reversed": 0}
    return {"pairs": len(keys), "agreement": float(np.mean(r == o)),
            "significant_reference": int(np.sum(r != 0)), "significant_other": int(np.sum(o != 0)),
            "missed": int(np.sum((r != 0) & (o == 0))), "spurious": int(np.sum((r == 0) & (o != 0))),
            "reversed": int(np.sum(r * o < 0))}


def paired_difference(a, b, n_boot: int = 10_000, n_perm: int = 10_000, alpha: float = 0.05, seed: int = 0) -> dict:
    """mean(a - b) over paired per-query values with a bootstrap CI and a two-sided paired
    permutation p-value (both from researchkit.stats)."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    if len(a) < 2:
        m = float(np.mean(a - b)) if len(a) else NAN
        return {"mean": m, "ci_lo": NAN, "ci_hi": NAN, "p": NAN, "n": int(len(a))}
    point, lo, hi = stats.bootstrap_ci(a - b, n_boot=n_boot, alpha=alpha, seed=seed)
    return {"mean": point, "ci_lo": lo, "ci_hi": hi,
            "p": stats.paired_permutation_test(a, b, n_perm=n_perm, seed=seed), "n": int(len(a))}
