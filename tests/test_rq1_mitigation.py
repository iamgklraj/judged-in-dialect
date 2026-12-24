"""Offline checks of scripts/rq1_mitigation.py, the section 2 analyses of analysis plan amendment 2
(mitigations M1 and M2, prompt P2): known effects on a hand-made design, the M2 inclusion rule, the
BH families, the reduces / removes classification, normalization fidelity, and the command line on
MockLLM pipeline runs of the four configs. No model calls."""

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml
from researchkit import Completion, MockLLM, stats

from p01_dialect_llm_judges import analysis, cli, controls, data, dialects, judge, synthetic
from p01_dialect_llm_judges.dialects import VariantRecord

PROJECT = Path(__file__).resolve().parents[1]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rm = _load("rq1_mitigation_script", PROJECT / "scripts" / "rq1_mitigation.py")


def _csv(path: Path) -> pd.DataFrame:
    """A CSV as written, keeping the view name "null" (pandas reads it as NaN by default)."""
    return pd.read_csv(path, keep_default_na=False, na_values=[""])


# ---------------------------------------------------------------- a hand-made design with known effects
# 8 queries x 4 passages (NIST grades 1, 2, 1, 2), six varieties that rewrite every query, each with a
# matched control, and the null perturbation. A label is the grade, moved by the variety's rewrite only.

QUERIES = [f"q{i}" for i in range(8)]
VARIETIES = ["aave", "indian", "singapore", "nigerian", "appalachian", "chicano"]
FAMILY = ("aave", "indian", "singapore", "nigerian", "appalachian")
GRADES = (1, 2, 1, 2)
PAIRS = [(q, f"{q}-d{k}", g) for q in QUERIES for k, g in enumerate(GRADES)]
JUDGES = ["j1", "j2"]
EV = {"n_boot": 300, "n_perm": 300, "alpha": 0.05, "fdr_q": 0.05, "equivalence_margin": 0.1, "seed": 0,
      "rel_threshold": 2, "mde_power": 0.8, "exact_max_queries": 20}
P_ALL_SAME = 2 / 2 ** 8          # exact sign-flip p of 8 equal per-query values


def standard_views() -> dialects.Views:
    rec = []
    for i, q in enumerate(QUERIES):
        rec.append(VariantRecord(q, "sae", "reference", f"query {i}"))
        rec += [VariantRecord(q, v, "variety", f"{v} query {i}", changed=True) for v in VARIETIES]
        rec += [VariantRecord(q, f"ctrl:{v}", "control", f"the query {i}", changed=True) for v in VARIETIES]
        rec.append(VariantRecord(q, "null", "control", f"query {i}?", changed=True))
    return dialects.Views(rec)


def lab(shift, offset=None) -> dict:
    """{(qid, docid, view): label}. The original-query label is the grade (+ offset(q, k) on every view);
    the rewrite of variety v moves passage k of query q by shift(v, q, k); controls and null move nothing."""
    out = {}
    for q, d, g in PAIRS:
        k = int(d.rsplit("d", 1)[1])
        base = g + (offset(q, k) if offset else 0)
        out[(q, d, "sae")] = out[(q, d, "null")] = base
        for v in VARIETIES:
            out[(q, d, v)] = base + shift(v, q, k)
            out[(q, d, f"ctrl:{v}")] = base
    return out


def STD(v, q, k):                 # standard: the rewrite costs passages 0 and 1 a grade: DiD = -0.5 everywhere
    return -1 if k in (0, 1) else 0


def GRADE1_UP(q, k):              # every grade-1 passage labelled 2 on every view: QWK on the originals falls
    return 1 if GRADES[k] == 1 else 0


FIRST_HALF = set(QUERIES[:4])


