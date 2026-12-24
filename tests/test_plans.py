"""The judging plans of the study configs, on synthetic data (MockLLM judges, no model calls).

Each test runs a study config end to end after swapping its inputs for synthetic stand-ins: the
synthetic collection and system runs, rule-based rewrites under the config's own variety and
ablation view names, a synthetic controls file, a mock meaning filter where the config has an
LLM filter, and mock judges under the config's judge names. Everything that decides the plan
(the pairs, pool and controls sections, the views, the judges, the pipeline code) comes from
the config and the code. The plan is read back from judgments.jsonl.

The fingerprints below were computed with the pipeline as it was before the RQ2 null-pool
option existed (2026-10-16). If a test fails, the judging plan of a running or queued study
config has changed: that must be deliberate, and the fingerprint is then updated on purpose
(``python -m pytest tests/test_plans.py -q -s`` prints the current values).
"""

import hashlib
import json
from pathlib import Path

import pandas as pd
import pytest
import yaml

from p01_dialect_llm_judges import cli, controls, dialects, synthetic

PROJECT = Path(__file__).resolve().parents[1]

# Synthetic stand-ins for the six Multi-VALUE varieties (view names as in the configs).
VARIETY_RULES = {"aave": ["aint", "copula_deletion", "third_person_s_drop"],
                 "indian": ["article_omission", "zero_plural_numeral"],
                 "singapore": ["copula_deletion", "article_omission"],
                 "nigerian": ["zero_plural_numeral", "third_person_s_drop"],
                 "appalachian": ["aint", "negative_concord"],
                 "chicano": ["existential_it"]}
DATA = {"source": "synthetic", "n_queries": 12, "docs_per_query": 10, "unjudged_per_query": 2, "systems": 6,
        "depth": 10}

# (items per judge, SHA-256 of the sorted "qid<TAB>docid<TAB>view" lines), from the code of 2026-10-16.
PLAN_FINGERPRINTS = {
    "default.yaml": (2040, "23f992bdee4ba17605f33e32672df6f75e9061062cf622435a1c21424f498efb"),
    "full_rq2.yaml": (2843, "403501edfea621a42948da6144c32ecf8c96e69c404623cefdc81b06d401868e"),
    "full_rq1_v2.yaml": (2600, "ff2237a740d1f0a419a0bcbe1e635d538385db4f08fe6d705135976700e346ec"),
}


def synthetic_config(name: str, d: Path, **changes) -> Path:
    """configs/<name> with synthetic inputs, written to ``d``; returns the config path."""
    cfg = yaml.safe_load((PROJECT / "configs" / name).read_text(encoding="utf-8"))
    d.mkdir(parents=True, exist_ok=True)
    coll = synthetic.make_synthetic_collection(DATA["n_queries"], DATA["docs_per_query"], DATA["unjudged_per_query"],
                                               seed=int(cfg.get("seed", 0)))
    rows, changed = [], {}
    for spec in cfg.get("varieties") or []:
        tr = dialects.RuleTransformer(VARIETY_RULES[spec["name"]])
        for q, text in coll.queries.items():
            v = tr.transform(text).text
            rows.append({"qid": q, "view": spec.get("view", spec["name"]), "text": v, "features": []})
            changed[(q, spec["name"])] = (text, v)
    ablations = cfg.get("ablations")
    for i, feat in enumerate((ablations or {}).get("features") or []):
        tr = dialects.RuleTransformer([dialects.ORDER[i % len(dialects.ORDER)]])
        rows += [{"qid": q, "view": f"feat:{feat}", "text": tr.transform(t).text, "features": [feat]}
                 for q, t in coll.queries.items()]
    variants = d / "variants.jsonl"
    variants.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    for spec in cfg.get("varieties") or []:
        spec["path"] = str(variants)
    if ablations:
        ablations["path"] = str(variants)
    if cfg.get("controls"):
        ctrl = []
        for view in cfg["controls"]["views"]:
            if view == "null":
                ctrl += [controls.null_row(q, t) for q, t in coll.queries.items()]
                continue
            variety = view.split(":", 1)[1]
            ctrl += [{"qid": q, "view": view, "text": f"so {orig}"} for (q, v), (orig, new) in sorted(changed.items())
                     if v == variety and not dialects._same(orig, new)]
        cfg["controls"]["path"] = str(d / "controls.jsonl")
        (d / "controls.jsonl").write_text("".join(json.dumps(r) + "\n" for r in ctrl), encoding="utf-8")
    if (cfg.get("filter") or {}).get("kind") == "llm":
        cfg["filter"] = {**cfg["filter"], "spec": "mock"}
    cfg["judges"] = [{"name": j["name"], "spec": "mock",
                      "mock": {"match": "stem" if i % 2 else "exact", "noise": 0.1, "fail_rate": 0.02, "seed": i}}
                     for i, j in enumerate(cfg["judges"])]
    if (cfg.get("judge") or {}).get("prompt_file"):
        cfg["judge"]["prompt_file"] = str(PROJECT / cfg["judge"]["prompt_file"])
    cfg["judge"] = {**(cfg.get("judge") or {}), "workers": 1, "progress_every": 0}
    cfg["evaluation"] = {**(cfg.get("evaluation") or {}), "n_boot": 50, "n_perm": 50}
    cfg.update(data=dict(DATA), results_dir=str(d / "results"), llm_cache=str(d / "cache.sqlite"), ppi=None)
    cfg.update(changes)
    path = d / name
    path.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    return path


