"""Unit tests: rewrites, filters, the label parser and runner, metrics, PPI, data helpers."""

import json

import numpy as np
import pytest
from researchkit import MockLLM

from p01_dialect_llm_judges import data, dialects, filters, judge, metrics, nuggets, ppi
from p01_dialect_llm_judges.judge import CachedRunner, Request

# ---------------------------------------------------------------- rule rewrites


@pytest.mark.parametrize("feature, query, expected", [
    ("aint", "why isn't my old printer printing", "why ain't my old printer printing"),
    ("negative_concord", "is there a cure that does not have any side effects",
     "is there a cure that does not have no side effects"),
    ("existential_it", "how many eggs are there in 2 cartons", "how many eggs is it in 2 cartons"),
    ("wh_in_situ", "what is the capital of france", "the capital of france is what"),
    ("copula_deletion", "why is the sky blue", "why the sky blue"),
    ("third_person_s_drop", "he always works late", "he always work late"),
    ("zero_plural_numeral", "how many eggs are there in 2 cartons", "how many eggs are there in 2 carton"),
    ("article_omission", "what is the capital of france", "what is capital of france"),
])
def test_each_rule_feature(feature, query, expected):
    v = dialects.RuleTransformer([feature]).transform(query)
    assert v.text == expected and v.features == [feature]


def test_rules_leave_untouched_queries_alone_and_keep_case():
    v = dialects.RuleTransformer(["copula_deletion"]).transform("Is it raining")
    assert v.text == "Is it raining" and v.features == []
    assert dialects.RuleTransformer(["aint"]).transform("Why Isn't it on").text == "Why Ain't it on"
    with pytest.raises(ValueError):
        dialects.RuleTransformer(["no_such_feature"])


def test_generate_variants_records_and_views(tmp_path):
    queries = {"q1": "why is the sky blue", "q2": "is it raining"}
    path = tmp_path / "v.jsonl"
    path.write_text(json.dumps({"qid": "q1", "view": "aave", "text": "why the sky blue", "features": ["x"]}) + "\n")
    varieties = [{"name": "rules", "backend": "rules", "features": ["copula_deletion"]},
                 {"name": "aave", "backend": "file", "path": str(path), "view": "aave"}]
    recs = dialects.generate_variants(queries, varieties, {"backend": "rules", "features": ["article_omission"]})
    by = {(r.qid, r.view): r for r in recs}
    assert by[("q1", "rules")].changed and not by[("q2", "rules")].changed
    assert by[("q2", "aave")].filter_reason == "no variant" and not by[("q2", "aave")].kept
    assert by[("q1", "feat:article_omission")].text == "why is sky blue"
    views = dialects.Views(recs)
    assert views.varieties() == ["sae", "rules", "aave"]
    assert views.get("q2", "aave") is None and ("q1", "rules") in views.changed
    with pytest.raises(ValueError):
        dialects.generate_variants(queries, [{"name": "sae", "backend": "rules", "features": ["aint"]}])


def test_file_backed_ablations_are_ablations_not_varieties(tmp_path):
    path = tmp_path / "v.jsonl"
    path.write_text(json.dumps({"qid": "q1", "view": "feat:zero_plural", "text": "why sky blue", "features": ["zero_plural"]}) + "\n")
    recs = dialects.generate_variants({"q1": "why is the sky blue"}, [],
                                      {"backend": "file", "path": str(path), "features": ["zero_plural"]})
    views = dialects.Views(recs)
    assert views.kind["feat:zero_plural"] == "ablation" and views.varieties() == ["sae"]


def test_filters():
    lex = filters.LexicalOverlapFilter(0.6)
    assert lex.check("how many eggs in 2 cartons", "how many egg in 2 carton").keep       # stems match
    assert not lex.check("how many eggs in 2 cartons", "how many apples in a basket").keep
    llm = filters.LLMEquivalenceFilter(MockLLM(respond=lambda m, i: "YES, same need"))
    assert llm.check("a", "b").keep
    bad = filters.LLMEquivalenceFilter(MockLLM(respond=lambda m, i: "unclear"))
    assert not bad.check("a", "b").keep and "unparseable" in bad.check("a", "b").reason
    fake = lambda pair: [{"label": "ENTAILMENT", "score": 0.9}, {"label": "NEUTRAL", "score": 0.1}]  # noqa: E731
    assert filters.NLIFilter(classifier=fake).check("a", "b").keep


# ---------------------------------------------------------------- label parser and runner


@pytest.mark.parametrize("text, expected", [
    ("##final score: 2", (2, "ok")), ("Final score: 3", (3, "ok")), ('{"score": 1}', (1, "ok")),
    ("M: 2, T: 1, O: 3", (3, "ok")), ("2/3", (2, "fraction")), ("  3 ", (3, "bare")),
    ("I think 1", (1, "fallback")), ("", (None, "empty")), ("score: 7", (None, "out_of_range")),
    ("<think>maybe 0</think>##final score: 1", (1, "ok")), ("between 1 and 2", (None, "ambiguous")),
])
def test_parse_label(text, expected):
    assert judge.parse_label(text) == expected


def test_fill_is_one_pass_and_keeps_braces():
    out = judge.fill("Q: {query}\nP: {passage}", "{passage}", "a {b} c")
    assert out == "Q: {passage}\nP: a {b} c"