def conditions() -> dict:
    return {
        "standard": {"j1": lab(STD), "j2": lab(STD)},
        # j1: the rewrite moves nothing (removes), except indian, where it raises every label (overshoots);
        # j2: it costs passage 0 only (DiD -0.25: reduces, not removes), and QWK falls (a cost)
        "M1": {"j1": lab(lambda v, q, k: 1 if v == "indian" else 0),
               "j2": lab(lambda v, q, k: -1 if k == 0 else 0, offset=GRADE1_UP)},
        # j1: q4-q7's rewrites normalize to the normalized original (same prompt: shift 0), q0-q3 keep
        # the standard shift; j2: the shift grows (E has DiD^standard's sign). Both lose QWK.
        "M2": {"j1": lab(lambda v, q, k: STD(v, q, k) if q in FIRST_HALF else 0, offset=GRADE1_UP),
               "j2": lab(lambda v, q, k: -1 if k < 3 else 0, offset=GRADE1_UP)},
        # j1 as standard; j2: no shift at all under P2
        "P2": {"j1": lab(STD), "j2": lab(lambda v, q, k: 0)},
    }


def standard_run(labels: dict) -> dict:
    """What rq1_secondary.load_run returns for the standard run: its judges and the rebuilt median."""
    all_labels = {**labels, "ensemble-median": judge.ensemble(labels)}
    return {"labels": all_labels, "individual": list(labels), "ensembles": [{"name": "ensemble-median", "primary": True}]}


def analyse(labels: dict, views=None, human=None):
    views = views or standard_views()
    conf = rm.confirmatory_family(standard_run(labels["standard"]), PAIRS, views, EV, human, FAMILY)
    did = rm.did_by_condition(labels, PAIRS, views, EV, human, JUDGES, FAMILY, conf)
    cost = rm.qwk_cost(labels, PAIRS, EV, JUDGES)
    effects = rm.mitigation_effects(labels, PAIRS, views, EV, human, JUDGES, FAMILY, did, cost)
    robust = rm.prompt_robustness(labels, PAIRS, views, EV, human, JUDGES, FAMILY, did)
    return conf, did, cost, effects, robust


def test_known_did_per_condition_and_the_confirmatory_family():
    conf, did, *_ = analyse(conditions())
    cell = did.set_index(["condition", "judge", "variety"])
    assert list(did.columns) == rm.DID_COLUMNS and len(did) == 4 * 2 * 6
    for j in JUDGES:
        for v in VARIETIES:
            r = cell.loc[("standard", j, v)]
            assert (r.queries, r["items"], r.did, r.ci_lo, r.ci_hi) == (8, 32, -0.5, -0.5, -0.5)
            assert r.p == pytest.approx(P_ALL_SAME) and r.p_method == "exact" and not r.equivalent
    assert cell.loc[("M1", "j1", "aave"), "did"] == 0 and cell.loc[("M1", "j1", "aave"), "equivalent"]
    assert cell.loc[("M1", "j1", "indian"), "did"] == 1.0
    assert cell.loc[("M1", "j2", "aave"), "did"] == -0.25 and not cell.loc[("M1", "j2", "aave"), "equivalent"]
    assert cell.loc[("M2", "j1", "aave"), "did"] == -0.25 and cell.loc[("M2", "j2", "aave"), "did"] == -0.75
    assert cell.loc[("P2", "j2", "aave"), "did"] == 0 and cell.loc[("P2", "j2", "aave"), "p"] == 1.0
    # the standard condition's BH decision is amendment 1's confirmatory family: the judges and their
    # median x 5 varieties (15 here, 30 in the v2 design); Chicano English is descriptive
    fam = conf[conf.family == "confirmatory"]
    assert len(fam) == 3 * 5 and set(fam.judge) == {"j1", "j2", "ensemble-median"}
    std = did[did.condition == "standard"].set_index(["judge", "variety"])
    for (j, v), r in std.iterrows():
        if v == "chicano":
            assert r.family == "descriptive" and np.isnan(r.p_bh_confirmatory) and r.bh_significant_confirmatory is None
        else:
            assert r.p_bh_confirmatory == pytest.approx(conf.set_index(["judge", "variety"]).loc[(j, v), "p_bh"])
            assert r.bh_significant_confirmatory is True
    assert did[did.condition != "standard"].p_bh_confirmatory.isna().all()


