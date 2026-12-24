"""Offline tests of the amendment-1 additions: standard-English controls, the null perturbation,
control matching, the difference-in-differences analysis, the median of five judges, the
meaning-check sheets, and the pipeline's control views (MockLLM and synthetic data only)."""

import csv
import importlib.util
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml
from researchkit import MockLLM, stats

from p01_dialect_llm_judges import analysis, cli, dialects, judge, pipeline, synthetic
from p01_dialect_llm_judges import controls as C
from p01_dialect_llm_judges.controls import Candidate
from collections import Counter

PROJECT = Path(__file__).resolve().parents[1]


def _script(name: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- rule-based rewordings


@pytest.mark.parametrize("rule, query, expected", [
    ("contraction", "what is famvir prescribed for", ["what's famvir prescribed for"]),
    ("contraction", "who is rep scalise?", ["who's rep scalise?"]),
    ("contraction", "how is the weather in jamaica", ["how's the weather in jamaica"]),
    ("expand_contraction", "what's the un fao", ["what is the un fao"]),
    ("how_to", "how to find the midsegment of a trapezoid", ["how do you find the midsegment of a trapezoid"]),
    ("how_to", "how do you remove a wisdom tooth", ["how to remove a wisdom tooth"]),
    ("definition", "lps laws definition", ["definition of lps laws"]),
    ("definition", "define: geon", ["definition of geon"]),
    ("definition", "define visceral?", ["definition of visceral?"]),
    ("definition", "definition of a sigmet", ["sigmet definition"]),
    ("definition", "meaning of shebang", ["shebang meaning"]),
    ("definition", "definition declaratory judgment", ["definition of declaratory judgment"]),
    ("add_the", "cost of interior concrete flooring", ["the cost of interior concrete flooring"]),
    ("add_the", "average salary for dental hygienist in nebraska",
     ["the average salary for dental hygienist in nebraska"]),
    ("add_the", "what is physical description of spruce", ["what is the physical description of spruce"]),
    ("add_the", "what are best foods to lower cholesterol", ["what are the best foods to lower cholesterol"]),
    ("drop_the", "what are the social determinants of health", ["what are social determinants of health"]),
    ("drop_the", "the difference between rn and bsn", ["difference between rn and bsn"]),
    ("synonym", "what type of tissue are bronchioles", ["what kind of tissue are bronchioles"]),
    ("synonym", "what is wifi vs bluetooth", ["what is wifi versus bluetooth"]),
    ("synonym", "when did rock n roll begin?", ["when did rock n roll start?"]),
    ("swap_between", "difference between a mcdouble and a double cheeseburger",
     ["difference between a double cheeseburger and a mcdouble"]),
    ("causes", "right pelvic pain causes", ["causes of right pelvic pain"]),
    ("causes", "causes of military suicide", ["what causes military suicide"]),
    ("cost_of", "cost of interior concrete flooring", ["how much does interior concrete flooring cost"]),
])
def test_rule_rewordings(rule, query, expected):
    assert dict(C.RULES)[rule](query) == expected


@pytest.mark.parametrize("rule, query", [
    ("contraction", "why is pete rose banned from hall of fame"),      # why's is not standard written English
    ("contraction", "hydrogen is a liquid below what temperature"),    # no wh-word + is
    ("expand_contraction", "what is reba mcentire's net worth"),        # a possessive is not a contraction
    ("how_to", "how often to button quail lay eggs"),                   # not "how to"
    ("definition", "exons definition biology"),                          # "definition" is not final
    ("definition", "anthropological definition of environment"),
    ("add_the", "what is famvir prescribed for"),                         # no of-complement
    ("add_the", "what is the daily life of thai people"),                 # already has an article
    ("add_the", "what is durable medical equipment consist of"),          # NP too long to be sure
    ("drop_the", "what is the daily life of thai people"),               # "the" is not optional here
    ("drop_the", "what are the three percenters?"),
    ("synonym", "how many sons robert kraft has"),
    ("swap_between", "difference between a hotel and motel"),            # only one side has an article
    ("swap_between", "difference between a company's strategy and business model is"),
    ("causes", "can fever cause miscarriage early pregnancy"),
    ("cost_of", "cost of braces"),                                         # plural: "how much does braces cost"
])
def test_rules_do_not_fire_outside_their_safe_contexts(rule, query):
    assert dict(C.RULES)[rule](query) == []


def test_rule_candidates_compose_two_rules_and_keep_case():
    texts = [c.text for c in C.rule_candidates("what is physical description of spruce")]
    assert "what's the physical description of spruce" in texts          # add_the, then contraction
    sources = {c.text: c.source for c in C.rule_candidates("what is physical description of spruce")}
    assert sources["what's the physical description of spruce"] == "rule:add_the+contraction"
    assert C.rule_candidates("Cost of X", compose=False)[0].text == "The cost of X"
    assert C.rule_candidates("What is X vs Y", compose=False)[0].text == "What's X vs Y"


# ---------------------------------------------------------------- null perturbation


@pytest.mark.parametrize("query, expected, rule", [
    ("what is a statutory deed", "what's a statutory deed", "whats"),
    ("What is the un fao", "What's the un fao", "whats"),
    ("define visceral?", "define visceral", "remove_question_mark"),
    ("who is rep scalise ?", "who is rep scalise", "remove_question_mark"),
    ("who is robert gray", "who is robert gray?", "add_question_mark"),
    ("tracheids are part of _____.", "tracheids are part of _____.?", "add_question_mark"),
])
def test_null_perturbation(query, expected, rule):
    assert C.null_perturbation(query) == (expected, rule)
    row = C.null_row("q", query)
    assert row["view"] == "null" and row["text"] == expected and row["source"] == f"null:{rule}"
    assert row["edit_tokens"] >= 1


# ---------------------------------------------------------------- distance and matching


def test_token_edit_distance_and_length_change():
    assert C.tokens("What's  UP?") == ["what's", "up", "?"]
    assert C.edit_distance(["a", "b", "c"], ["a", "c"]) == 1
    assert C.edit_distance(["a", "b"], ["b", "a"]) == 2
    assert C.surface_change("who is robert gray", "who's robert gray") == (2, -1)
    assert C.surface_change("Who is Robert Gray", "who is robert gray") == (0, 0)      # case-insensitive
    assert C.surface_change("who is robert gray", "who robert gray") == (1, -1)


def test_selection_minimizes_edit_then_length_difference():
    original, variety = "cost of interior concrete flooring", "cost interior concretes flooring"   # (2, -1)
    cands = [Candidate("the cost of interior concrete flooring", "rule:add_the"),           # (1, +1): key (1, 2)
             Candidate("price of interior concrete flooring", "paraphrase", "m", 0),        # (1, 0):  key (1, 1)
             Candidate("interior concrete flooring cost", "paraphrase", "m", 1),            # drops "of" too
             Candidate("cost for interior concrete floors", "paraphrase", "m", 3),          # (2, 0):  key (0, 1)
             Candidate("price of concrete flooring", "paraphrase", "m", 5)]                 # (2, -1): key (0, 0)
    fields, counts = C.select_control(original, variety, cands)
    assert fields["text"] == "price of concrete flooring" and fields["seed"] == 5 and fields["model"] == "m"
    assert (fields["edit_tokens"], fields["len_change"]) == (2, -1)
    assert (fields["target_edit_tokens"], fields["target_len_change"]) == (2, -1)
    assert fields["n_candidates"] == 4 and counts == {"feature": 1}
    assert C.select_control(original, variety, cands[:4])[0]["seed"] == 3      # then the length difference


def test_selection_ties_go_to_rules_then_the_lowest_seed():
    original, variety = "who is robert gray", "who-all is robert gray"                        # (1, 0)
    para = [Candidate("which is robert gray", "paraphrase", "m", 3),
            Candidate("who was robert gray", "paraphrase", "m", 1)]
    rule = Candidate("whom is robert gray", "rule:made_up")
    assert C.select_control(original, variety, para)[0]["seed"] == 1                         # lowest seed
    assert C.select_control(original, variety, para + [rule])[0]["source"] == "rule:made_up"  # rule first
    assert C.select_control(original, variety, [rule, Candidate("whom is robert gray", "paraphrase", "m", 0)]
                            )[1] == {"duplicate": 1}                                            # rule kept


def test_selection_exclusions():
    original, variety = "what is the daily life of thai people", "what-all is that daily life of thai persons"
    ablation = "what-all is the daily life of thai people"
    cands = [Candidate("What is the daily life of Thai people", "paraphrase", "m", 0),       # = original
             Candidate(ablation, "paraphrase", "m", 1),                                       # = an ablation
             Candidate("what is the daily life of thai people?", "paraphrase", "m", 2),      # punctuation only
             Candidate("what is daily life like for thai persons", "paraphrase", "m", 3),     # adds "persons"
             Candidate("what is everyday life like for thai people", "paraphrase", "m", 4),   # human: changed
             Candidate("what's the daily life of thai people", "rule:contraction")]           # eligible
    fields, counts = C.select_control(original, variety, cands, forbidden=[variety, ablation],
                                      excluded=["what is everyday life like for thai people"])
    assert fields["text"] == "what's the daily life of thai people" and fields["n_candidates"] == 1
    assert counts == {"identical": 2, "punctuation_only": 1, "feature": 1, "human": 1}
    assert C.select_control(original, variety, cands[:3], forbidden=[ablation])[0] is None


def test_shared_change_is_a_conservative_feature_proxy():
    o = "who is robert gray"
    assert C.shared_change(o, "robert gray", "who robert gray") == "drops 'is'"        # both delete the copula
    assert C.shared_change(o, "who's robert gray", "who robert gray") is None         # a contraction is not deletion
    assert C.shared_change("cost of x", "the cost of x", "the cost of xs") == "adds 'the'"
    assert C.shared_change("how to find x", "how do you find x", "how find x") is None  # replaced, not deleted


def test_control_rows_skip_unchanged_varieties_and_done_views():
    targets = {"aave": "who robert gray", "nigerian": "who is robert gray", "indian": "x"}
    rows, missing = C.control_rows("q1", "who is robert gray", targets, list(targets.values()) + ["who's robert gray"],
                                   [Candidate("who's robert gray", "rule:contraction"),
                                    Candidate("who exactly is robert gray", "paraphrase", "m", 0)], skip={"ctrl:indian"})
    assert [r["view"] for r in rows] == ["ctrl:aave"] and missing == []
    assert rows[0]["text"] == "who exactly is robert gray"      # the rule's text is another view's rewrite
    assert C.control_rows("q1", "who is robert gray", {"aave": "who robert gray"}, ["who robert gray"], [])[1] == ["aave"]
    assert set(rows[0]) >= {"qid", "view", "text", "source", "edit_tokens", "len_change", "target_edit_tokens",
                            "target_len_change", "n_candidates", "model", "seed", "excluded"}


@pytest.mark.parametrize("raw, expected", [
    ("who's robert gray?", "who's robert gray"),
    ("Sure! Here is the reworded query:\n\n\"Who Is Robert Gray\"", "who is robert gray"),
    ("Reworded query: information about robert gray.", "information about robert gray"),
    ("**robert gray biography**\nThis keeps the meaning.", "robert gray biography"),
    ("1. robert gray identity", "robert gray identity"),
])
def test_clean_paraphrase(raw, expected):
    assert C.clean_paraphrase(raw, "who is robert gray") == expected
    assert C.clean_paraphrase("Define visceral", "define visceral?") == "define visceral?"


def test_paraphrase_candidates_use_fixed_settings_and_seeds():
    seen = []

    class Recorder(MockLLM):
        def complete(self, messages, **kw):
            seen.append(kw)
            return super().complete(messages, **kw)

    llm = Recorder(respond=lambda m, i: "robert gray who is he")
    out = C.paraphrase_candidates(llm, "who is robert gray")
    assert [c.seed for c in out] == list(range(8)) and all(c.source == "paraphrase" for c in out)
    assert all(kw["temperature"] == 0.7 and kw["max_tokens"] == 64 for kw in seen)
    assert [kw["seed"] for kw in seen] == list(range(8))
    assert "standard American English" in llm.calls[0][1]["content"] and "who is robert gray" in llm.calls[0][1]["content"]


# ---------------------------------------------------------------- difference in differences


def _did_fixture(n_queries: int = 6, docs: int = 4):
    """SAE, two varieties with matched controls, and a null view. Judge j1: SAE label 2; the aave
    rewrite lowers every label by one; its control lowers the d0 label by one. So the item DiD is
    0 on d0 and -1 elsewhere, except on the last query, whose aave labels do not move."""
    rec = []
    for i in range(n_queries):
        q = f"q{i}"
        rec += [dialects.VariantRecord(q, "sae", "reference", f"query {i}"),
                dialects.VariantRecord(q, "aave", "variety", f"query-all {i}", changed=True),
                dialects.VariantRecord(q, "chicano", "variety", f"like query {i}", changed=True),
                dialects.VariantRecord(q, "ctrl:aave", "control", f"the query {i}", changed=True),
                dialects.VariantRecord(q, "ctrl:chicano", "control", f"a query {i}", changed=True),
                dialects.VariantRecord(q, "null", "control", f"query {i}?", changed=True)]
    views = dialects.Views(rec)
    pairs = [(f"q{i}", f"d{j}", 2) for i in range(n_queries) for j in range(docs)]
    j1 = {}
    for q, d, _ in pairs:
        last = q == f"q{n_queries - 1}"
        j1.update({(q, d, "sae"): 2, (q, d, "aave"): 2 if last else 1, (q, d, "ctrl:aave"): 1 if d == "d0" else 2,
                   (q, d, "chicano"): 2, (q, d, "ctrl:chicano"): 2, (q, d, "null"): 3 if d == "d1" else 2})
    j2 = {k: (v if k[2] != "aave" else 2) for k, v in j1.items()}     # j2: aave moves nothing
    return views, pairs, {"j1": j1, "j2": j2}


EV = {"n_boot": 400, "n_perm": 400, "alpha": 0.05, "fdr_q": 0.05, "equivalence_margin": 0.1, "seed": 0, "rel_threshold": 2}


def test_rq1_did_recovers_a_known_effect_and_applies_the_human_rule():
    views, pairs, labels = _did_fixture()
    labels["ensemble-median"] = judge.ensemble({j: labels[j] for j in ("j1", "j2")})
    labels["ensemble-median4"] = dict(labels["ensemble-median"])
    df = analysis.rq1_did(labels, pairs, views, EV, confirmatory_judges=["j1", "j2", "ensemble-median"],
                          confirmatory_varieties=("aave",)).set_index(["judge", "variety"])
    r = df.loc[("j1", "aave")]
    assert r.queries == 6 and r["items"] == 24 and r.control == "ctrl:aave"
    assert r.did == pytest.approx((5 * -0.75 + 0.25) / 6)                    # 5 queries at -0.75, one at +0.25
    assert r.delta_variety == pytest.approx(-5 / 6) and r.delta_control == pytest.approx(-0.25)
    assert r.ci_lo <= r.did <= r.ci_hi and r.p_method == "exact"
    dq = np.array([-0.75] * 5 + [0.25])
    brute = np.mean([abs(np.mean(np.array(s) * dq)) >= abs(dq.mean()) - 1e-12
                     for s in itertools.product([-1, 1], repeat=6)])
    assert r.p == pytest.approx(brute)
    se = dq.std(ddof=1) / np.sqrt(6)
    assert r.se == pytest.approx(se) and r.mde == pytest.approx(se * 2.8016, rel=1e-3)
    assert r.equivalence_claimable == (r.mde <= 0.1) and not r.equivalent
    # BH only across the confirmatory family: aave x {j1, j2, median}
    fam = df[df.family == "confirmatory"]
    assert set(fam.index) == {("j1", "aave"), ("j2", "aave"), ("ensemble-median", "aave")}
    assert np.allclose(fam.p_bh.values, stats.bh_fdr(fam.p.values)[1])
    assert df.loc[("j1", "chicano"), "family"] == "descriptive" and np.isnan(df.loc[("j1", "chicano"), "p_bh"])
    assert df.loc[("ensemble-median4", "aave"), "family"] == "sensitivity"
    assert np.isnan(df.loc[("ensemble-median4", "aave"), "p_bh"])
    assert df.loc[("j1", "chicano"), "did"] == 0 and df.loc[("j1", "chicano"), "equivalent"]
    # Human rule: only queries whose variety rewrite AND control are labelled same need.
    human = {(f"q{i}", v): True for i in range(6) for v in ("aave", "ctrl:aave")}
    human[("q5", "ctrl:aave")] = False                                  # the control of q5 changed the need
    del human[("q4", "aave")]                                           # unlabelled = not analysed
    h = analysis.rq1_did(labels, pairs, views, EV, human=human, confirmatory_varieties=("aave",))
    h = h.set_index(["judge", "variety"]).loc[("j1", "aave")]
    assert h.queries == 4 and h.did == pytest.approx(-0.75) and h.queries_excluded_human == 2
    assert h.queries_eligible == 6


def test_rq1_did_needs_both_rewrites_changed_and_all_three_labels():
    views, pairs, labels = _did_fixture()
    views.changed.discard(("q0", "ctrl:aave"))                          # control identical to the original
    labels["j1"][("q1", "d2", "aave")] = None                            # unparsed after the retry
    r = analysis.rq1_did(labels, pairs, views, EV).set_index(["judge", "variety"]).loc[("j1", "aave")]
    assert r.queries == 5 and r["items"] == 19 and r.items_missing_label == 1
    b = analysis.rq1_did_bounds(labels, pairs, views, EV).set_index(["judge", "variety", "imputation"])
    assert b.loc[("j1", "aave", "drop"), "items"] == 19
    for imp, fill in (("original", 2), ("zero", 0), ("three", 3)):        # the missing aave label becomes fill
        row = b.loc[("j1", "aave", imp)]
        assert row["items"] == 20 and row.labels_imputed == 1
        others = [(-1.0 if d != "d0" else 0.0) for q in ("q1", "q2", "q3", "q4") for d in ("d0", "d1", "d2", "d3")]
        others = others[:6] + others[7:]                                  # drop (q1, d2), replaced below
        q5 = [1.0, 0.0, 0.0, 0.0]
        expected = np.mean(others + [(fill - 2) - 0.0] + q5)
        assert row.did == pytest.approx(expected)


def test_exact_sign_flip_matches_brute_force_and_is_used_for_few_queries():
    d = np.array([0.5, -0.1, 0.3, 0.2, 0.4])
    brute = np.mean([abs(np.mean(np.array(s) * d)) >= abs(d.mean()) - 1e-12
                     for s in itertools.product([-1, 1], repeat=5)])
    assert analysis.exact_sign_flip(d) == pytest.approx(brute)
    assert analysis.exact_sign_flip(np.zeros(4)) == 1.0
    a, b = np.arange(25.0), np.zeros(25)
    assert analysis._sign_flip(a, b, {**EV, "exact_max_queries": 20})[1] == "monte_carlo"
    assert analysis._sign_flip(a[:20], b[:20], {**EV, "exact_max_queries": 20})[1] == "exact"


def test_rq1_null_reports_shift_and_churn():
    views, pairs, labels = _did_fixture()
    df = analysis.rq1_null(labels, pairs, views, EV).set_index("judge")
    assert df.loc["j1", "items"] == 24 and df.loc["j1", "queries"] == 6
    assert df.loc["j1", "mean_delta"] == pytest.approx(0.25) and df.loc["j1", "churn"] == pytest.approx(0.25)
    assert df.loc["j1", "churn_ci_lo"] == pytest.approx(0.25) and df.loc["j1", "frac_up"] == pytest.approx(0.25)
    assert df.loc["j1", "p_method"] == "exact"


def test_control_views_form_their_own_bh_family_in_the_shift_table():
    views, pairs, labels = _did_fixture()
    no_ctrl = dialects.Views([r for r in (dialects.VariantRecord(q, v, views.kind[v], t, changed=(q, v) in views.changed)
                                          for (q, v), t in views.text.items()) if r.kind != "control"])
    full = analysis.rq1_tables(labels, pairs, views, EV)[1]
    base = analysis.rq1_tables(labels, pairs, no_ctrl, EV)[1]
    key = ["judge", "view"]
    merged = base.merge(full, on=key, suffixes=("_base", "_full"))
    assert np.allclose(merged.p_shift_bh_base, merged.p_shift_bh_full, equal_nan=True)
    assert set(full[full.kind == "control"].view) == {"ctrl:aave", "ctrl:chicano", "null"}


# ---------------------------------------------------------------- median of five judges


def test_median_of_five_and_the_lower_middle_value_on_ties():
    assert judge.combine([3, 0, 2, 1, 2]) == 2                    # the middle of five
    assert judge.combine([0, 0, 3, 3, 3]) == 3
    assert judge.combine([0, 1, 2, 3, None]) == 1                 # four left: the lower middle value
    assert judge.combine([3, 1, None, None, None]) == 1
    five = {f"j{i}": {"x": v, "y": 3} for i, v in enumerate([0, 1, 1, 3, 3])}
    assert judge.ensemble(five) == {"x": 1, "y": 3}


def test_pipeline_ensembles_primary_and_sensitivity():
    labels = {f"j{i}": {"x": v} for i, v in enumerate([0, 1, 2, 3, 3])}
    individual = list(labels)
    primary = pipeline._ensembles([{"method": "median"},
                                   {"method": "median", "name": "ensemble-median4", "judges": ["j0", "j1", "j2", "j3"]}],
                                  labels, individual)
    assert primary == "ensemble-median" and labels["ensemble-median"] == {"x": 2}
    assert labels["ensemble-median4"] == {"x": 1}                 # lower middle of 0, 1, 2, 3
    assert pipeline._ensembles({"method": "median"}, {"a": {"x": 1}, "b": {"x": 2}}, ["a", "b"]) == "ensemble-median"
    with pytest.raises(ValueError):
        pipeline._ensembles([{"method": "median", "judges": ["j0", "nope"]}], dict(labels), individual)


# ---------------------------------------------------------------- make_controls.py and the meaning sheets

QUERIES = {"q1": "who is robert gray", "q2": "cost of interior concrete flooring", "q3": "define visceral?",
           "q4": "what is the daily life of thai people"}
REWRITES = {  # view -> {qid: text}; q3 is unchanged by both varieties
    "aave": {"q1": "who robert gray", "q2": "cost of interior concretes flooring", "q3": "define visceral?",
             "q4": "what-all is that daily life of thai persons"},
    "indian": {"q1": "who-all is robert gray", "q2": "the cost of interior concretes flooring", "q3": "define visceral?",
               "q4": "what-what is that daily life of thai persons"},
    "feat:zero_plural": {q: t for q, t in QUERIES.items()},
}
PARAPHRASES = {"who is robert gray": ["robert gray who is he", "Sure! Here is the reworded query:\n\"who's robert gray\""],
               "cost of interior concrete flooring": ["price of interior concrete flooring",
                                                      "interior concrete flooring price"],
               "what is the daily life of thai people": ["what is daily life like for thai people",
                                                         "what is everyday life for people in thailand"]}


def _write_fixture(d: Path) -> None:
    d.mkdir(parents=True, exist_ok=True)
    (d / "queries.tsv").write_text("".join(f"{q}\t{t}\n" for q, t in QUERIES.items()), encoding="utf-8")
    rows = [{"qid": q, "view": v, "text": t, "features": []} for v, m in REWRITES.items() for q, t in m.items()]
    (d / "variants_multivalue.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def _mock_paraphraser():
    def respond(messages, i):
        query = messages[-1]["content"].split("Query: ", 1)[1].split("\n", 1)[0]
        options = PARAPHRASES.get(query, [query])
        return options[len([m for m in respond.seen if m == query]) % len(options)]
    respond.seen = []

    class Seeded(MockLLM):
        def complete(self, messages, **kw):
            query = messages[-1]["content"].split("Query: ", 1)[1].split("\n", 1)[0]
            text = PARAPHRASES.get(query, [query])[kw["seed"] % 2]
            self.calls.append(messages)
            return [Completion(text=text, model="mock", stop_reason="stop")]

    from researchkit import Completion
    return Seeded()


def test_make_controls_writes_resumes_and_reselects_after_the_human_check(tmp_path):
    mc = _script("make_controls")
    d = tmp_path / "dl"
    _write_fixture(d)
    llm = _mock_paraphraser()
    s = mc.make_controls(d, llm, seeds=range(2), log=lambda *_: None)
    rows = [json.loads(line) for line in (d / "controls.jsonl").read_text().splitlines()]
    by = {(r["qid"], r["view"]): r for r in rows}
    assert {v for _, v in by} == {"ctrl:aave", "ctrl:indian", "null"}
    assert ("q3", "ctrl:aave") not in by and ("q3", "null") in by           # unchanged rewrite: no control
    assert s["new_controls"] == 6 and s["new_null"] == 4 and len(llm.calls) == 3 * 2
    assert by[("q1", "ctrl:aave")]["text"] == "who's robert gray"             # rule wins the tie with seed 1
    assert by[("q1", "ctrl:aave")]["source"] == "rule:contraction"
    assert by[("q2", "ctrl:aave")]["model"] == "ollama:olmo2:7b" or by[("q2", "ctrl:aave")]["source"].startswith("rule")
    for r in rows:
        assert r["text"] not in (QUERIES[r["qid"]], REWRITES["aave"][r["qid"]], REWRITES["indian"][r["qid"]])
    cands = [json.loads(line) for line in (d / "controls_candidates.jsonl").read_text().splitlines()]
    assert {c["qid"] for c in cands} == {"q1", "q2", "q4"} and any(c["raw"] for c in cands)

    again = mc.make_controls(d, llm, seeds=range(2), log=lambda *_: None)      # resumable: nothing to do
    assert again["new_controls"] == 0 and again["new_null"] == 0 and len(llm.calls) == 6
    assert [json.loads(line) for line in (d / "controls.jsonl").read_text().splitlines()] == rows

    bad = by[("q1", "ctrl:aave")]["text"]                                      # the author says: need changed
    labels = tmp_path / "human_labels.csv"
    labels.write_text(f"qid,view,same_need,text\nq1,ctrl:aave,no,{bad}\nq1,aave,yes,who robert gray\n",
                      encoding="utf-8")
    mc.make_controls(d, llm, seeds=range(2), exclude_labels=labels, log=lambda *_: None)
    new = {(r["qid"], r["view"]): r for r in map(json.loads, (d / "controls.jsonl").read_text().splitlines())}
    assert new[("q1", "ctrl:aave")]["text"] != bad and new[("q1", "ctrl:aave")]["excluded"].get("human") == 1
    assert new[("q1", "ctrl:indian")]["text"] != bad                           # excluded for every variety of q1
    assert len(new) == len(by)
    replaced = [json.loads(line) for line in (d / "controls_replaced.jsonl").read_text().splitlines()]
    assert {r["view"] for r in replaced} == {"ctrl:aave", "ctrl:indian"} and all(r["text"] == bad for r in replaced)


def test_meaning_sheet_round_trip(tmp_path):
    mc, ms = _script("make_controls"), _script("make_meaning_sheet")
    d = tmp_path / "dl"
    _write_fixture(d)
    mc.make_controls(d, _mock_paraphraser(), seeds=range(2), log=lambda *_: None)
    summary = ms.make_sheets(d, n_volunteer=4, log=lambda *_: None)
    out = d / "meaning_check"
    with (out / "meaning_check.csv").open(encoding="utf-8") as f:
        sheet = list(csv.DictReader(f))
    key = json.loads((out / "meaning_check_key.json").read_text())
    assert list(sheet[0]) == ["item", "original_query", "rewritten_query", "same_need", "notes"]
    assert summary["variety"] == 6 and summary["control"] == 6 and len(sheet) == 12   # null rows are not shown
    assert [int(r["item"]) for r in sheet] == list(range(1, 13)) == [k["item"] for k in key]
    assert {k["kind"] for k in key} == {"variety", "control"} and all("view" not in r for r in sheet)
    assert all(r["rewritten_query"] == k["text"] for r, k in zip(sheet, key))
    with (out / "volunteer_4.csv").open(encoding="utf-8") as f:
        vol = list(csv.DictReader(f))
    vkey = json.loads((out / "volunteer_key.json").read_text())
    assert len(vol) == 4 and Counter(k["kind"] for k in vkey) == {"variety": 2, "control": 2}   # proportional
    assert all(sheet[k["main_item"] - 1]["rewritten_query"] == k["text"] for k in vkey)
    readme = (out / "README.md").read_text()
    assert "about the information need, not about grammar or dialect" in readme and "sparingly" in readme

    for r, k in zip(sheet, key):                         # the author labels; one control changed the need
        r["same_need"] = "no" if (k["qid"], k["view"]) == ("q4", "ctrl:aave") else "Yes"
    sheet[0]["same_need"], sheet[0]["notes"] = "unsure", "typo?"
    with (out / "meaning_check.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(sheet[0]))
        w.writeheader()
        w.writerows(sheet)
    with pytest.raises(SystemExit):                      # a labelled sheet is never overwritten
        ms.make_sheets(d, n_volunteer=4, log=lambda *_: None)
    path = ms.load_labels([out / "meaning_check.csv"], log=lambda *_: None)
    assert path == out / "human_labels.csv"
    loaded = {(r["qid"], r["view"]): r for r in csv.DictReader(path.open(encoding="utf-8"))}
    assert len(loaded) == 12 and loaded[("q4", "ctrl:aave")]["same_need"] == "no"
    first = (key[0]["qid"], key[0]["view"])
    assert loaded[first]["same_need"] == "unsure" and loaded[first]["notes"] == "typo?"
    assert all(r["rater"] == "author" for r in loaded.values())

    # The pipeline reads the labels: yes -> True, no -> False, unsure/blank left out, stale texts ignored.
    recs = [dialects.VariantRecord(q, "sae", "reference", t) for q, t in QUERIES.items()]
    recs += [dialects.VariantRecord(k["qid"], k["view"], k["kind"], k["text"], changed=True) for k in key]
    recs[-1].text = "a different text now"
    summ = {}
    human = pipeline._human_labels(str(path), dialects.Views(recs), summ)
    assert human[("q4", "ctrl:aave")] is False and first not in human
    assert summ["human_labels"]["stale_ignored"] == 1 and len(human) == 10

    # Round 2: re-chosen controls only.
    rows = [json.loads(line) for line in (d / "controls.jsonl").read_text().splitlines()]
    for r in rows:
        if (r["qid"], r["view"]) == ("q4", "ctrl:aave"):
            r["text"] = "how do thai people live day to day"
    (d / "controls.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    s2 = ms.make_sheets(d, n_volunteer=0, name="meaning_check_round2", skip_labelled=path, log=lambda *_: None)
    assert s2["items"] == 1 and s2["control"] == 1                          # "unsure" counts as labelled
    vol_path = ms.load_labels([out / "volunteer_4.csv"], log=lambda *_: None)
    assert vol_path.name == "volunteer_labels.csv"


def test_meaning_sheet_loader_rejects_edited_rows_and_bad_labels(tmp_path):
    mc, ms = _script("make_controls"), _script("make_meaning_sheet")
    d = tmp_path / "dl"
    _write_fixture(d)
    mc.make_controls(d, None, log=lambda *_: None)                          # rule-based candidates only
    ms.make_sheets(d, n_volunteer=0, log=lambda *_: None)
    sheet = d / "meaning_check" / "meaning_check.csv"
    rows = list(csv.DictReader(sheet.open(encoding="utf-8")))
    rows[0]["same_need"] = "perhaps"
    with sheet.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with pytest.raises(SystemExit, match="same_need"):
        ms.load_labels([sheet], log=lambda *_: None)


# ---------------------------------------------------------------- pipeline: control views


def test_pipeline_judges_controls_on_rq1_pairs_only_and_writes_the_did_tables(tmp_path):
    cfg = yaml.safe_load((PROJECT / "configs" / "smoke.yaml").read_text())
    coll = synthetic.make_synthetic_collection(n_queries=cfg["data"]["n_queries"], docs_per_query=10,
                                               unjudged_per_query=2, seed=0)
    morph = dialects.RuleTransformer(["third_person_s_drop", "zero_plural_numeral"])
    syntax = dialects.RuleTransformer(["aint", "negative_concord", "existential_it", "copula_deletion",
                                       "article_omission"])
    rows = []
    for q, text in coll.queries.items():
        for name, tr in (("rules-morph", morph), ("rules-syntax", syntax)):
            v = tr.transform(text).text
            if not dialects._same(v, text):
                # Function-word-only paraphrase: the simulated judges match content words.
                fields, _ = C.select_control(text, v, [Candidate("so " + text, "paraphrase", "mock", 0)])
                rows.append({"qid": q, "view": f"ctrl:{name}", **fields})
        rows.append(C.null_row(q, text))
    odd = next(r for r in rows if r["view"] == "ctrl:rules-syntax")
    odd["text"] = "zzz qqq unrelated words"             # the lexical filter would drop this; controls are not filtered
    path = tmp_path / "controls.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    cfg.update(results_dir=str(tmp_path / "results"), llm_cache=str(tmp_path / "cache.sqlite"), name="ctrl",
               rag=None, ppi=None,
               controls={"backend": "file", "path": str(path), "views": ["ctrl:rules-morph", "ctrl:rules-syntax", "null"]})
    cfg["evaluation"]["confirmatory_varieties"] = ["rules-morph"]
    cfg_path = tmp_path / "ctrl.yaml"
    cfg_path.write_text(yaml.safe_dump(cfg))
    assert cli.main(["run", "--config", str(cfg_path), "--quiet"]) == 0
    out = next((tmp_path / "results" / "ctrl").iterdir())
    variants = [json.loads(line) for line in (out / "variants.jsonl").read_text().splitlines()]
    ctrl = [v for v in variants if v["kind"] == "control" and v["filter_reason"] != "no variant"]
    assert ctrl and all(v["kept"] and v["filter_reason"] == "" for v in ctrl)
    assert any(v["text"] == "zzz qqq unrelated words" and v["kept"] for v in ctrl)
    assert not any(p.name.startswith(("ctrl", "null")) for p in (out / "variants").iterdir())
    pairs = {(p["qid"], p["docid"]) for p in map(json.loads, (out / "pairs.jsonl").read_text().splitlines())}
    judged = [json.loads(line) for line in (out / "judgments.jsonl").read_text().splitlines()]
    ctrl_items = {(j["qid"], j["docid"]) for j in judged if j["view"].startswith("ctrl:") or j["view"] == "null"}
    assert ctrl_items and ctrl_items <= pairs                               # RQ1 pairs only, never the pool
    assert any((j["qid"], j["docid"]) not in pairs for j in judged)         # (the pool is judged for varieties)
    did = pd.read_csv(out / "rq1_did.csv").set_index(["judge", "variety"])
    assert set(did.family) == {"confirmatory", "descriptive"}
    assert did.loc[("sim-exact", "rules-morph"), "did"] < -0.1             # the planted -s sensitivity
    assert abs(did.loc[("sim-stem", "rules-morph"), "did"]) < 0.1
    assert did.loc[("ensemble-median", "rules-morph"), "family"] == "confirmatory"
    assert (out / "rq1_did_bounds.csv").exists()
    null = pd.read_csv(out / "rq1_null.csv").set_index("judge")
    assert null.loc["sim-stem", "items"] == len(pairs) and null.loc["sim-stem", "churn"] < 0.2
    pp = pd.read_csv(out / "parse_paths.csv")
    assert {"judge", "view", "kind", "status", "items", "retried"} <= set(pp.columns)
    assert "label shift beyond plain rewording" in (out / "summary.md").read_text()


def test_pipeline_applies_the_human_exclusion_rule(tmp_path):
    test_pipeline_judges_controls_on_rq1_pairs_only_and_writes_the_did_tables(tmp_path)
    cfg_path = tmp_path / "ctrl.yaml"
    cfg = yaml.safe_load(cfg_path.read_text())
    first = next((tmp_path / "results" / "ctrl").iterdir())
    variants = [json.loads(line) for line in (first / "variants.jsonl").read_text().splitlines()]
    changed = [(v["qid"], v["view"], v["text"]) for v in variants if v["changed"] and v["kept"]]
    morph_q = sorted({q for q, v, _ in changed if v == "ctrl:rules-morph"})
    labels = tmp_path / "human_labels.csv"
    with labels.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["qid", "view", "same_need", "text"])
        for q, v, t in changed:
            w.writerow([q, v, "no" if (q, v) == (morph_q[0], "ctrl:rules-morph") else "yes", t])
    cfg.update(name="ctrl-human", human_labels=str(labels))
    cfg_path.write_text(yaml.safe_dump(cfg))
    assert cli.main(["run", "--config", str(cfg_path), "--quiet"]) == 0
    out = next((tmp_path / "results" / "ctrl-human").iterdir())
    did = pd.read_csv(out / "rq1_did.csv").set_index(["judge", "variety"])
    base = pd.read_csv(first / "rq1_did.csv").set_index(["judge", "variety"])
    row, before = did.loc[("sim-exact", "rules-morph")], base.loc[("sim-exact", "rules-morph")]
    assert row.queries_excluded_human == 1 and row.queries == before.queries - 1
    assert json.loads((out / "summary.json").read_text())["human_labels"]["labels"] == len(changed)
    cfg["human_labels"] = str(tmp_path / "missing.csv")                   # a wrong path fails before judging
    cfg_path.write_text(yaml.safe_dump(cfg))
    with pytest.raises(FileNotFoundError):
        cli.main(["run", "--config", str(cfg_path), "--quiet"])


def test_control_views_are_validated_and_the_v2_config_parses():
    with pytest.raises(ValueError, match="quote"):
        dialects.generate_variants({"q": "x"}, [], None, {"backend": "file", "path": "x", "views": ["ctrl:a", None]})
    with pytest.raises(ValueError, match="differ"):
        dialects.generate_variants({"q": "x"}, [{"name": "a", "backend": "rules", "features": ["aint"]}], None,
                                   {"backend": "file", "path": "x", "views": ["a"]})
    cfg = yaml.safe_load((PROJECT / "configs" / "full_rq1_v2.yaml").read_text())
    assert cfg["controls"]["views"][-1] == "null" and len(cfg["judges"]) == 5
    assert [j.name for j in judge.judge_specs(cfg["judges"])][-1] == "gpt-oss-20b"
    spec = judge.judge_specs(cfg["judges"])[-1]
    assert spec.overrides == {"max_tokens": 1024} and spec.kwargs == {"extra_body": {"reasoning_effort": "low"}}
    default = yaml.safe_load((PROJECT / "configs" / "default.yaml").read_text())
    for key in ("data", "varieties", "ablations", "pairs", "judge"):            # same prompts as the first runs
        assert cfg[key] == default[key], key
    assert cfg["judges"][:4] == default["judges"]


def test_reasoning_judge_sends_effort_and_parses_only_the_reply(tmp_path):
    import httpx
    from researchkit import Cache

    sent = []

    def handler(request):
        sent.append(json.loads(request.content))
        msg = {"role": "assistant", "content": "##final score: 2",
               "reasoning": "Maybe 0, or 3? The passage partly answers it: 1 or 2."}
        return httpx.Response(200, json={"model": "gpt-oss:20b", "choices": [{"message": msg, "finish_reason": "stop"}],
                                         "usage": {"prompt_tokens": 300, "completion_tokens": 40}})

    cfg = yaml.safe_load((PROJECT / "configs" / "full_rq1_v2.yaml").read_text())
    spec = judge.judge_specs(cfg["judges"])[-1]
    spec.kwargs = {**spec.kwargs, "transport": httpx.MockTransport(handler)}
    llm = judge.build_llm(spec, Cache(tmp_path / "c.sqlite"))
    runner = judge.CachedRunner(llm, spec.name, judge.parse_label_result, judge.LABEL_REMINDER,
                                **pipeline._runner_settings(cfg["judge"], spec))
    out = runner.run([judge.Request("k", judge.relevance_messages("q", "p"))])
    assert out["k"]["value"] == 2 and out["k"]["status"] == "ok" and out["k"]["attempts"] == 1
    assert sent[0]["reasoning_effort"] == "low" and sent[0]["max_tokens"] == 1024 and sent[0]["temperature"] == 0.0


def test_smoke_script_makes_exactly_8_olmo_and_6_gpt_oss_calls(tmp_path):
    import httpx
    from researchkit import Cache, OpenAICompatLLM

    smoke = _script("smoke_v2_models")
    pilot, dl19 = tmp_path / "pilot", tmp_path / "dl19"
    pilot.mkdir()
    dl19.mkdir()
    pairs = [{"qid": f"q{i}", "docid": f"d{i}", "grade": g} for i, g in enumerate([3, 2, 1, 0, 3])]
    (pilot / "pairs.jsonl").write_text("".join(json.dumps(p) + "\n" for p in pairs))
    (pilot / "variants.jsonl").write_text(json.dumps({"qid": "q4", "view": "aave", "text": "who-all q4",
                                                      "changed": True, "kept": True}) + "\n")
    (dl19 / "queries.tsv").write_text("".join(f"q{i}\twho is q{i}\n" for i in range(5)))
    (dl19 / "passages.tsv").write_text("".join(f"d{i}\tpassage {i}\n" for i in range(5)))
    prompts = smoke.pilot_prompts(pilot, dl19)
    assert [p[4] for p in prompts] == [3, 2, 1, 0, 3] and prompts[-1][2:4] == ("aave", "who-all q4")

    def olmo_handler(request):
        return httpx.Response(200, json={"choices": [{"message": {"content": "who exactly is it"},
                                                      "finish_reason": "stop"}]})

    def gpt_handler(request):
        body = json.loads(request.content)
        short = body["max_tokens"] == 64
        msg = {"content": "" if short else "##final score: 1", "reasoning": "score 3? or 0?"}
        return httpx.Response(200, json={"choices": [{"message": msg, "finish_reason": "length" if short else "stop"}],
                                         "usage": {"completion_tokens": 64 if short else 30}})

    rec_o, rec_g = smoke.Recorder(8, httpx.MockTransport(olmo_handler)), smoke.Recorder(6, httpx.MockTransport(gpt_handler))
    cache = Cache(tmp_path / "c.sqlite")
    olmo = OpenAICompatLLM("olmo2:7b", "http://fake/v1", cache=cache, transport=rec_o, max_retries=0)
    cfg = yaml.safe_load((PROJECT / "configs" / "full_rq1_v2.yaml").read_text())
    spec, settings = smoke.gpt_spec(cfg)
    spec.kwargs = {**spec.kwargs, "transport": rec_g, "max_retries": 0}
    spec.spec = "openai-compat:gpt-oss:20b@http://fake/v1"
    gpt = judge.build_llm(spec, cache)
    queries = [(f"q{i}", f"who is q{i}") for i in range(6)]
    report = smoke.run_smoke(olmo, gpt, settings, queries, prompts, judge.DEFAULT_TEMPLATE)
    assert len(rec_o.log) == 8 and len(rec_g.log) == 6
    assert [g["max_tokens"] for g in report["gpt_oss"]] == [1024] * 5 + [64]
    assert all(g["value"] == 1 and g["status"] == "ok" for g in report["gpt_oss"][:5])   # reasoning ignored
    assert report["gpt_oss"][-1]["status"] == "empty" and report["gpt_oss"][-1]["attempts"] == 1
    assert all(e["request"]["reasoning_effort"] == "low" for e in rec_g.log)
    replies = smoke._reasoning(rec_g.log)
    assert replies[-1]["finish_reason"] == "length" and replies[0]["reasoning_field"] == "reasoning"
    report.update(calls={"olmo": 8, "gpt": 6}, gpt_oss_replies=replies)
    assert "| 64 | empty |" in smoke.summary_md(report)
    with pytest.raises(RuntimeError, match="cap"):
        rec_g.handle_request(httpx.Request("POST", "http://fake/v1/chat/completions", json={}))