def test_runner_dedupes_retries_and_counts():
    replies = {"first": "no idea", "retry": "##final score: 2"}

    def respond(messages, i):
        return replies["retry"] if len([m for m in messages if m["role"] == "user"]) > 1 else replies["first"]

    llm = MockLLM(respond=respond)
    runner = CachedRunner(llm, "j", judge.parse_label_result, judge.LABEL_REMINDER, parse_retries=1)
    msgs = judge.relevance_messages("q", "p")
    out = runner.run([Request("a", msgs), Request("b", msgs)])
    assert out["a"]["value"] == 2 and out["a"]["attempts"] == 2 and out["b"] is out["a"]
    assert len(llm.calls) == 2                       # one prompt, sent once, plus one retry
    st = runner.stats()
    assert st["prompts"] == 1 and st["retried"] == 1 and st["failed"] == 0


def test_combine_and_ensemble():
    assert judge.combine([1, 3, None, 2]) == 2 and judge.combine([0, 3]) == 0
    assert judge.combine([1, 1, 3], "majority") == 1 and judge.combine([0, 3], "mean_round") == 2
    assert judge.combine([None]) is None
    assert judge.ensemble({"a": {"x": 1, "y": 0}, "b": {"x": 3}}) == {"x": 1, "y": 0}


# ---------------------------------------------------------------- metrics


def test_agreement_and_shift():
    a = metrics.agreement([3, 0, 2, 1], [3, 1, 2, 0])
    assert a["accuracy"] == 0.5 and a["kappa_binary"] == 1.0 and a["fnr"] == 0.0
    assert metrics.quadratic_weighted_kappa([0, 1, 2, 3], [0, 1, 2, 3]) == 1.0
    s = metrics.label_shift([1, 2, 3], [2, 2, 2])
    assert s["mean_shift"] == 0 and s["frac_lost_relevance"] == pytest.approx(1 / 3)


def test_ndcg_tau_ap_and_decisions():
    assert metrics.ndcg_at_k(["a", "b", "c"], {"a": 0, "b": 3, "c": 1}, k=3) == pytest.approx(0.6590018)
    assert metrics.ndcg_at_k(["u", "b"], {"b": 3}, k=2, condensed=True) == pytest.approx(1.0)
    truth = {"x": 3, "y": 2, "z": 1}
    assert metrics.tau_ap(truth, truth) == 1.0 and metrics.tau_ap(truth, {"x": 1, "y": 2, "z": 3}) == -1.0
    ref = {("a", "b"): 1, ("a", "c"): 0, ("b", "c"): -1}
    other = {("a", "b"): 0, ("a", "c"): 1, ("b", "c"): 1}
    d = metrics.decision_agreement(ref, other)
    assert (d["missed"], d["spurious"], d["reversed"]) == (1, 1, 1)


# ---------------------------------------------------------------- PPI


def test_ppi_formulas():
    y, fl, fu = np.array([1.0, 2.0, 3.0]), np.array([1.5, 2.5, 3.5]), np.array([2.0, 3.0, 4.0, 5.0])
    e = ppi.ppi_mean(y, fl, fu)
    assert e.estimate == pytest.approx(fu.mean() - 0.5)
    assert ppi.ppi_plus_plus_mean(y, fl, fu).lam == pytest.approx(ppi.ppi_plus_plus_lambda(y, fl, fu))
    assert ppi.classical_mean(y).estimate == 2.0


def test_ppi_covers_where_prediction_only_fails():
    rng = np.random.default_rng(0)
    y = rng.normal(0.5, 0.2, 80)
    f = y + 0.15 + rng.normal(0, 0.05, 80)            # a biased but informative judge
    res = ppi.coverage_study(y, f, n_labeled=20, repeats=400, alpha=0.1, seed=1)
    assert res["prediction_only"]["coverage"] < 0.2
    # The target is the mean of these same 80 queries, and the intervals carry no finite-
    # population correction, so PPI over-covers here (conservative), never under-covers.
    assert res["ppi"]["coverage"] >= 0.85 and res["ppi++"]["coverage"] >= 0.85
    assert res["ppi++"]["width"] < res["classical"]["width"]


# ---------------------------------------------------------------- data


def test_trec_files_round_trip(tmp_path):
    qrels = {"1": {"d1": 3, "d2": 0}, "2": {"d3": 1}}
    data.write_qrels(tmp_path / "q.txt", qrels)
    assert data.read_qrels(tmp_path / "q.txt") == qrels
    run = {"1": ["d2", "d1"], "2": ["d3"]}
    data.write_run(tmp_path / "r.run", run)
    assert data.read_run(tmp_path / "r.run") == run
    data.write_tsv_map(tmp_path / "queries.tsv", {"1": "a  b", "2": "c"})
    coll = data.load_files(tmp_path / "queries.tsv", tmp_path / "q.txt")
    assert coll.queries == {"1": "a b", "2": "c"} and coll.qrels["2"] == {"d3": 1}


def test_sample_pairs_stratifies_and_pool():
    qrels = {"q": {f"d{i}": g for i, g in enumerate([0] * 20 + [3])}}
    pairs = data.sample_pairs(qrels, per_query=4, seed=0)
    assert len(pairs) == 4 and any(g == 3 for _, _, g in pairs)
    assert len(data.sample_pairs(qrels, per_query=10, max_pairs=3)) == 3
    pool = data.build_pool({"s1": {"q": ["a", "b", "c"]}, "s2": {"q": ["c", "d"]}}, depth=2)
    assert pool == {"q": ["a", "b", "c", "d"]}


def test_nugget_parsing_and_scores():
    labels, status = nuggets.parse_nugget_result('["support", "partial_support"]', {"n": 2})
    assert labels == ["support", "partial_support"] and status == "ok"
    s = nuggets.nugget_scores(["support", "not_support"], ["vital", "okay"])
    assert s["vital_strict"] == 1.0 and s["all_strict"] == 0.5