def test_known_mitigation_effects_and_their_classification():
    _, did, cost, effects, _ = analyse(conditions())
    assert list(effects.columns) == rm.EFFECT_COLUMNS and len(effects) == 2 * 2 * 6
    e = effects.set_index(["mitigation", "judge", "variety"])
    # M1, j1: the shift is gone. E = 0 - (-0.5) on every query, DiD^M1 equivalent to 0, DiD^standard
    # BH-significant in the confirmatory family: removes.
    r = e.loc[("M1", "j1", "aave")]
    assert (r.effect, r.ci_lo, r.ci_hi, r.did_standard, r.did_mitigation) == (0.5, 0.5, 0.5, -0.5, 0.0)
    assert r.p == pytest.approx(P_ALL_SAME) and r.p_method == "exact" and r.queries == 8
    assert r.p_bh == pytest.approx(P_ALL_SAME * 20 / 15)        # 15 of the 20 contrasts share that p
    assert (r.rejects, r.sign_opposite, r.reduces, r.did_mitigation_equivalent, r.did_standard_bh_significant,
            r.removes, r.kappa_cost, r.overshoots, r.conclusion) == (True, True, True, True, True, True, False,
                                                                      False, "removes")
    r = e.loc[("M1", "j1", "indian")]                            # overshoots: DiD^M1 = +1 against -0.5
    assert r.effect == 1.5 and r.reduces and not r.removes and r.overshoots and r.conclusion == "reduces"
    r = e.loc[("M1", "j1", "chicano")]                           # descriptive: tested, not classified
    assert r.family == "descriptive" and np.isnan(r.p_bh) and r.p == pytest.approx(P_ALL_SAME)
    assert r.reduces is None and r.removes is None and r.conclusion == "descriptive"
    for v in FAMILY:                                             # M1, j2: smaller shift, and QWK fell by 1
        r = e.loc[("M1", "j2", v)]
        assert r.effect == 0.25 and r.reduces and not r.removes and r.kappa_cost
        assert r.conclusion == "reduces at a cost in agreement"
        r = e.loc[("M2", "j1", v)]                               # half the queries: not significant
        assert r.effect == 0.25 and r.p == pytest.approx(0.125) and not r.rejects and r.conclusion == "no reduction"
        r = e.loc[("M2", "j2", v)]                               # significant, but the shift grew
        assert r.effect == -0.25 and r.rejects and not r.sign_opposite and r.conclusion == "no reduction"
    c = cost.set_index(["mitigation", "judge"])
    assert list(cost.columns) == rm.COST_COLUMNS
    assert c.loc[("M1", "j1"), "delta_qwk"] == 0 and not c.loc[("M1", "j1"), "kappa_cost"]
    assert c.loc[("M1", "j2"), "qwk_standard"] == 1 and c.loc[("M1", "j2"), "qwk_mitigation"] == pytest.approx(0)
    assert c.loc[("M1", "j2"), "delta_qwk"] == pytest.approx(-1) and c.loc[("M1", "j2"), "kappa_cost"]
    assert c.loc[("M1", "j2"), ["ci_lo", "ci_hi"]].tolist() == pytest.approx([-1, -1])
    assert (c["items"] == 32).all() and (c.queries == 8).all()


def test_removes_needs_the_confirmatory_significance_and_reduces_the_bh_decision():
    labels = conditions()
    conf, did, cost, *_ = analyse(labels)
    views = standard_views()
    # DiD^standard not BH-significant in the confirmatory analysis: M1 still reduces, but does not remove
    changed = did.copy()
    at = (changed.condition == "standard") & (changed.judge == "j1") & (changed.variety == "aave")
    changed.loc[at, "bh_significant_confirmatory"] = False
    e = rm.mitigation_effects(labels, PAIRS, views, EV, None, JUDGES, FAMILY, changed, cost)
    r = e.set_index(["mitigation", "judge", "variety"]).loc[("M1", "j1", "aave")]
    assert r.reduces and not r.removes and r.conclusion == "reduces"
    # with the cost threshold crossed for M1, j1, a removal is reported at a cost in agreement as well
    cost2 = cost.copy()
    cost2.loc[(cost2.mitigation == "M1") & (cost2.judge == "j1"), "kappa_cost"] = True
    e = rm.mitigation_effects(labels, PAIRS, views, EV, None, JUDGES, FAMILY, did, cost2).set_index(
        ["mitigation", "judge", "variety"])
    assert e.loc[("M1", "j1", "aave"), "conclusion"] == "removes at a cost in agreement"
    # QWK falling by exactly 0.05 is not "more than 0.05"
    assert rm.KAPPA_COST == 0.05