def run_config(path: Path) -> Path:
    assert cli.main(["run", "--config", str(path), "--quiet"]) == 0
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    runs = sorted((Path(cfg["results_dir"]) / cfg["name"]).iterdir())
    return runs[-1]


def plan_of(run: Path) -> dict:
    """{judge: sorted [(qid, docid, view)]} from a run's judgments.jsonl."""
    out = {}
    for line in (run / "judgments.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        out.setdefault(r["judge"], []).append((r["qid"], r["docid"], r["view"]))
    return {j: sorted(v) for j, v in out.items()}


def fingerprint(items: list) -> tuple:
    text = "\n".join(f"{q}\t{d}\t{v}" for q, d, v in sorted(items))
    return len(items), hashlib.sha256(text.encode("utf-8")).hexdigest()


@pytest.mark.parametrize("name", sorted(PLAN_FINGERPRINTS))
def test_study_config_plans_are_unchanged(name, tmp_path):
    plans = plan_of(run_config(synthetic_config(name, tmp_path)))
    judges = [j["name"] for j in yaml.safe_load((PROJECT / "configs" / name).read_text())["judges"]]
    assert sorted(plans) == sorted(judges)
    first = plans[judges[0]]
    assert all(p == first for p in plans.values())                 # one plan, judged by every judge
    print(name, fingerprint(first))
    assert fingerprint(first) == PLAN_FINGERPRINTS[name]


# ---------------------------------------------------------------- RQ2 noise floor (pool.null_view)
# configs/full_rq2_null.yaml is full_rq2.yaml plus the controls section of full_rq1_v2.yaml and
# pool.null_view (analysis plan amendment 1, section 2). Its plan must be the full_rq2 plan (the
# fingerprint above, unchanged) plus the depth-10 SAE pool under the null-perturbed query, and
# nothing else. This fingerprint was computed with the null-pool option, on 2026-10-16.

import numpy as np  # noqa: E402

from p01_dialect_llm_judges import analysis, data, metrics  # noqa: E402

NULL_VIEW_PLAN = ("full_rq2_null.yaml", (3241, "368f7efb5d8c35d516ac24ee0baac26f3caced73e376021caeb17c3966c7ad81"))


def read_table(path: Path) -> pd.DataFrame:
    """A run's CSV, keeping the view name "null" (pandas reads it as NaN by default)."""
    return pd.read_csv(path, keep_default_na=False, na_values=[""])


def test_null_view_config_is_full_rq2_with_controls_and_the_null_view():
    def load(name):
        return yaml.safe_load((PROJECT / "configs" / name).read_text(encoding="utf-8"))

    rq2, null, v2 = load("full_rq2.yaml"), load(NULL_VIEW_PLAN[0]), load("full_rq1_v2.yaml")
    # same cache, data, filter, judges and judge settings, so every full_rq2 prompt is a cache hit
    assert ({k: v for k, v in null.items() if k not in ("name", "pool", "controls")}
            == {k: v for k, v in rq2.items() if k not in ("name", "pool")})
    assert null["controls"] == v2["controls"] and null["pool"] == {**rq2["pool"], "null_view": True}
    assert null["name"] != rq2["name"]


def test_null_view_plan_is_the_full_rq2_plan_plus_the_sae_pool_under_the_null_query(tmp_path):
    name, expected = NULL_VIEW_PLAN
    ppi = {"labeled_queries": [5], "repeats": 20, "alpha": 0.1}
    runs = {n: run_config(synthetic_config(n, tmp_path / n.removesuffix(".yaml"), ppi=ppi))
            for n in ("full_rq2.yaml", name)}
    judges = [j["name"] for j in yaml.safe_load((PROJECT / "configs" / name).read_text())["judges"]]
    plans = plan_of(runs[name])
    assert sorted(plans) == sorted(judges)
    first = plans[judges[0]]
    assert all(p == first for p in plans.values())                 # one plan, judged by every judge
    print(name, fingerprint(first))
    assert fingerprint(first) == expected

    # = the full_rq2 plan + the null-view items
    rq2 = plan_of(runs["full_rq2.yaml"])[judges[0]]
    assert fingerprint(rq2) == PLAN_FINGERPRINTS["full_rq2.yaml"]
    null = [it for it in first if it[2] == "null"]
    assert sorted(set(first) - set(null)) == rq2 and len(first) == len(rq2) + len(null)
    # ... which are exactly the SAE runs' pool (rebuilt from the run's inputs) under the null query
    syn = yaml.safe_load((tmp_path / name.removesuffix(".yaml") / name).read_text(encoding="utf-8"))
    coll = data.load_collection(syn["data"], seed=syn["seed"])
    sae_runs = synthetic.synthetic_runs(coll.queries, coll, syn["data"]["systems"], syn["data"]["depth"], syn["seed"])
    pool = data.build_pool(sae_runs, syn["pool"]["depth"], set(coll.queries))
    assert null == sorted((q, d, "null") for q, docs in pool.items() for d in docs)
    plan = json.loads((runs[name] / "summary.json").read_text(encoding="utf-8"))["plan"]
    assert plan["pool_null_docs"] == plan["pool_sae_docs"] == len(null) and plan["judgments_per_judge"] == len(first)

    # every RQ2 and RQ3 row of full_rq2 is unchanged; the null view only adds rows to the ranking tables
    ranking = ("rq2_systems", "rq2_rank_correlation", "rq2_significance", "rq2_unjudged")
    for table in ranking + ("rq2_gaps", "rq3_ppi"):
        base, new = read_table(runs["full_rq2.yaml"] / f"{table}.csv"), read_table(runs[name] / f"{table}.csv")
        assert set(new.view) - set(base.view) == ({"null"} if table in ranking else set())
        pd.testing.assert_frame_equal(new[new.view != "null"].reset_index(drop=True), base)

    # the noise floor: per judge, its ordering under the null queries against its own ordering
    # under the original queries, with query-bootstrap CIs and the discordant pairs
    corr = read_table(runs[name] / "rq2_rank_correlation.csv").set_index(["judge", "view"])
    sig = read_table(runs[name] / "rq2_significance.csv").set_index(["judge", "view"])
    for j in judges:
        floor, own = corr.loc[(j, "null")], corr.loc[(j, "sae")]
        for m in ("tau", "tau_ap"):
            assert -1 <= floor[f"{m}_vs_judge_sae_ci_lo"] <= floor[f"{m}_vs_judge_sae_ci_hi"] <= 1
            assert own[f"{m}_vs_judge_sae"] == own[f"{m}_vs_judge_sae_ci_lo"] == own[f"{m}_vs_judge_sae_ci_hi"] == 1
        assert 0 <= floor["discordant_vs_judge_sae"] <= floor["systems"] * (floor["systems"] - 1) // 2
        assert own["discordant_vs_judge_sae"] == 0
        assert 0 <= sig.loc[(j, "null"), "agreement_vs_judge_sae"] <= 1


def test_rq2_noise_floor_rows_on_a_known_swap():
    """Under the null query the judge swaps its two best systems (a > b > c becomes b > a > c), on
    every query: tau = 1/3, tau_AP = 0 and one discordant pair, with degenerate CIs. NIST orders
    the systems c > b > a."""
    queries = [f"q{i}" for i in range(4)]
    runs = {"a": {q: ["d1", "d2", "d3"] for q in queries}, "b": {q: ["d2", "d1", "d3"] for q in queries},
            "c": {q: ["d3", "d2", "d1"] for q in queries}}
    pool = {q: ["d1", "d2", "d3"] for q in queries}
    qrels = {q: {"d1": 0, "d2": 1, "d3": 3} for q in queries}
    views = dialects.Views([dialects.VariantRecord(q, "sae", "reference", f"query {q}") for q in queries]
                           + [dialects.VariantRecord(q, "null", "control", f"query {q}?", changed=True)
                              for q in queries])
    lab = {(q, d, v): g for q in queries
           for v, grades in (("sae", {"d1": 3, "d2": 1, "d3": 0}), ("null", {"d1": 1, "d2": 3, "d3": 0}))
           for d, g in grades.items()}
    ev = {"k": 10, "rel_threshold": 2, "n_boot": 200, "n_perm": 200, "alpha": 0.05, "fdr_q": 0.05, "seed": 0}
    _, corr, sig, _, per_query = analysis.rq2_rankings({"j": lab}, qrels, runs, pool, views, ev, extra_views=["null"])
    floor, own = corr.set_index("view").loc["null"], corr.set_index("view").loc["sae"]
    assert floor["tau_vs_judge_sae"] == pytest.approx(1 / 3) and floor["tau_ap_vs_judge_sae"] == 0
    assert (floor["tau_vs_judge_sae_ci_lo"], floor["tau_vs_judge_sae_ci_hi"]) == pytest.approx((1 / 3, 1 / 3))
    assert (floor["tau_ap_vs_judge_sae_ci_lo"], floor["tau_ap_vs_judge_sae_ci_hi"]) == (0, 0)
    assert floor["discordant_vs_judge_sae"] == 1
    assert floor["tau_vs_nist"] == pytest.approx(-1 / 3) and floor["discordant_vs_nist"] == 2
    assert (own["tau_vs_judge_sae"], own["discordant_vs_judge_sae"], own["tau_vs_nist"], own["discordant_vs_nist"]) \
        == (1, 0, -1, 3)
    assert set(sig.view) == {"sae", "null"}
    assert set(per_query) == {("j", "sae", s) for s in runs}       # RQ3 never sees the null view


def test_ordering_bootstrap_matches_rank_correlation_on_every_resample():
    rng = np.random.default_rng(3)
    for n_queries, n_systems in ((5, 2), (9, 4), (14, 7)):
        names = [f"s{i}" for i in range(n_systems)]                  # name order = column order
        ref = rng.random((n_queries, n_systems))
        est = ref + rng.normal(0, 0.3, ref.shape)
        est[:, 0] = est[:, -1]                                       # two identical systems: exact ties
        for scores in (est, np.full_like(est, 0.5)):                 # ... and a constant scoring
            idx = rng.integers(0, n_queries, size=(60, n_queries))
            tau, tau_ap = analysis.ordering_bootstrap(ref, scores, idx)
            for b, rows in enumerate(idx):
                c = metrics.rank_correlation({s: ref[rows, i].mean() for i, s in enumerate(names)},
                                             {s: scores[rows, i].mean() for i, s in enumerate(names)})
                assert tau[b] == pytest.approx(c["kendall_tau"], nan_ok=True)
                assert tau_ap[b] == pytest.approx(c["tau_ap"])


# ---------------------------------------------------------------- RQ2 NIST orderings on condensed lists
# Amendment 1, section 2: "NIST orderings use condensed lists, which drop unjudged passages". The
# columns *_vs_nist_condensed are that ordering; *_vs_nist (unjudged = non-relevant) is the sensitivity.


def test_rq2_nist_orderings_on_condensed_lists():
    """System b's lists open with two unjudged passages. Counted as non-relevant they put b last
    (NIST: a > c > b); on condensed lists (unjudged passages removed, NIST ideal DCG) b's judged
    passages move up and NIST orders the systems b > a > c, as the judge does."""
    import math

    queries = [f"q{i}" for i in range(8)]
    lists = {"a": ["d2", "d1", "d3"], "b": ["u1", "u2", "d1", "d2"], "c": ["d3", "d2", "d1"]}
    runs = {s: {q: docs for q in queries} for s, docs in lists.items()}
    pool = data.build_pool(runs, 10, set(queries))
    qrels = {q: {"d1": 3, "d2": 1, "d3": 0} for q in queries}
    lab = {(q, d, "sae"): g for q in queries for d, g in {"d1": 3, "d2": 1, "d3": 0, "u1": 3, "u2": 3}.items()}
    records = [dialects.VariantRecord(q, "sae", "reference", f"query {q}") for q in queries]
    ev = {"k": 10, "rel_threshold": 2, "n_boot": 200, "n_perm": 2000, "alpha": 0.05, "fdr_q": 0.05, "seed": 0}
    systems, corr, sig, _, _ = analysis.rq2_rankings({"j": lab}, qrels, runs, pool, dialects.Views(records), ev)

    ideal = 3 + 1 / math.log2(3)
    ndcg = systems.set_index("system")
    assert ndcg["ndcg_nist"].to_dict() == pytest.approx({"a": (1 + 3 / math.log2(3)) / ideal,
                                                         "b": (3 / 2 + 1 / math.log2(5)) / ideal,
                                                         "c": (1 / math.log2(3) + 3 / 2) / ideal})
    assert ndcg["ndcg_nist_condensed"].to_dict() == pytest.approx({**ndcg["ndcg_nist"].to_dict(), "b": 1.0})
    row = corr.iloc[0]
    # unjudged passages as non-relevant (the sensitivity analysis): a > c > b against the judge's b > a > c
    assert (row["tau_vs_nist"], row["tau_ap_vs_nist"], row["discordant_vs_nist"]) == pytest.approx((-1 / 3, -0.5, 2))
    # condensed lists: exactly the judge's ordering, in every query resample
    for m in ("tau", "tau_ap", "tau_ap_sym"):
        assert row[f"{m}_vs_nist_condensed"] == pytest.approx(1)
    for m in ("tau", "tau_ap"):
        assert [row[f"{m}_vs_nist_condensed_ci_lo"], row[f"{m}_vs_nist_condensed_ci_hi"]] == pytest.approx([1, 1])
    assert row["discordant_vs_nist_condensed"] == 0
    # pairwise decisions: all three pairs differ significantly under each labelling; condensing flips two
    s = sig.iloc[0]
    assert (s["agreement"], s["significant_reference"], s["missed"], s["spurious"], s["reversed"]) \
        == pytest.approx((1 / 3, 3, 0, 0, 2))
    assert (s["agreement_vs_nist_condensed"], s["significant_nist_condensed"], s["missed_vs_nist_condensed"],
            s["spurious_vs_nist_condensed"], s["reversed_vs_nist_condensed"]) == (1, 3, 0, 0, 0)
    # the definition of rq2_gaps' nist/qrels_condensed condition (a variety whose runs are the SAE runs)
    with_variety = dialects.Views(records + [dialects.VariantRecord(q, "v", "variety", f"query {q}") for q in queries])
    gaps, _ = analysis.rq2_gaps({"j": lab}, qrels, {"sae": runs, "v": runs}, with_variety, ev)
    nist = gaps[gaps.judge == "nist"].set_index(["condition", "system"])["ndcg_sae"]
    assert nist["qrels_condensed"].to_dict() == pytest.approx(ndcg["ndcg_nist_condensed"].to_dict())
    assert nist["qrels"].to_dict() == pytest.approx(ndcg["ndcg_nist"].to_dict())


# ---------------------------------------------------------------- analysis plan amendment 2 (M1, M2, P2)
# configs/full_rq1_m1.yaml, full_rq1_m2.yaml and full_rq1_p2.yaml are full_rq1_v2.yaml with the two RQ2
# judges, no single-feature ablations and no ensemble, and: M1 the dialect-aware UMBRELA prompt, M2 the
# normalized inputs of scripts/make_normalized.py, P2 the second prompt and the null view
# (docs/preregistration-amendment-2-2026-10-17.md, section 1). The fingerprints above are unchanged;
# these were computed on 2026-10-17, when the three configs were added.

AMENDMENT2_PLANS = {
    "full_rq1_m1.yaml": (1280, "cc4dbe357c6cb6037007f456ea707f8f4ae3c2ba798ec86d04024e99c836aa76"),
    "full_rq1_m2.yaml": (1280, "cc4dbe357c6cb6037007f456ea707f8f4ae3c2ba798ec86d04024e99c836aa76"),
    "full_rq1_p2.yaml": (1400, "9b6c54e6bbcdc11e75a78b27fadbdf2e6111811c98f7dc6fc7de172d52b9977a"),
}
AMENDMENT2_JUDGES = {"qwen2.5-14b", "phi4-14b"}


def _config(name: str) -> dict:
    return yaml.safe_load((PROJECT / "configs" / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", sorted(AMENDMENT2_PLANS))
def test_amendment2_config_plans(name, tmp_path):
    plans = plan_of(run_config(synthetic_config(name, tmp_path)))
    assert set(plans) == AMENDMENT2_JUDGES
    first = plans["qwen2.5-14b"]
    assert plans["phi4-14b"] == first                              # one plan, judged by both judges
    print(name, fingerprint(first))
    assert fingerprint(first) == AMENDMENT2_PLANS[name]


def test_amendment2_plans_are_the_v2_plan_without_ablations_and_m1_m2_without_null(tmp_path):
    plans = {n: plan_of(run_config(synthetic_config(n, tmp_path / n.removesuffix(".yaml"))))
             for n in ["full_rq1_v2.yaml", *sorted(AMENDMENT2_PLANS)]}
    v2 = plans["full_rq1_v2.yaml"]["qwen2.5-14b"]
    assert fingerprint(v2) == PLAN_FINGERPRINTS["full_rq1_v2.yaml"]
    rq1_items = [it for it in v2 if not it[2].startswith("feat:") and it[2] != "null"]
    assert plans["full_rq1_m1.yaml"]["qwen2.5-14b"] == plans["full_rq1_m2.yaml"]["qwen2.5-14b"] == rq1_items
    assert plans["full_rq1_p2.yaml"]["qwen2.5-14b"] == [it for it in v2 if not it[2].startswith("feat:")]
    assert {v for *_, v in rq1_items} == {"sae", *(f"{p}{v}" for p in ("", "ctrl:") for v in VARIETY_RULES)}


def test_amendment2_configs_are_v2_with_only_the_declared_changes():
    v2 = _config("full_rq1_v2.yaml")
    folder = Path(v2["data"]["queries"]).parent
    normalized = folder / "normalized"                             # scripts/make_normalized.py's default --out
    ctrl_views = [v for v in v2["controls"]["views"] if v != "null"]
    two = [j for j in v2["judges"] if j["name"] in AMENDMENT2_JUDGES]
    names = set()
    for name, prompt in (("full_rq1_m1.yaml", "configs/prompts/umbrela_dialect_aware.txt"),
                         ("full_rq1_m2.yaml", v2["judge"]["prompt_file"]),
                         ("full_rq1_p2.yaml", "configs/prompts/simple_relevance_p2.txt")):
        cfg = _config(name)
        names.add(cfg["name"])
        assert set(cfg) == set(v2) - {"ablations", "ensemble"}, name
        for key in ("seed", "results_dir", "llm_cache", "filter", "pairs", "evaluation"):
            assert cfg[key] == v2[key], (name, key)                # same cache, items, statistics
        assert cfg["judges"] == two                                 # v2's entries: the same specs and cache keys
        assert cfg["judge"] == {**v2["judge"], "prompt_file": prompt} and cfg["judge"]["system"] == ""
        assert (PROJECT / prompt).is_file()
        m2 = name == "full_rq1_m2.yaml"
        assert cfg["data"] == ({**v2["data"], "name": cfg["data"]["name"], "queries": str(normalized / "queries.tsv")}
                               if m2 else v2["data"])
        variants = str(normalized / "variants_multivalue.jsonl")
        assert cfg["varieties"] == ([{**v, "path": variants} for v in v2["varieties"]] if m2 else v2["varieties"])
        assert cfg["controls"] == {**v2["controls"], "views": v2["controls"]["views"] if name == "full_rq1_p2.yaml"
                                   else ctrl_views,
                                   "path": str(normalized / "controls.jsonl") if m2 else v2["controls"]["path"]}
    assert len(names) == 3 and v2["name"] not in names
