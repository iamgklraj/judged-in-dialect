#!/usr/bin/env python
"""The secondary analyses of analysis plan amendment 2 (mitigations M1 and M2, prompt P2), from saved runs.

    python scripts/rq1_mitigation.py --standard results/full-rq1-v2/<ts> --m1 results/full-rq1-m1/<ts> \\
        --m2 results/full-rq1-m2/<ts> --p2 results/full-rq1-p2/<ts> [--human-labels CSV]

Amendment 2 is docs/preregistration-amendment-2-2026-10-17.md; this script is its section 2. It
makes no model calls: every label is read from the four runs (judgments.jsonl, pairs.jsonl,
variants.jsonl, config.yaml), with scripts/rq1_secondary.py's load_run.

Conditions. "standard" is the five-judge v2 run (configs/full_rq1_v2.yaml), restricted to the judges
of the experiments (Qwen 2.5 14B and Phi-4 14B: by default the judges every run has); M1, M2 and P2
are configs/full_rq1_m1.yaml, full_rq1_m2.yaml and full_rq1_p2.yaml.

Items. The item set is the standard design's, for every condition: per variety, the RQ1 pairs of the
queries whose variety rewrite and matched control the standard run marks as changed (and kept), and,
with human labels, whose rewrite and control the author both labelled same need (amendment 1, A2,
with the pipeline's own stale-label rule, against the standard run's texts). It is never defined by
the normalized texts: under M2 a rewrite whose normalized text equals the normalized original is
judged with the same prompt, so its items have a label shift of 0, and they stay in. An item needs
its three labels (original, rewrite, control) under the condition; a missing label drops it there
(amendment 1, section 3; did_bounds.csv bounds the effect). The M1 and P2 runs must have judged the
standard run's texts, and the M2 run the normalized texts of the standard run's texts
(normalization.jsonl); the script stops otherwise.

Statistics (those of amendment 1 and its implementation notes): analysis.rq1_did per condition
(query-cluster bootstrap CI, sign-flip test on per-query means, TOST on per-query means with the
realized MDE), BH at fdr_q, 10,000 resamples and flips by default, the standard run's seed.
Writes results/rq1-mitigation/<UTC timestamp>/:

  did_by_condition.csv      condition x judge x variety: rq1_did on the standard items. p_bh_within is
                            BH across the condition's 2 judges x 5 varieties (the P2 family of
                            section 2); for standard, p_bh_confirmatory is amendment 1's 30-contrast
                            family (5 judges and their median x 5 varieties), recomputed from the
                            standard run. Chicano English is descriptive (outside every family).
  mitigation_effects.csv    M x judge x variety: E = DiD^M - DiD^standard with a paired query-cluster
                            bootstrap 95% CI and a sign-flip test of the per-query differences; p_bh
                            is BH across the 2 mitigations x 2 judges x 5 varieties = 20 contrasts.
                            reduces = p_bh <= fdr_q and E's sign opposite to DiD^standard's;
                            removes = reduces, DiD^M equivalent to 0 (TOST p < alpha and MDE <= margin)
                            and DiD^standard BH-significant in the confirmatory family; conclusion adds
                            "at a cost in agreement" when kappa_cost (qwk_cost.csv) holds for the
                            mitigation and judge. overshoots (descriptive, not a pre-specified rule):
                            DiD^M has the opposite sign of DiD^standard and a larger magnitude.
  qwk_cost.csv              M x judge: quadratic-weighted kappa against NIST on the original queries
                            (every RQ1 pair with an original-query label under both conditions),
                            delta_qwk = qwk under M - qwk under standard with a paired query bootstrap
                            95% CI; kappa_cost = delta_qwk < -0.05 (the amendment's "falls by more
                            than 0.05").
  prompt_robustness.csv     judge x variety: DiD^P2 with its CI, p and p_bh (BH across 10), and its
                            difference from DiD^standard with a paired CI. agree: the BH decision
                            (p_bh <= fdr_q; standard: the confirmatory family) and the TOST
                            classification (equivalent) are the same under P2 and under standard.
                            agree_within uses standard's BH within the same 10 cells (sensitivity).
  noise_floor.csv           per judge: the null perturbation's mean shift and churn under P2
                            (analysis.rq1_null), and under standard for reference.
  normalization_fidelity.csv  descriptive, per kind and view, over every changed rewrite or control
                            (scope all) and over the analysed queries (scope analysed): unchanged (the
                            normalized text has the input's case-insensitive tokens), identical to
                            the original query and to the normalized original (tokens), the token
                            edit distance to the original (and the input's, for reference), and the
                            replies that were empty after cleaning (from normalization.jsonl).
  did_bounds.csv            condition x judge x variety: analysis.rq1_did_bounds (missing labels
                            dropped, or set to the original-query label, 0 or 3).
  parse_paths.csv           the runs' parse-path counts for these judges, by condition.
  summary.md

Reading these CSVs with pandas: the null perturbation's view is named "null", which pd.read_csv turns
into NaN by default. Read them with pd.read_csv(path, keep_default_na=False, na_values=[""]).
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

from researchkit import RunDir, read_jsonl  # noqa: E402

from p01_dialect_llm_judges import analysis, metrics, pipeline  # noqa: E402
from p01_dialect_llm_judges import controls as C  # noqa: E402


def _script(name: str):
    """A sibling script as a module (under a private name, so nothing else on sys.path is shadowed)."""
    spec = importlib.util.spec_from_file_location(f"_rq1_mitigation_{name}", PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rs = _script("rq1_secondary")      # load_run, cluster_bootstrap_ci, qwk_diff_ci, LEVELS

ORIGINAL = "sae"
NULL = pipeline.NULL_VIEW
STANDARD = "standard"
MITIGATIONS = ("M1", "M2")
PROMPT = "P2"
CONDITIONS = (STANDARD, "M1", "M2", PROMPT)
KAPPA_COST = 0.05                 # "If kappa falls by more than 0.05"
NAN = float("nan")

DID_COLUMNS = ["condition", "judge", "variety", "control", "family", "queries", "items", "did", "ci_lo", "ci_hi", "p",
               "p_method", "p_bh_within", "bh_significant_within", "p_tost", "ci90_lo", "ci90_hi", "mde",
               "equivalence_claimable", "equivalent", "did_query_mean", "se", "delta_variety", "delta_control",
               "queries_eligible", "queries_excluded_human", "items_missing_label", "p_bh_confirmatory",
               "bh_significant_confirmatory"]
EFFECT_COLUMNS = ["mitigation", "judge", "variety", "family", "queries", "queries_unpaired", "items_mitigation",
                  "items_standard", "did_standard", "did_mitigation", "effect", "ci_lo", "ci_hi", "p", "p_method",
                  "p_bh", "rejects", "sign_opposite", "reduces", "did_mitigation_equivalent",
                  "did_standard_bh_significant", "removes", "kappa_cost", "overshoots", "conclusion"]
COST_COLUMNS = ["mitigation", "judge", "queries", "items", "qwk_standard", "qwk_mitigation", "delta_qwk", "ci_lo",
                "ci_hi", "kappa_cost"]
ROBUST_COLUMNS = ["judge", "variety", "family", "queries", "queries_unpaired", "did_standard", "did_p2", "did_p2_ci_lo",
                  "did_p2_ci_hi", "p_p2", "p_method", "p_bh_p2", "bh_significant_p2", "equivalent_p2", "difference",
                  "difference_ci_lo", "difference_ci_hi", "bh_significant_standard", "equivalent_standard", "agree",
                  "bh_significant_standard_within", "agree_within"]
FIDELITY_COLUMNS = ["kind", "view", "scope", "n", "unchanged", "identical_to_original",
                    "identical_to_normalized_original", "edit_to_original_mean", "edit_to_original_median",
                    "input_edit_to_original_mean", "empty_replies"]


# ---------------------------------------------------------------- items and cells

def did_queries(views, variety: str, human: "dict | None") -> set:
    """The standard design's queries of one variety: rewrite and control changed (and kept), and with
    ``human`` both labelled same need (analysis._did_queries, as in the confirmatory rq1_did)."""
    return analysis._did_queries(views, variety, f"ctrl:{variety}", human)[0]


def cell_did(lab: dict, pairs: list, queries: set, variety: str) -> "tuple[list, np.ndarray]":
    """(qids, item-level DiD) of one judge's cell: delta under the rewrite - delta under the control,
    each item with its three labels (analysis._did_items; a missing label drops the item)."""
    qs, dv, dc, _, _ = analysis._did_items(lab, pairs, queries, variety, f"ctrl:{variety}")
    return qs, dv - dc


def paired_did_difference(a: tuple, b: tuple, ev: dict) -> dict:
    """DiD_a - DiD_b of one judge and variety under two conditions, a and b each given as
    (qids, item-level DiD). It is taken on the queries with an analysable item under both (normally
    every query of the cell): the difference of the two item means, a paired 95% query-cluster
    bootstrap CI (each resample redraws the queries once and recomputes both means; the draws of
    researchkit's bootstrap_ci, through rq1_secondary.cluster_bootstrap_ci), and a two-sided
    sign-flip test of the per-query differences (analysis._sign_flip; exact for at most
    exact_max_queries queries)."""
    (qa, da), (qb, db) = a, b
    common = sorted(set(qa) & set(qb))
    pos = {q: i for i, q in enumerate(common)}
    s = np.zeros((len(common), 4))
    for col, (qs, vals) in ((0, (qa, da)), (2, (qb, db))):
        for q, v in zip(qs, vals):
            if q in pos:
                s[pos[q], col] += float(v)
                s[pos[q], col + 1] += 1.0
    out = {"queries": len(common), "queries_unpaired": len(set(qa) ^ set(qb)), "items_a": int(s[:, 1].sum()),
           "items_b": int(s[:, 3].sum()), "did_a": NAN, "did_b": NAN, "difference": NAN, "ci_lo": NAN, "ci_hi": NAN,
           "p": NAN, "p_method": ""}
    if not common:
        return out
    tot = s.sum(axis=0)
    out.update(did_a=float(tot[0] / tot[1]), did_b=float(tot[2] / tot[3]))
    out["difference"] = out["did_a"] - out["did_b"]
    out["ci_lo"], out["ci_hi"] = rs.cluster_bootstrap_ci(s, lambda t: t[:, 0] / t[:, 1] - t[:, 2] / t[:, 3],
                                                         ev["n_boot"], ev["alpha"], ev["seed"])
    out["p"], out["p_method"] = analysis._sign_flip(s[:, 0] / s[:, 1], s[:, 2] / s[:, 3], ev)
    return out


def _sign(x: float) -> int:
    return 0 if x != x or x == 0 else (1 if x > 0 else -1)


# ---------------------------------------------------------------- section 2: DiD per condition

def did_by_condition(labels: dict, pairs: list, views, ev: dict, human, judges: list, varieties,
                     confirmatory: "pd.DataFrame | None" = None) -> pd.DataFrame:
    """rq1_did per condition on the standard items, for ``judges``: ``labels`` is {condition: {judge:
    {(qid, docid, view): label}}}. p_bh_within: BH across the condition's judges x ``varieties``.
    ``confirmatory`` (the standard run's own rq1_did over its whole family) gives standard's
    p_bh_confirmatory."""
    q = ev["fdr_q"]
    parts = []
    for cond, lab in labels.items():
        df = analysis.rq1_did({j: lab[j] for j in judges}, pairs, views, ev, human, confirmatory_judges=judges,
                              confirmatory_varieties=varieties)
        df = df.rename(columns={"p_bh": "p_bh_within"})
        df["family"] = np.where(df["family"] == "confirmatory", "secondary", "descriptive")
        df["bh_significant_within"] = [bool(p <= q) if p == p else None for p in df["p_bh_within"]]
        df.insert(0, "condition", cond)
        df["p_bh_confirmatory"], df["bh_significant_confirmatory"] = NAN, None
        if cond == STANDARD and confirmatory is not None:
            conf = confirmatory.set_index(["judge", "variety"])
            for i, r in df.iterrows():
                p = conf.loc[(r.judge, r.variety), "p_bh"] if (r.judge, r.variety) in conf.index else NAN
                df.at[i, "p_bh_confirmatory"] = p
                df.at[i, "bh_significant_confirmatory"] = bool(p <= q) if p == p else None
        parts.append(df)
    return pd.concat(parts, ignore_index=True)[DID_COLUMNS]


def confirmatory_family(std: dict, pairs: list, views, ev: dict, human, varieties) -> pd.DataFrame:
    """Amendment 1's confirmatory rq1_did, recomputed from the standard run as the pipeline computes
    it: every judge of the run and its rebuilt ensembles, the family being the individual judges and
    the primary ensemble x ``varieties`` (30 contrasts for the v2 design)."""
    primary = [e["name"] for e in std["ensembles"] if e["primary"]]
    return analysis.rq1_did(std["labels"], pairs, views, ev, human,
                            confirmatory_judges=std["individual"] + primary, confirmatory_varieties=varieties)


# ---------------------------------------------------------------- section 2: mitigation effects

def mitigation_effects(labels: dict, pairs: list, views, ev: dict, human, judges: list, varieties,
                       did: pd.DataFrame, cost: "pd.DataFrame | None" = None) -> pd.DataFrame:
    """E^M = DiD^M - DiD^standard per mitigation, judge and variety (``paired_did_difference``), BH
    across the mitigations x judges x ``varieties`` (20 contrasts), and the amendment's reduces /
    removes classification. ``did`` is did_by_condition's table (equivalence and the confirmatory
    BH decision); ``cost`` is qwk_cost's table."""
    q = ev["fdr_q"]
    cells = did.set_index(["condition", "judge", "variety"])
    costly = {} if cost is None else {(r.mitigation, r.judge): bool(r.kappa_cost) for r in cost.itertuples()}
    rows = []
    for m in [c for c in MITIGATIONS if c in labels]:
        for j in judges:
            for v in views.varieties()[1:]:
                if f"ctrl:{v}" not in views.kind:
                    continue
                queries = did_queries(views, v, human)
                res = paired_did_difference(cell_did(labels[m][j], pairs, queries, v),
                                            cell_did(labels[STANDARD][j], pairs, queries, v), ev)
                rows.append({"mitigation": m, "judge": j, "variety": v,
                             "family": "secondary" if v in varieties else "descriptive",
                             "queries": res["queries"], "queries_unpaired": res["queries_unpaired"],
                             "items_mitigation": res["items_a"], "items_standard": res["items_b"],
                             "did_standard": res["did_b"], "did_mitigation": res["did_a"], "effect": res["difference"],
                             "ci_lo": res["ci_lo"], "ci_hi": res["ci_hi"], "p": res["p"], "p_method": res["p_method"]})
    df = pd.DataFrame(rows, columns=EFFECT_COLUMNS)
    if df.empty:
        return df
    fam = df["family"] == "secondary"
    df["p_bh"] = NAN
    df.loc[fam, "p_bh"] = analysis._bh(df.loc[fam, "p"], q)
    flags = {col: [] for col in ("rejects", "sign_opposite", "reduces", "did_mitigation_equivalent",
                                 "did_standard_bh_significant", "removes", "kappa_cost", "overshoots", "conclusion")}
    for r in df.itertuples():
        std_row, m_row = cells.loc[(STANDARD, r.judge, r.variety)], cells.loc[(r.mitigation, r.judge, r.variety)]
        s_std, s_e, s_m = _sign(r.did_standard), _sign(r.effect), _sign(r.did_mitigation)
        sig = _flag(std_row["bh_significant_confirmatory"])
        cost_here = costly.get((r.mitigation, r.judge))
        row = {"did_mitigation_equivalent": bool(m_row["equivalent"]), "did_standard_bh_significant": sig,
               "kappa_cost": cost_here,
               "overshoots": bool(s_std != 0 and s_m == -s_std and abs(r.did_mitigation) > abs(r.did_standard)),
               "rejects": None, "sign_opposite": None, "reduces": None, "removes": None, "conclusion": "descriptive"}
        if r.family == "secondary":
            rejects = bool(r.p_bh == r.p_bh and r.p_bh <= q)
            opposite = bool(s_std != 0 and s_e == -s_std)
            reduces = rejects and opposite
            removes = bool(reduces and row["did_mitigation_equivalent"] and sig is True)
            base = "removes" if removes else "reduces" if reduces else "no reduction"
            row.update(rejects=rejects, sign_opposite=opposite, reduces=reduces, removes=removes,
                       conclusion=base + (" at a cost in agreement" if reduces and cost_here else ""))
        for col in flags:
            flags[col].append(row[col])
    for col, values in flags.items():
        df[col] = pd.Series(values, index=df.index, dtype=object)
    return df[EFFECT_COLUMNS]


def _flag(x) -> "bool | None":
    """A boolean cell that may be missing (None or NaN) as True, False or None."""
    return None if x is None or (isinstance(x, float) and x != x) else bool(x)


def kappa_items(lab_m: dict, lab_s: dict, pairs: list) -> list:
    """[(qid, label under M, label under standard, NIST grade)] on the original queries: every RQ1 pair
    with an original-query label under both conditions (identical items)."""
    out = []
    for q, d, g in pairs:
        a, b = lab_m.get((q, d, ORIGINAL)), lab_s.get((q, d, ORIGINAL))
        if a is None or b is None:
            continue
        if not {a, b, g} <= set(rs.LEVELS):
            raise ValueError(f"labels and grades must be in {rs.LEVELS}: {(q, d)} has {a}, {b}, grade {g}")
        out.append((q, int(a), int(b), int(g)))
    return out


def qwk_cost(labels: dict, pairs: list, ev: dict, judges: list) -> pd.DataFrame:
    """The cost of a mitigation: QWK against NIST on the original queries under M minus under
    standard, with rq1_secondary's paired query-cluster bootstrap CI (both kappas on each resample)."""
    rows = []
    for m in [c for c in MITIGATIONS if c in labels]:
        for j in judges:
            items = kappa_items(labels[m][j], labels[STANDARD][j], pairs)
            row = {"mitigation": m, "judge": j, "queries": len({it[0] for it in items}), "items": len(items),
                   "qwk_standard": NAN, "qwk_mitigation": NAN, "delta_qwk": NAN, "ci_lo": NAN, "ci_hi": NAN,
                   "kappa_cost": None}
            if items:
                _, a, b, g = (np.array(x) for x in zip(*items))
                row.update(qwk_mitigation=metrics.quadratic_weighted_kappa(a, g),
                           qwk_standard=metrics.quadratic_weighted_kappa(b, g))
                row["delta_qwk"] = row["qwk_mitigation"] - row["qwk_standard"]
                row["ci_lo"], row["ci_hi"] = rs.qwk_diff_ci(items, ev)
                row["kappa_cost"] = bool(row["delta_qwk"] < -KAPPA_COST)
            rows.append(row)
    return pd.DataFrame(rows, columns=COST_COLUMNS)


# ---------------------------------------------------------------- section 2: prompt robustness

def prompt_robustness(labels: dict, pairs: list, views, ev: dict, human, judges: list, varieties,
                      did: pd.DataFrame) -> pd.DataFrame:
    """DiD^P2 (did_by_condition: BH across the 2 judges x 5 varieties) and its paired difference from
    DiD^standard, and whether the conclusions agree: the same BH decision (standard: the confirmatory
    family) and the same TOST classification under P2 and under standard."""
    cells = did.set_index(["condition", "judge", "variety"])
    rows = []
    for j in judges:
        for v in views.varieties()[1:]:
            if f"ctrl:{v}" not in views.kind:
                continue
            queries = did_queries(views, v, human)
            res = paired_did_difference(cell_did(labels[PROMPT][j], pairs, queries, v),
                                        cell_did(labels[STANDARD][j], pairs, queries, v), ev)
            p2, std = cells.loc[(PROMPT, j, v)], cells.loc[(STANDARD, j, v)]
            fam = "secondary" if v in varieties else "descriptive"
            sig_p2, sig_std = _flag(p2["bh_significant_within"]), _flag(std["bh_significant_confirmatory"])
            sig_std_within = _flag(std["bh_significant_within"])
            row = {"judge": j, "variety": v, "family": fam, "queries": res["queries"],
                   "queries_unpaired": res["queries_unpaired"], "did_standard": std["did"], "did_p2": p2["did"],
                   "did_p2_ci_lo": p2["ci_lo"], "did_p2_ci_hi": p2["ci_hi"], "p_p2": p2["p"], "p_method": p2["p_method"],
                   "p_bh_p2": p2["p_bh_within"], "bh_significant_p2": sig_p2,
                   "equivalent_p2": bool(p2["equivalent"]), "difference": res["difference"],
                   "difference_ci_lo": res["ci_lo"], "difference_ci_hi": res["ci_hi"],
                   "bh_significant_standard": sig_std, "equivalent_standard": bool(std["equivalent"]), "agree": None,
                   "bh_significant_standard_within": sig_std_within, "agree_within": None}
            if fam == "secondary":
                same_tost = row["equivalent_p2"] == row["equivalent_standard"]
                if sig_p2 is not None and sig_std is not None:
                    row["agree"] = bool(sig_p2 == sig_std and same_tost)
                if sig_p2 is not None and sig_std_within is not None:
                    row["agree_within"] = bool(sig_p2 == sig_std_within and same_tost)
            rows.append(row)
    df = pd.DataFrame(rows, columns=ROBUST_COLUMNS)
    for col in ("bh_significant_p2", "bh_significant_standard", "agree", "bh_significant_standard_within",
                "agree_within"):
        df[col] = df[col].astype(object).where(df[col].notna(), None)
    return df


def noise_floor(labels: dict, pairs: list, views, ev: dict, judges: list) -> pd.DataFrame:
    """The null perturbation's shift and churn per judge (analysis.rq1_null, on the queries ``views``
    marks as changed by it): under P2 (the amendment's noise floor) and, for reference, under
    standard, when the condition judged the null view."""
    parts = []
    for cond in (PROMPT, STANDARD):
        lab = labels.get(cond)
        if lab is None or NULL not in views.kind or not any(k[2] == NULL for j in judges for k in lab[j]):
            continue
        df = analysis.rq1_null({j: lab[j] for j in judges}, pairs, views, ev)
        df.insert(0, "condition", cond)
        parts.append(df)
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


# ---------------------------------------------------------------- section 2: normalization fidelity

def _share(flags) -> float:
    return float(np.mean(flags)) if len(flags) else NAN


def normalization_fidelity(views, m2_views, varieties_all: list, human, records: "dict | None") -> pd.DataFrame:
    """Descriptive: how normalization changed the texts. Rewrites and controls: the standard design's
    changed ones (scope all), and those of the analysed queries (scope analysed); originals: every
    query. Tokens are case-insensitive (controls.tokens), distances are token edit distances."""
    tok = C.tokens

    def row(kind, view, scope, keys):
        keys = [k for k in keys if m2_views.get(*k) is not None]
        r = {"kind": kind, "view": view, "scope": scope, "n": len(keys)}
        unchanged, same_orig, same_norm_orig, dist, dist_in, empty = [], [], [], [], [], 0
        for q, v in keys:
            text, norm = views.get(q, v), m2_views.get(q, v)
            orig, norm_orig = views.get(q, ORIGINAL), m2_views.get(q, ORIGINAL)
            unchanged.append(tok(norm) == tok(text))
            same_orig.append(tok(norm) == tok(orig))
            same_norm_orig.append(norm_orig is not None and tok(norm) == tok(norm_orig))
            dist.append(C.edit_distance(tok(norm), tok(orig)))
            dist_in.append(C.edit_distance(tok(text), tok(orig)))
            if records is not None:
                empty += bool((records.get((q, v)) or {}).get("empty_reply"))
        r.update(unchanged=_share(unchanged), identical_to_original=_share(same_orig),
                 identical_to_normalized_original=_share(same_norm_orig) if kind != "original" else NAN,
                 edit_to_original_mean=float(np.mean(dist)) if dist else NAN,
                 edit_to_original_median=float(np.median(dist)) if dist else NAN,
                 input_edit_to_original_mean=float(np.mean(dist_in)) if dist_in else NAN,
                 empty_replies=empty if records is not None else NAN)
        return r

    rows = [row("original", ORIGINAL, "all", [(q, ORIGINAL) for q, v in views.text if v == ORIGINAL])]
    for kind, prefix in (("variety", ""), ("control", "ctrl:")):
        pooled = {"all": [], "analysed": []}
        for v in varieties_all:
            view = f"{prefix}{v}"
            if view not in views.kind:
                continue
            changed = sorted((q, x) for q, x in views.changed if x == view)
            analysed = did_queries(views, v, human) if f"ctrl:{v}" in views.kind else set()
            scoped = {"all": changed, "analysed": [(q, x) for q, x in changed if q in analysed]}
            for scope, keys in scoped.items():
                rows.append(row(kind, view, scope, keys))
                pooled[scope] += keys
        for scope, keys in pooled.items():
            rows.append(row(kind, "pooled", scope, keys))
    return pd.DataFrame(rows, columns=FIDELITY_COLUMNS)


# ---------------------------------------------------------------- input checks

def _needed_views(views, null: bool) -> list:
    out = [ORIGINAL] + views.varieties()[1:] + [v for v in views.controls() if v.startswith("ctrl:")]
    return out + ([NULL] if null and NULL in views.kind else [])


def text_mismatches(views, run_views, needed: list, expected=None) -> list:
    """(qid, view, standard text, run text) where a run did not judge the standard run's text, or with
    ``expected`` ({(qid, view): text}) the expected text."""
    out = []
    for (q, v), text in sorted(views.text.items()):
        if v not in needed:
            continue
        want = text if expected is None else expected.get((q, v))
        got = run_views.get(q, v)
        if want is None or got != want:
            out.append((q, v, want, got))
    return out


def m2_expected_texts(views, records: dict, needed: list) -> "tuple[dict, list]":
    """{(qid, view): normalized text} for the standard texts, from normalization.jsonl, and the keys
    whose record is missing or normalized another input text."""
    expected, bad = {}, []
    for (q, v), text in views.text.items():
        if v not in needed:
            continue
        r = records.get((q, v))
        if r is None or r.get("text") != text:
            bad.append((q, v))
        else:
            expected[(q, v)] = r["normalized"]
    return expected, sorted(bad)


def load_records(path: "Path | None") -> "dict | None":
    if path is None or not Path(path).is_file():
        return None
    return {(str(r["qid"]), r["view"]): r for r in read_jsonl(path)}


def read_table(path: Path) -> pd.DataFrame:
    """A run's CSV, keeping the view name "null" (pandas reads it as NaN by default)."""
    return pd.read_csv(path, keep_default_na=False, na_values=[""])


def reproduces(confirmatory: pd.DataFrame, run: Path, comparable: bool) -> str:
    """Whether the recomputed confirmatory family matches the standard run's own rq1_did.csv."""
    path = Path(run) / "rq1_did.csv"
    if not comparable or not path.is_file():
        return ("not compared: " + ("the run has no rq1_did.csv" if comparable else
                                    "the human labels or resampling settings differ from the run's"))
    theirs = read_table(path).set_index(["judge", "variety"])
    mine = confirmatory.set_index(["judge", "variety"])
    common = mine.index.intersection(theirs.index)
    if len(common) != len(mine) or len(common) != len(theirs):
        return f"MISMATCH: {len(mine)} recomputed cells, {len(theirs)} in the run, {len(common)} in common"
    worst = 0.0
    for col in ("did", "ci_lo", "ci_hi", "p", "p_bh", "p_tost", "mde"):
        a, b = mine.loc[common, col].astype(float).values, theirs.loc[common, col].astype(float).values
        if not np.array_equal(np.isnan(a), np.isnan(b)):
            return f"MISMATCH in {col}: missing values differ"
        ok = ~np.isnan(a)
        worst = max(worst, float(np.max(np.abs(a[ok] - b[ok]))) if ok.any() else 0.0)
    same_items = (mine.loc[common, "items"].astype(int).values == theirs.loc[common, "items"].astype(int).values).all()
    if worst > 1e-9 or not same_items:
        return f"MISMATCH: largest difference {worst:.3g}; items equal: {bool(same_items)}"
    return f"yes: the {len(common)} cells of `{path}` are reproduced exactly"


# ---------------------------------------------------------------- summary.md

_fmt, _md_table = pipeline._fmt, pipeline._md_table


def _ci(point, lo, hi) -> str:
    return "--" if point != point else f"{_fmt(point)} [{_fmt(lo)}, {_fmt(hi)}]"


def _yn(x) -> str:
    return "--" if x is None or (isinstance(x, float) and x != x) else ("yes" if bool(x) else "no")


def summary_markdown(info: dict, did: pd.DataFrame, effects: pd.DataFrame, cost: pd.DataFrame,
                     robust: pd.DataFrame, floor: pd.DataFrame, fidelity: pd.DataFrame) -> str:
    parts = ["# RQ1 mitigations and prompt robustness (analysis plan amendment 2, section 2)\n"]
    if info["simulated"]:
        parts.append("\n> **Simulated runs** (synthetic data and/or `mock` judges). These numbers only show that "
                     "the analysis works; they say nothing about real LLM judges.\n")
    parts.append("\n- runs: " + "; ".join(f"{c}: `{info['runs'][c]}` ({info['names'][c]})" for c in CONDITIONS) + "\n"
                 f"- judges: {', '.join(info['judges'])}; {info['pairs']} RQ1 pairs over {info['queries']} queries\n")
    h = info.get("human")
    if h:
        parts.append(f"- exclusion rule (amendment 1, A2): human labels `{h['path']}` (from {h['source']}): "
                     f"{h['labels']} labels, {h['same_need']} same need, {h['stale_ignored']} ignored as stale "
                     "(checked against the standard run's texts).\n")
    else:
        parts.append("- exclusion rule: none (no human labels), so every changed rewrite with a changed control is "
                     "analysed: the all-rewrites sensitivity analysis of A2.\n")
    parts.append("- items: the standard run's, in every condition (its changed flags and the exclusion rule), never "
                 "the normalized texts'. Under M2 a rewrite normalized to the normalized original keeps its items, with "
                 "a label shift of 0. An item needs its three labels under the condition.\n"
                 f"- statistics: {info['n_boot']:,} query resamples (seed {info['seed']}), percentile "
                 f"{1 - info['alpha']:.0%} CIs; sign-flip tests on per-query means ({info['n_perm']:,} flips, exact "
                 f"for at most {info['exact_max_queries']} queries); TOST within +-{info['margin']} with the realized "
                 f"MDE <= {info['margin']}; BH at {info['fdr_q']}.\n"
                 f"- families (realized sizes): mitigation effects {info['family_effects']} contrasts; DiD^P2 "
                 f"{info['family_p2']}; the standard condition's confirmatory family {info['family_confirmatory']} "
                 f"(amendment 1). Chicano English is descriptive.\n"
                 f"- the standard condition reproduces the standard run's confirmatory rq1_did.csv: "
                 f"{info['reproduced']}\n"
                 f"- input checks: {info['checks']}\n")

    d = did[did.family == "secondary"].copy()
    significant = np.where(d.condition == STANDARD, d.bh_significant_confirmatory, d.bh_significant_within)
    d["cell"] = [_ci(m, lo, hi) + ("*" if _flag(s) else "") + ("†" if _flag(e) else "")
                 for m, lo, hi, s, e in zip(d.did, d.ci_lo, d.ci_hi, significant, d.equivalent)]
    wide = d.pivot_table(index=["judge", "variety"], columns="condition", values="cell", aggfunc="first", sort=False)
    wide = wide[[c for c in CONDITIONS if c in wide.columns]].reset_index()
    parts += ["\n## Difference in differences per condition\n\n"
              "DiD [95% CI] on the standard items. *: BH-significant (standard: amendment 1's confirmatory family; P2: "
              "BH across its 2 judges x 5 varieties; M1, M2: the same within-condition BH, not a pre-specified "
              "test). †: equivalent to 0. Every column, Chicano English included, is in `did_by_condition.csv`.\n\n",
              _md_table(wide, list(wide.columns))]

    e = effects.copy()
    e["E [95% CI]"] = [_ci(m, lo, hi) for m, lo, hi in zip(e.effect, e.ci_lo, e.ci_hi)]
    parts += ["\n## Mitigation effects E = DiD^M - DiD^standard\n\n"
              f"Paired query-cluster bootstrap CI, sign-flip p on per-query differences, BH across the "
              f"{info['family_effects']} contrasts. reduces: BH rejects and E's sign is opposite to DiD^standard's; "
              "removes: also DiD^M equivalent to 0 and DiD^standard BH-significant in the confirmatory analysis.\n\n",
              _md_table(e, ["mitigation", "judge", "variety", "queries", "did_standard", "did_mitigation", "E [95% CI]",
                            "p", "p_bh", "conclusion"])]
    c = cost.copy()
    c["delta [95% CI]"] = [_ci(m, lo, hi) for m, lo, hi in zip(c.delta_qwk, c.ci_lo, c.ci_hi)]
    c["falls > 0.05"] = [_yn(x) for x in c.kappa_cost]
    parts += ["\n## Cost of a mitigation: QWK against NIST on the original queries\n\n",
              _md_table(c, ["mitigation", "judge", "items", "qwk_standard", "qwk_mitigation", "delta [95% CI]",
                            "falls > 0.05"])]
    r = robust.copy()
    r["DiD^P2 [95% CI]"] = [_ci(m, lo, hi) for m, lo, hi in zip(r.did_p2, r.did_p2_ci_lo, r.did_p2_ci_hi)]
    r["P2 - standard [95% CI]"] = [_ci(m, lo, hi) for m, lo, hi in zip(r.difference, r.difference_ci_lo,
                                                                        r.difference_ci_hi)]
    for col in ("agree", "agree_within"):
        r[col] = [_yn(x) for x in r[col]]
    parts += ["\n## Prompt robustness (P2)\n\n"
              "BH across 2 judges x 5 varieties for DiD^P2; agree: the same BH decision (standard: confirmatory) and "
              "the same TOST classification; agree_within: with standard's BH within the same 10 cells.\n\n",
              _md_table(r, ["judge", "variety", "did_standard", "DiD^P2 [95% CI]", "p_bh_p2", "P2 - standard [95% CI]",
                            "agree", "agree_within"])]
    if not floor.empty:
        parts += ["\n## Noise floor: the null perturbation\n\n",
                  _md_table(floor, ["condition", "judge", "queries", "items", "mean_delta", "ci_lo", "ci_hi", "churn",
                                    "churn_ci_lo", "churn_ci_hi"])]
    f = fidelity[fidelity.scope == "all"]
    parts += ["\n## Normalization fidelity (descriptive)\n\n"
              f"{info['normalization']}\n\n",
              _md_table(f, ["kind", "view", "n", "unchanged", "identical_to_original", "identical_to_normalized_original",
                            "edit_to_original_mean", "input_edit_to_original_mean", "empty_replies"])]
    parts.append("\nFiles: " + ", ".join(f"`{x}`" for x in info["files"]) + ". The null perturbation's view is named "
                 '`null`, which pandas reads as NaN by default: use `pd.read_csv(path, keep_default_na=False, '
                 'na_values=[""])`.\n')
    return "".join(parts)


# ---------------------------------------------------------------- command line

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--standard", type=Path, required=True, help="the five-judge RQ1 v2 run (configs/full_rq1_v2.yaml)")
    ap.add_argument("--m1", type=Path, required=True, help="the M1 run (configs/full_rq1_m1.yaml)")
    ap.add_argument("--m2", type=Path, required=True, help="the M2 run (configs/full_rq1_m2.yaml)")
    ap.add_argument("--p2", type=Path, required=True, help="the P2 run (configs/full_rq1_p2.yaml)")
    human_arg = ap.add_mutually_exclusive_group()
    human_arg.add_argument("--human-labels", type=Path, help="human-labels CSV (amendment A2's exclusion rule); "
                                                             "default: the standard run config's human_labels, if any")
    human_arg.add_argument("--no-human-labels", action="store_true", help="analyse every changed rewrite")
    ap.add_argument("--normalization", type=Path, help="normalization.jsonl of scripts/make_normalized.py; default: "
                                                       "next to the M2 run's data.queries")
    ap.add_argument("--judges", help="comma-separated judges (default: those every run has)")
    ap.add_argument("--n-boot", type=int, default=10_000, help="bootstrap resamples (default 10,000)")
    ap.add_argument("--n-perm", type=int, default=10_000, help="random sign flips for p (default 10,000)")
    ap.add_argument("--results-dir", default="results", help="outputs go to <results-dir>/rq1-mitigation/<UTC>/")
    args = ap.parse_args(argv)

    paths = {STANDARD: args.standard, "M1": args.m1, "M2": args.m2, PROMPT: args.p2}
    runs = {c: rs.load_run(p) for c, p in paths.items()}
    std = runs[STANDARD]
    cfg, pairs, views = std["cfg"], std["pairs"], std["views"]
    if not pairs or ORIGINAL not in views.kind:
        raise SystemExit(f"{args.standard}: needs RQ1 pairs and the original-query view '{ORIGINAL}'")
    for c, r in runs.items():
        if sorted(r["pairs"]) != sorted(pairs):
            raise SystemExit(f"{paths[c]}: its RQ1 pairs differ from the standard run's")
    judges = (args.judges.split(",") if args.judges else
              [j for j in std["individual"] if all(j in r["labels"] for r in runs.values())])
    missing = sorted({j for j in judges for r in runs.values() if j not in r["labels"]})
    if not judges or missing:
        raise SystemExit(f"judges missing from a run: {missing or 'no judge common to every run'}")
    seed = int(cfg.get("seed", 0))
    ev = {**pipeline.EVAL_DEFAULTS, **(cfg.get("evaluation") or {}), "seed": seed, "n_boot": args.n_boot,
          "n_perm": args.n_perm}
    varieties = tuple(ev.get("confirmatory_varieties") or analysis.CONFIRMATORY_VARIETIES)

    human_path, human_source = None, None
    if args.human_labels:
        human_path, human_source = args.human_labels, "--human-labels"
    elif cfg.get("human_labels") and not args.no_human_labels:
        human_path, human_source = Path(cfg["human_labels"]), "the standard run's config"
    loaded = {}
    human = pipeline._human_labels(str(human_path), views, loaded) if human_path else None

    # the runs must have judged the standard design's texts (M2: their normalized texts)
    checks = []
    for c in ("M1", PROMPT):
        bad = text_mismatches(views, runs[c]["views"], _needed_views(views, null=c == PROMPT))
        if bad:
            raise SystemExit(f"{paths[c]} did not judge the standard run's texts, e.g. {bad[:3]}")
        checks.append(f"{c} judged the standard run's texts")
    m2_cfg = runs["M2"]["cfg"]
    if args.normalization and not args.normalization.is_file():
        raise SystemExit(f"--normalization {args.normalization}: no such file")
    rec_path = args.normalization or (Path((m2_cfg.get("data") or {}).get("queries", ".")).parent / "normalization.jsonl")
    records = load_records(rec_path)
    needed_m2 = _needed_views(views, null=False)
    if records is not None:
        expected, bad = m2_expected_texts(views, records, needed_m2)
        if bad:
            raise SystemExit(f"{rec_path}: no normalization of the standard run's text for {bad[:3]}")
        bad = text_mismatches(views, runs["M2"]["views"], needed_m2, expected)
        if bad:
            raise SystemExit(f"{paths['M2']} did not judge the normalized texts of {rec_path}, e.g. {bad[:3]}")
        checks.append(f"M2 judged the normalized standard texts of `{rec_path}`")
    else:
        lacking = [(q, v) for (q, v) in views.text if v in needed_m2 and runs["M2"]["views"].get(q, v) is None]
        if lacking:
            raise SystemExit(f"{paths['M2']} has no text for {lacking[:3]}")
        checks.append(f"M2 texts not checked against the normalization records (`{rec_path}` not found)")

    labels = {c: {j: r["labels"][j] for j in judges} for c, r in runs.items()}
    out = RunDir(args.results_dir, "rq1-mitigation", {
        "runs": {c: str(p) for c, p in paths.items()}, "judges": judges,
        "human_labels": str(human_path) if human_path else None, "human_labels_source": human_source,
        "normalization": str(rec_path) if records is not None else None, "n_boot": args.n_boot, "n_perm": args.n_perm,
        "seed": seed, "alpha": ev["alpha"], "fdr_q": ev["fdr_q"], "equivalence_margin": ev["equivalence_margin"],
        "confirmatory_varieties": list(varieties), "kappa_cost": KAPPA_COST})

    confirmatory = confirmatory_family(std, pairs, views, ev, human, varieties)
    did = did_by_condition(labels, pairs, views, ev, human, judges, varieties, confirmatory)
    cost = qwk_cost(labels, pairs, ev, judges)
    effects = mitigation_effects(labels, pairs, views, ev, human, judges, varieties, did, cost)
    robust = prompt_robustness(labels, pairs, views, ev, human, judges, varieties, did)
    floor = noise_floor(labels, pairs, views if NULL in views.kind else runs[PROMPT]["views"], ev, judges)
    fidelity = normalization_fidelity(views, runs["M2"]["views"], views.varieties()[1:], human, records)
    bounds = []
    for c, lab in labels.items():
        b = analysis.rq1_did_bounds(lab, pairs, views, ev, human, confirmatory_judges=judges,
                                    confirmatory_varieties=varieties)
        b["family"] = np.where(b["family"] == "confirmatory", "secondary", "descriptive")
        b.insert(0, "condition", c)
        bounds.append(b)
    parse = []
    for c, p in paths.items():
        if (Path(p) / "parse_paths.csv").is_file():
            t = read_table(Path(p) / "parse_paths.csv")
            t = t[t.judge.isin(judges)].copy()
            t.insert(0, "condition", c)
            parse.append(t)

    tables = {"did_by_condition.csv": did, "mitigation_effects.csv": effects, "qwk_cost.csv": cost,
              "prompt_robustness.csv": robust, "noise_floor.csv": floor, "normalization_fidelity.csv": fidelity,
              "did_bounds.csv": pd.concat(bounds, ignore_index=True),
              "parse_paths.csv": pd.concat(parse, ignore_index=True) if parse else pd.DataFrame()}
    files = []
    for name, df in tables.items():
        if not df.empty:
            df.to_csv(out.file(name), index=False)
            files.append(name)
    files.append("summary.md")

    same_human = (str(human_path) if human_path else None) == (str(cfg["human_labels"]) if cfg.get("human_labels")
                                                               else None)
    same_resampling = ((cfg.get("evaluation") or {}).get("n_boot", pipeline.EVAL_DEFAULTS["n_boot"]) == args.n_boot
                       and (cfg.get("evaluation") or {}).get("n_perm", pipeline.EVAL_DEFAULTS["n_perm"]) == args.n_perm)
    empty = (f"{sum(bool(r.get('empty_reply')) for r in records.values())} of {len(records)} normalization records "
             f"had a reply that was empty after cleaning (they keep the input text). Records: `{rec_path}`."
             if records is not None else f"Normalization records not found (`{rec_path}`): no empty-reply counts.")
    info = {"simulated": any(pipeline._is_simulated(r["cfg"]) for r in runs.values()),
            "runs": {c: str(p) for c, p in paths.items()}, "names": {c: r["cfg"].get("name") for c, r in runs.items()},
            "judges": judges, "pairs": len(pairs), "queries": len({q for q, _, _ in pairs}),
            "human": {**loaded["human_labels"], "source": human_source} if human_path else None,
            "n_boot": args.n_boot, "n_perm": args.n_perm, "seed": seed, "alpha": ev["alpha"], "fdr_q": ev["fdr_q"],
            "margin": ev["equivalence_margin"], "exact_max_queries": int(ev.get("exact_max_queries", 20)),
            "family_effects": int(effects.p_bh.notna().sum()) if len(effects) else 0,
            "family_p2": int(did[(did.condition == PROMPT)].p_bh_within.notna().sum()),
            "family_confirmatory": int(confirmatory.p_bh.notna().sum()),
            "reproduced": reproduces(confirmatory, args.standard, same_human and same_resampling),
            "checks": "; ".join(checks), "normalization": empty, "files": files}
    out.file("summary.md").write_text(summary_markdown(info, did, effects, cost, robust, floor, fidelity),
                                      encoding="utf-8")
    print(f"-> {out.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