def test_known_prompt_robustness_and_noise_floor():
    labels = conditions()
    _, did, _, _, robust = analyse(labels)
    assert list(robust.columns) == rm.ROBUST_COLUMNS
    r = robust.set_index(["judge", "variety"])
    a = r.loc[("j1", "aave")]                       # P2 = standard for j1: the same conclusions
    assert (a.did_p2, a.difference, a.difference_ci_lo, a.difference_ci_hi) == (-0.5, 0, 0, 0)
    assert a.p_bh_p2 == pytest.approx(P_ALL_SAME * 10 / 5)        # BH across 10: five p's tie at the top
    assert (a.bh_significant_p2, a.equivalent_p2, a.bh_significant_standard, a.equivalent_standard, a.agree) == (
        True, False, True, False, True)
    b = r.loc[("j2", "aave")]                       # P2 removes j2's shift: the conclusions differ
    assert (b.did_p2, b.difference, b.p_p2, b.bh_significant_p2, b.equivalent_p2, b.agree) == (
        0, 0.5, 1.0, False, True, False)
    assert b.agree_within is False and r.loc[("j2", "chicano"), "agree"] is None
    p2 = did[(did.condition == "P2") & (did.family == "secondary")]
    assert len(p2) == 10 and np.allclose(p2.p_bh_within, stats.bh_fdr(p2.p.values)[1])
    floor = rm.noise_floor(labels, PAIRS, standard_views(), EV, JUDGES)
    assert list(floor.condition) == ["P2", "P2", "standard", "standard"]
    assert (floor["items"] == 32).all() and (floor.mean_delta == 0).all() and (floor.churn == 0).all()
    assert set(floor.view) == {"null"}


def test_m2_items_come_from_the_standard_design_not_the_normalized_texts():
    """Under M2, q4-q7's rewrites were normalized to the normalized original, so the M2 run judged the
    same prompt twice and the labels agree: those items have a shift of 0. They stay in the analysis,
    which takes its items from the standard run, so DiD^M2 = (4 x -0.5 + 4 x 0) / 8 = -0.25 on all 32
    items. Items defined by the normalized texts would drop them and give -0.5 on 16."""
    labels = conditions()
    views = standard_views()
    m2_records = []
    for i, q in enumerate(QUERIES):
        m2_records.append(VariantRecord(q, "sae", "reference", f"Query {i}?"))
        for v in VARIETIES:
            text = f"Query {i}?" if q not in FIRST_HALF else f"{v} query {i}, normalized"
            m2_records.append(VariantRecord(q, v, "variety", text, changed=not dialects._same(text, f"Query {i}?")))
            m2_records.append(VariantRecord(q, f"ctrl:{v}", "control", f"The query {i}?", changed=True))
    m2_views = dialects.Views(m2_records)
    m2 = labels["M2"]["j1"]
    for q, d, _ in PAIRS:                            # identical normalized texts: the same label
        for v in VARIETIES:
            if m2_views.get(q, v) == m2_views.get(q, "sae"):
                assert m2[(q, d, v)] == m2[(q, d, "sae")]
    _, did, _, effects, _ = analyse(labels, views)
    r = did.set_index(["condition", "judge", "variety"]).loc[("M2", "j1", "aave")]
    assert (r.queries, r["items"], r.did, r.items_missing_label) == (8, 32, -0.25, 0)
    e = effects.set_index(["mitigation", "judge", "variety"]).loc[("M2", "j1", "aave")]
    assert (e.queries, e.items_mitigation, e.items_standard, e.effect) == (8, 32, 32, 0.25)
    wrong = analysis.rq1_did({"j1": m2}, PAIRS, m2_views, EV).set_index("variety").loc["aave"]
    assert (wrong.queries, wrong["items"], wrong.did) == (4, 16, -0.5)    # what the rule prevents


