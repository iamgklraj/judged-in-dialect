"""Prediction-powered inference for a mean (Angelopoulos et al., Science 2023) and its
power-tuned variant PPI++ (Angelopoulos, Duchi & Zrnic, 2023).

Setting: ``y`` is what we want to average (e.g. per-query nDCG@10 under NIST labels, or a
per-query dialect gap), ``f`` is a cheap prediction of it available for every query (the
same measure under LLM labels). With n labeled queries (f and y) and N unlabeled ones
(f only):

    PPI     theta = mean(f_u) - mean(f_l - y_l)
            var   = var(f_u) / N + var(f_l - y_l) / n
    PPI++   theta = mean(y_l) + lam * (mean(f_u) - mean(f_l))
            lam   = cov(y_l, f_l) / ((1 + n / N) * var(f)),  clipped to [0, 1] by default
            var   = lam^2 var(f_u) / N + var(y_l - lam f_l) / n

lam = 1 recovers PPI and lam = 0 the classical mean of the labeled queries. Intervals use
the normal approximation theta +- z_{1 - alpha/2} sqrt(var). Clipping lam to [0, 1] and
estimating var(f) from all queries are this project's choices; the covariance uses the
labeled queries only.
"""

from dataclasses import dataclass

import numpy as np
from scipy import stats as st

METHODS = ("prediction_only", "classical", "ppi", "ppi++")


@dataclass
class Estimate:
    method: str
    estimate: float
    ci_lo: float
    ci_hi: float
    lam: "float | None" = None

    @property
    def width(self) -> float:
        return self.ci_hi - self.ci_lo


def _z(alpha: float) -> float:
    return float(st.norm.ppf(1 - alpha / 2))


def _interval(method: str, theta: float, var: float, alpha: float, lam=None) -> Estimate:
    half = _z(alpha) * float(np.sqrt(max(var, 0.0))) if np.isfinite(var) else float("inf")
    return Estimate(method, float(theta), float(theta - half), float(theta + half), lam)


def _var(x) -> float:
    x = np.asarray(x, dtype=float)
    return float(x.var(ddof=1)) if len(x) > 1 else float("nan")


def classical_mean(y_labeled, alpha: float = 0.05) -> Estimate:
    """Mean of the human-labeled queries only."""
    y = np.asarray(y_labeled, dtype=float)
    return _interval("classical", y.mean(), _var(y) / len(y), alpha)


def prediction_only_mean(f_all, alpha: float = 0.05) -> Estimate:
    """Treat the LLM-label measure as the truth (the naive practice). Its interval ignores
    judge bias, which is exactly what the coverage study exposes."""
    f = np.asarray(f_all, dtype=float)
    return _interval("prediction_only", f.mean(), _var(f) / len(f), alpha)


def ppi_mean(y_labeled, f_labeled, f_unlabeled, alpha: float = 0.05) -> Estimate:
    y, fl, fu = (np.asarray(x, dtype=float) for x in (y_labeled, f_labeled, f_unlabeled))
    theta = fu.mean() - (fl - y).mean()
    return _interval("ppi", theta, _var(fu) / len(fu) + _var(fl - y) / len(y), alpha, lam=1.0)


def ppi_plus_plus_lambda(y_labeled, f_labeled, f_unlabeled, clip: bool = True) -> float:
    y, fl, fu = (np.asarray(x, dtype=float) for x in (y_labeled, f_labeled, f_unlabeled))
    n, big_n = len(y), len(fu)
    var_f = _var(np.concatenate([fl, fu]))
    if not np.isfinite(var_f) or var_f == 0 or n < 2:
        return 0.0
    cov = float(np.cov(y, fl, ddof=1)[0, 1])
    lam = cov / ((1 + n / big_n) * var_f)
    return float(np.clip(lam, 0.0, 1.0)) if clip else float(lam)


def ppi_plus_plus_mean(y_labeled, f_labeled, f_unlabeled, alpha: float = 0.05, clip: bool = True) -> Estimate:
    y, fl, fu = (np.asarray(x, dtype=float) for x in (y_labeled, f_labeled, f_unlabeled))
    lam = ppi_plus_plus_lambda(y, fl, fu, clip=clip)
    theta = y.mean() + lam * (fu.mean() - fl.mean())
    var = lam ** 2 * _var(fu) / len(fu) + _var(y - lam * fl) / len(y)
    return _interval("ppi++", theta, var, alpha, lam=lam)


def coverage_study(y_all, f_all, n_labeled: int, repeats: int = 500, alpha: float = 0.05, seed: int = 0,
                   clip: bool = True) -> dict:
    """Repeatedly pretend only ``n_labeled`` random queries have human labels and estimate
    mean(y_all) -- the full-label value, which is known here -- with each method.

    Returns {method: {bias, abs_bias, rmse, coverage, width}} over ``repeats`` random
    splits. Vectorized over splits; the formulas match the scalar functions above.
    """
    y, f = np.asarray(y_all, dtype=float), np.asarray(f_all, dtype=float)
    total, n = len(y), int(n_labeled)
    if not 2 <= n <= total - 2:
        raise ValueError(f"need 2 <= n_labeled <= {total - 2} for {total} queries, got {n}")
    truth, z = float(y.mean()), _z(alpha)
    rng = np.random.default_rng(seed)
    order = np.argsort(rng.random((repeats, total)), axis=1)
    lab, unl = order[:, :n], order[:, n:]
    yl, fl, fu = y[lab], f[lab], f[unl]
    big_n = total - n

    def var(a):
        return a.var(axis=1, ddof=1)

    est, half = {}, {}
    est["prediction_only"] = np.full(repeats, f.mean())
    half["prediction_only"] = np.full(repeats, z * np.sqrt(_var(f) / total))
    est["classical"] = yl.mean(axis=1)
    half["classical"] = z * np.sqrt(var(yl) / n)
    est["ppi"] = fu.mean(axis=1) - (fl - yl).mean(axis=1)
    half["ppi"] = z * np.sqrt(var(fu) / big_n + var(fl - yl) / n)
    var_f = _var(f)
    cov = ((yl - yl.mean(axis=1, keepdims=True)) * (fl - fl.mean(axis=1, keepdims=True))).sum(axis=1) / (n - 1)
    lam = cov / ((1 + n / big_n) * var_f) if var_f > 0 else np.zeros(repeats)
    lam = np.clip(lam, 0.0, 1.0) if clip else lam
    est["ppi++"] = yl.mean(axis=1) + lam * (fu.mean(axis=1) - fl.mean(axis=1))
    half["ppi++"] = z * np.sqrt(lam ** 2 * var(fu) / big_n + var(yl - lam[:, None] * fl) / n)

    out = {}
    for m in METHODS:
        err = est[m] - truth
        out[m] = {"bias": float(err.mean()), "abs_bias": float(abs(err.mean())),
                  "rmse": float(np.sqrt(np.mean(err ** 2))),
                  "coverage": float(np.mean(np.abs(err) <= half[m] + 1e-12)),
                  "width": float(np.mean(2 * half[m]))}
    return out