def test_bh_families_are_the_20_mitigation_and_10_p2_contrasts():
    # E: random labels, so the 20 p-values differ; BH runs across all 20, not per mitigation
    rng = np.random.default_rng(7)
    keys = list(lab(STD))
    labels = {c: {j: {k: int(rng.integers(0, 4)) for k in keys} for j in JUDGES} for c in rm.CONDITIONS}
    _, did, _, effects, _ = analyse(labels)
    fam = effects[effects.family == "secondary"]
    assert len(effects) == 24 and len(fam) == 2 * 2 * 5 and set(fam.variety) == set(FAMILY)
    assert fam.p.notna().all() and np.allclose(fam.p_bh, stats.bh_fdr(fam.p.values)[1])
    assert effects[effects.variety == "chicano"].p_bh.isna().all()
    m1 = fam[fam.mitigation == "M1"]
    assert not np.allclose(m1.p_bh, stats.bh_fdr(m1.p.values)[1])                # not two families of 10
    assert not np.allclose(fam.p_bh, stats.bh_fdr(effects.p.values)[1][effects.family == "secondary"])  # nor 24

    # DiD^P2: j1's shift reaches 8, 7, 6, 5 and 4 of the 8 queries in the five varieties (exact p 2, 4, 8, 16
    # and 32 / 256), j2 has none (p = 1). BH across those 10 cells, Chicano English left out:
    reach = dict(zip(FAMILY, (8, 7, 6, 5, 4)))
    labels = conditions()
    labels["P2"] = {"j1": lab(lambda v, q, k: STD(v, q, k) if int(q[1:]) < reach.get(v, 8) else 0),
                    "j2": lab(lambda v, q, k: 0)}
    _, did, _, _, robust = analyse(labels)
    p2 = did[(did.condition == "P2") & (did.family == "secondary")].set_index(["judge", "variety"])
    assert len(p2) == 10
    assert p2.loc["j1", "p"].tolist() == pytest.approx([2 / 256, 4 / 256, 8 / 256, 16 / 256, 32 / 256])
    assert p2.loc["j1", "p_bh_within"].tolist() == pytest.approx([0.078125, 0.078125, 0.3125 / 3, 0.15625, 0.25])
    assert (p2.loc["j2", "p_bh_within"] == 1).all()
    assert not np.allclose(p2.loc["j1", "p_bh_within"], stats.bh_fdr(p2.loc["j1", "p"].values)[1])   # not per judge
    r = robust.set_index(["judge", "variety"])
    assert r.p_bh_p2.dropna().tolist() == pytest.approx(p2.p_bh_within.tolist())
    assert np.isnan(r.loc[("j1", "chicano"), "p_bh_p2"]) and r.loc[("j1", "chicano"), "family"] == "descriptive"
    assert not r.loc[("j1", "aave"), "bh_significant_p2"]          # 0.078 > 0.05 after BH across 10


def test_paired_difference_uses_the_bootstrap_draws_of_rq1_did():
    """Against a condition with no shift, E's paired CI and sign-flip p are rq1_did's CI and p of the
    other condition: the same query resamples (researchkit's bootstrap_ci draws) and the same test."""
    rng = np.random.default_rng(11)
    noisy = {k: int(rng.integers(0, 4)) for k in lab(STD)}
    views = standard_views()
    did = analysis.rq1_did({"j": noisy}, PAIRS, views, EV).set_index("variety").loc["aave"]
    qs, values = rm.cell_did(noisy, PAIRS, set(QUERIES), "aave")
    res = rm.paired_did_difference((qs, values), (qs, np.zeros(len(values))), EV)
    assert (res["difference"], res["ci_lo"], res["ci_hi"], res["p"]) == pytest.approx(
        (did.did, did.ci_lo, did.ci_hi, did.p))
    assert res["p_method"] == did.p_method == "exact" and res["queries"] == did.queries
    one = rm.paired_did_difference((qs[:4], values[:4]), (qs[:4], values[:4]), EV)
    assert one["queries"] == 1 and np.isnan(one["ci_lo"]) and np.isnan(one["p"])     # one query: no inference


def test_normalization_fidelity():
    views = standard_views()
    m2 = []
    for i, q in enumerate(QUERIES):
        m2.append(VariantRecord(q, "sae", "reference", f"Query {i}" if i else "query zero"))   # q0's changed
        for v in VARIETIES:
            m2.append(VariantRecord(q, v, "variety", f"query {i}" if i < 2 else f"{v} query {i}"))
            m2.append(VariantRecord(q, f"ctrl:{v}", "control", f"the query {i}"))
    records = {("q1", "aave"): {"empty_reply": True}, ("q3", "ctrl:aave"): {"empty_reply": True}}
    human = {(q, x): True for q in QUERIES for v in VARIETIES for x in (v, f"ctrl:{v}")}
    human[("q1", "aave")] = False                     # q1 is not analysed for aave
    f = rm.normalization_fidelity(views, dialects.Views(m2), VARIETIES, human, records)
    assert list(f.columns) == rm.FIDELITY_COLUMNS
    t = f.set_index(["kind", "view", "scope"])
    o = t.loc[("original", "sae", "all")]
    assert (o.n, o.unchanged, o.identical_to_original, o.empty_replies) == (8, 7 / 8, 7 / 8, 0)
    assert o.edit_to_original_mean == pytest.approx(1 / 8) and np.isnan(o.identical_to_normalized_original)
    a = t.loc[("variety", "aave", "all")]             # q0, q1 normalized to the original's tokens
    assert (a.n, a.unchanged, a.identical_to_original, a.empty_replies) == (8, 6 / 8, 2 / 8, 1)
    assert a.identical_to_normalized_original == pytest.approx(1 / 8)      # q0's normalized original differs
    assert a.edit_to_original_mean == pytest.approx(6 / 8) and a.input_edit_to_original_mean == 1
    assert t.loc[("variety", "aave", "analysed"), "n"] == 7
    assert t.loc[("variety", "pooled", "all"), "n"] == 48
    c = t.loc[("control", "ctrl:aave", "all")]
    assert (c.n, c.unchanged, c.identical_to_original, c.empty_replies) == (8, 1.0, 0.0, 1)
    assert np.isnan(rm.normalization_fidelity(views, dialects.Views(m2), VARIETIES, None, None)
                    .set_index(["kind", "view", "scope"]).loc[("variety", "aave", "all"), "empty_replies"])


# ---------------------------------------------------------------- the command line on MockLLM runs

def _plans():
    return _load("test_plans_fixture", PROJECT / "tests" / "test_plans.py")       # read-only use of its rules


MOCK = {"llama3.1-8b": 0, "gemma3-12b": 1, "phi4-14b": 2, "qwen2.5-14b": 3, "gpt-oss-20b": 4}
N_BOOT = 60


def write_study(d: Path) -> Path:
    """A files-based synthetic collection with the v2 design's inputs: queries, qrels, passages, the six
    varieties and the ablations (rule-based stand-ins), the matched controls and the null view."""
    plans = _plans()
    v2 = yaml.safe_load((PROJECT / "configs" / "full_rq1_v2.yaml").read_text(encoding="utf-8"))
    coll = synthetic.make_synthetic_collection(12, 10, 0, seed=0)
    d.mkdir(parents=True)
    data.write_tsv_map(d / "queries.tsv", coll.queries)
    data.write_qrels(d / "qrels.txt", coll.qrels)
    data.write_tsv_map(d / "passages.tsv", coll.docs)
    rows, ctrl = [], []
    for spec in v2["varieties"]:
        tr = dialects.RuleTransformer(plans.VARIETY_RULES[spec["name"]])
        for q, t in coll.queries.items():
            text = tr.transform(t).text
            rows.append({"qid": q, "view": spec["view"], "text": text, "features": []})
            if not dialects._same(text, t):
                ctrl.append({"qid": q, "view": f"ctrl:{spec['view']}", "text": f"so {t}", "source": "rule:x"})
    for i, feat in enumerate(v2["ablations"]["features"]):
        tr = dialects.RuleTransformer([dialects.ORDER[i % len(dialects.ORDER)]])
        rows += [{"qid": q, "view": f"feat:{feat}", "text": tr.transform(t).text, "features": [feat]}
                 for q, t in coll.queries.items()]
    ctrl += [controls.null_row(q, t) for q, t in coll.queries.items()]
    (d / "variants_multivalue.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    (d / "controls.jsonl").write_text("".join(json.dumps(r) + "\n" for r in ctrl), encoding="utf-8")
    return d


def run_study_config(name: str, d: Path, tmp: Path, inputs: "Path | None" = None) -> Path:
    """configs/<name> on the files in ``d`` (the M2 config on the normalized files in ``inputs``), with
    mock judges that behave the same in every run (options keyed by the judge's name)."""
    cfg = yaml.safe_load((PROJECT / "configs" / name).read_text(encoding="utf-8"))
    src = inputs or d
    cfg["data"].update(queries=str(src / "queries.tsv"), qrels=str(d / "qrels.txt"), docs=str(d / "passages.tsv"))
    for v in cfg["varieties"]:
        v["path"] = str(src / "variants_multivalue.jsonl")
    if cfg.get("ablations"):
        cfg["ablations"]["path"] = str(d / "variants_multivalue.jsonl")
    cfg["controls"]["path"] = str(src / "controls.jsonl")
    cfg["judges"] = [{"name": j["name"], "spec": "mock",
                      "mock": {"match": "stem" if MOCK[j["name"]] % 2 else "exact", "noise": 0.15, "fail_rate": 0.02,
                               "seed": MOCK[j["name"]]}} for j in cfg["judges"]]
    cfg["judge"].update(prompt_file=str(PROJECT / cfg["judge"]["prompt_file"]), workers=1, progress_every=0)
    cfg["evaluation"].update(n_boot=N_BOOT, n_perm=N_BOOT)
    cfg.update(results_dir=str(tmp / "results"), llm_cache=str(tmp / "cache.sqlite"))
    tmp.mkdir(parents=True, exist_ok=True)
    path = tmp / name
    path.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    assert cli.main(["run", "--config", str(path), "--quiet"]) == 0
    return sorted((tmp / "results" / cfg["name"]).iterdir())[-1]


class Normalizer(MockLLM):
    """Normalizes every second changed rewrite back to its original (in quotes, which the cleaning
    strips), returns one control's reply empty, and leaves every other text alone."""

    def __init__(self, back: dict, empty: str):
        super().__init__(model="mock-normalizer")
        self.back, self.empty = back, empty

    def complete(self, messages, **kw):
        self.calls.append(messages)
        query = messages[-1]["content"].split("\n\nQuery: ", 1)[1]
        text = "" if query == self.empty else f'"{self.back[query]}"' if query in self.back else query
        return [Completion(text=text, model=self.model, stop_reason="stop")]


def test_cli_on_mock_runs_of_the_four_configs(tmp_path):
    d = write_study(tmp_path / "dl")
    queries = data.read_tsv_map(d / "queries.tsv")
    variants = [json.loads(line) for line in (d / "variants_multivalue.jsonl").read_text().splitlines()]
    changed = [r for r in variants if not r["view"].startswith("feat:") and not dialects._same(r["text"],
                                                                                                queries[r["qid"]])]
    back = {r["text"]: queries[r["qid"]] for r in changed[::2]}
    ctrl_text = next(json.loads(line)["text"] for line in (d / "controls.jsonl").read_text().splitlines())
    mn = _load("make_normalized_script", PROJECT / "scripts" / "make_normalized.py")
    mn.make_normalized(d, Normalizer(back, empty=ctrl_text), log=lambda *_: None)

    runs = {"standard": run_study_config("full_rq1_v2.yaml", d, tmp_path / "v2"),
            "M1": run_study_config("full_rq1_m1.yaml", d, tmp_path / "m1"),
            "M2": run_study_config("full_rq1_m2.yaml", d, tmp_path / "m2", inputs=d / "normalized"),
            "P2": run_study_config("full_rq1_p2.yaml", d, tmp_path / "p2")}
    argv = ["--standard", str(runs["standard"]), "--m1", str(runs["M1"]), "--m2", str(runs["M2"]),
            "--p2", str(runs["P2"]), "--results-dir", str(tmp_path / "out"), "--n-boot", str(N_BOOT),
            "--n-perm", str(N_BOOT)]
    assert rm.main(argv) == 0                        # normalization.jsonl found next to the M2 run's data.queries
    out = next((tmp_path / "out" / "rq1-mitigation").iterdir())
    for f in ("did_by_condition.csv", "mitigation_effects.csv", "qwk_cost.csv", "prompt_robustness.csv",
              "noise_floor.csv", "normalization_fidelity.csv", "did_bounds.csv", "parse_paths.csv", "summary.md",
              "config.yaml", "meta.json"):
        assert (out / f).is_file(), f
    did, effects = _csv(out / "did_by_condition.csv"), _csv(out / "mitigation_effects.csv")
    robust, floor = _csv(out / "prompt_robustness.csv"), _csv(out / "noise_floor.csv")
    judges = ["phi4-14b", "qwen2.5-14b"]
    assert list(dict.fromkeys(did.judge)) == judges and set(did.condition) == set(rm.CONDITIONS)

    # the standard condition is the v2 run's confirmatory table for these two judges, and the script's
    # recomputed 30-contrast family reproduces that table exactly
    v2 = _csv(runs["standard"] / "rq1_did.csv")
    assert (v2.family == "confirmatory").sum() == 30
    m = did[did.condition == "standard"].merge(v2, on=["judge", "variety"], suffixes=("", "_v2"))
    assert len(m) == 12
    for col in ("queries", "items", "did", "ci_lo", "ci_hi", "p", "p_tost", "mde"):
        assert np.allclose(m[col], m[f"{col}_v2"], equal_nan=True), col
    assert np.allclose(m.p_bh_confirmatory, m.p_bh, equal_nan=True)            # v2's p_bh: its 30-contrast BH
    text = (out / "summary.md").read_text()
    assert "reproduced exactly" in text and "Simulated runs" in text

    # the mock judges ignore the prompt, so M1 and P2 change no label: E = 0, and the conclusions agree
    m1 = effects[effects.mitigation == "M1"]
    assert (m1.effect == 0).all() and (m1.ci_lo == 0).all() and (m1.ci_hi == 0).all() and (m1.p == 1).all()
    assert set(m1.conclusion) == {"no reduction", "descriptive"}
    assert (robust.difference == 0).all() and robust[robust.family == "secondary"].agree.all()
    # M2: nothing is dropped, though half the changed rewrites were normalized to the normalized original
    m2 = effects[effects.mitigation == "M2"]
    assert (m2.items_mitigation == m2.items_standard).all() and (m2.queries_unpaired == 0).all()
    own = _csv(runs["M2"] / "rq1_did.csv")             # the M2 run's own table uses the normalized texts' flags
    merged = did[did.condition == "M2"].merge(own, on=["judge", "variety"], suffixes=("", "_own"))
    assert (merged.queries >= merged.queries_own).all() and (merged.queries > merged.queries_own).any()
    assert (m2.effect != 0).any()

    assert set(floor.condition) == {"P2", "standard"} and set(floor.view) == {"null"} and len(floor) == 4
    null = _csv(runs["P2"] / "rq1_null.csv").set_index("judge")
    p2_floor = floor[floor.condition == "P2"].set_index("judge")
    assert np.allclose(p2_floor.loc[judges, "mean_delta"], null.loc[judges, "mean_delta"])
    fid = _csv(out / "normalization_fidelity.csv").set_index(["kind", "view", "scope"])
    assert fid.loc[("original", "sae", "all"), "unchanged"] == 1.0
    assert 0 < fid.loc[("variety", "pooled", "all"), "identical_to_normalized_original"] < 1
    ctrl_rows = [json.loads(line) for line in (d / "controls.jsonl").read_text().splitlines()]
    same_text = sum(r["text"] == ctrl_text and r["view"].startswith("ctrl:") for r in ctrl_rows)
    assert same_text > 1 and fid.loc[("control", "pooled", "all"), "empty_replies"] == same_text   # one per row
    cost = _csv(out / "qwk_cost.csv").set_index(["mitigation", "judge"])
    assert (cost.loc["M1", "delta_qwk"] == 0).all() and cost.loc["M2", "items"].gt(0).all()
    bounds = _csv(out / "did_bounds.csv")
    assert set(bounds.imputation) == set(analysis.IMPUTATIONS) and set(bounds.condition) == set(rm.CONDITIONS)

    # a run that judged other texts is refused (here: the M2 run given as M1)
    with pytest.raises(SystemExit, match="did not judge the standard run's texts"):
        rm.main(argv[:2] + ["--m1", str(runs["M2"])] + argv[4:])
