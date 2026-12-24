"""Offline checks of scripts/rq1_secondary.py (amendment 1, section 2 secondary and section 4
exploratory RQ1 analyses), on a hand-made run with known answers and on a MockLLM pipeline run.
No model calls."""

import csv
import importlib.util
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml
from researchkit import stats, write_jsonl
from scipy import stats as st

from p01_dialect_llm_judges import analysis, data, dialects, judge, metrics
from p01_dialect_llm_judges.dialects import VariantRecord

PROJECT = Path(__file__).resolve().parents[1]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rs = _load("rq1_secondary_script", PROJECT / "scripts" / "rq1_secondary.py")


def _csv(path: Path) -> pd.DataFrame:
    """A CSV as written, keeping the view name "null" (pandas reads it as NaN by default)."""
    return pd.read_csv(path, keep_default_na=False, na_values=[""])


# ---------------------------------------------------------------- a hand-made run

QUERIES = [f"q{i}" for i in range(6)]
PAIRS = [(q, f"{q}-d{g}", g) for q in QUERIES for g in range(4)]       # one passage per grade 0-3
EV = {"n_boot": 300, "n_perm": 300, "alpha": 0.05, "fdr_q": 0.05, "equivalence_margin": 0.1, "seed": 3,
      "rel_threshold": 2, "exact_max_queries": 20}


def _records() -> list:
    """aave rewrites q0-q4 (q5 unchanged) and has a control for each; the null perturbation
    changes every query; the ablation feat:x only q1."""
    rec = []
    for i, q in enumerate(QUERIES):
        rec += [VariantRecord(q, "sae", "reference", f"query {i}"),
                VariantRecord(q, "aave", "variety", f"query-all {i}" if i < 5 else f"query {i}", changed=i < 5),
                VariantRecord(q, "feat:x", "ablation", f"x query {i}" if i == 1 else f"query {i}", changed=i == 1),
                VariantRecord(q, "ctrl:aave", "control", f"the query {i}", changed=True) if i < 5 else
                VariantRecord(q, "ctrl:aave", "control", "", kept=False, filter_reason="no variant"),
                VariantRecord(q, "null", "control", f"query {i}?", changed=True)]
    return rec


def _labels() -> dict:
    """j1 labels the original perfectly (label = grade); under aave, one grade lower (floor 0) on the
    rewritten queries. Its control and the other views leave the labels alone. j2 is random, with
    one unparsed aave label and one unparsed original-query label."""
    j1 = {}
    for q, d, g in PAIRS:
        i = int(q[1:])
        j1.update({(q, d, "sae"): g, (q, d, "aave"): max(g - 1, 0) if i < 5 else g, (q, d, "feat:x"): g,
                   (q, d, "null"): g})
        if i < 5:
            j1[(q, d, "ctrl:aave")] = g
    rng = np.random.default_rng(3)
    j2 = {k: int(rng.integers(0, 4)) for k in j1}
    j2[("q0", "q0-d3", "aave")] = None
    j2[("q1", "q1-d0", "sae")] = None
    return {"j1": j1, "j2": j2}


def _write_years(d: Path, years: dict) -> Path:
    """A merged data folder: per-year folders with queries.tsv and a manifest naming the TREC DL
    dataset, and the merged folder's queries.tsv + manifest.json listing them as sources."""
    sources = []
    for year in sorted(set(years.values())):
        folder = d / f"fixture-trec-dl-{year}"
        folder.mkdir(parents=True)
        (folder / "queries.tsv").write_text("".join(f"{q}\tquery\n" for q, y in years.items() if y == year))
        (folder / "manifest.json").write_text(json.dumps({"dataset": f"msmarco-passage/trec-dl-{year}/judged"}))
        sources.append(str(folder))
    merged = d / "merged"
    merged.mkdir()
    (merged / "queries.tsv").write_text("".join(f"{q}\tquery\n" for q in years))
    (merged / "manifest.json").write_text(json.dumps({"sources": sources, "query_overlap": 0}))
    return merged / "manifest.json"


def _write_run(d: Path, **cfg_changes) -> Path:
    run = d / "run"
    run.mkdir(parents=True)
    _write_years(d / "data", {q: (2019 if i < 3 else 2020) for i, q in enumerate(QUERIES)})
    cfg = {"name": "fixture", "seed": EV["seed"],
           "data": {"source": "files", "queries": str(d / "data" / "merged" / "queries.tsv")},
           "judges": [{"name": "j1", "spec": "mock"}, {"name": "j2", "spec": "mock"}], "ensemble": {"method": "median"},
           "evaluation": {"rel_threshold": 2, "exact_max_queries": 20}, **cfg_changes}
    (run / "config.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False))
    write_jsonl(run / "variants.jsonl", [r.to_dict() for r in _records()])
    write_jsonl(run / "pairs.jsonl", [{"qid": q, "docid": doc, "grade": g} for q, doc, g in PAIRS])
    write_jsonl(run / "judgments.jsonl", [{"judge": j, "qid": q, "docid": doc, "view": v, "label": label,
                                           "status": "ok"}
                                          for j, lab in _labels().items() for (q, doc, v), label in lab.items()])
    return run


def _main(run: Path, out: Path, *flags) -> Path:
    assert rs.main([str(run), "--results-dir", str(out), "--n-boot", str(EV["n_boot"]), "--n-perm", str(EV["n_perm"]),
                    *flags]) == 0
    return sorted((out / "rq1-secondary").iterdir())[-1]


# ---------------------------------------------------------------- known values

def test_known_qwk_difference_transitions_and_shift_by_grade():
    views = dialects.Views(_records())
    sec, trans, grade = rs.secondary_tables(_labels(), PAIRS, views, EV)
    assert list(sec.columns) == rs.COLUMNS == ["judge", "view", "kind", "items", "qwk", "qwk_original", "qwk_diff",
                                               "qwk_diff_ci_lo", "qwk_diff_ci_hi", "kappa", "kappa_binary",
                                               "signed_bias", "kendall_tau_b"]
    r = sec.set_index(["judge", "view"]).loc[("j1", "aave")]
    # 5 rewritten queries x grades (0, 1, 2, 3) labelled (0, 0, 1, 2): observed weighted disagreement
    # 15/9, expected 50/9, so QWK = 1 - 0.3 = 0.7; the original is perfect. The unchanged q5 is left out.
    assert r["items"] == 20 and r.kind == "variety"
    assert r.qwk == pytest.approx(0.7) and r.qwk_original == pytest.approx(1.0)
    assert r.qwk_diff == pytest.approx(-0.3)
    assert r.qwk_diff_ci_lo == pytest.approx(-0.3) and r.qwk_diff_ci_hi == pytest.approx(-0.3)   # same in every query
    assert r.kappa == pytest.approx(0.0) and r.kappa_binary == pytest.approx(0.5)
    assert r.signed_bias == pytest.approx(-0.75)
    assert r.kendall_tau_b == pytest.approx(np.sqrt(5 / 6))       # 125 concordant, 65 and 40 ties of 190 pairs

    ref = sec.set_index(["judge", "view"]).loc[("j1", "sae")]
    assert ref["items"] == 24 and ref.qwk == pytest.approx(1.0) and ref.kind == "reference"
    assert np.isnan(ref.qwk_diff) and np.isnan(ref.qwk_diff_ci_lo)     # the original is not a contrast
    assert sec.set_index(["judge", "view"]).loc[("j1", "feat:x"), "items"] == 4
    assert sec.set_index(["judge", "view"]).loc[("j1", "ctrl:aave"), "qwk_diff"] == pytest.approx(0.0)

    t = trans[(trans.judge == "j1") & (trans.view == "aave")]
    assert list(trans.columns) == ["judge", "view", "kind", "original_label", "view_label", "count"]
    assert len(t) == 16 and t["count"].sum() == 20
    moved = {(int(a), int(b)): int(c) for a, b, c in zip(t.original_label, t.view_label, t["count"]) if c}
    assert moved == {(0, 0): 5, (1, 0): 5, (2, 1): 5, (3, 2): 5}
    assert set(trans.view) == {"aave", "feat:x", "ctrl:aave", "null"}     # nothing moves on the original

    g = grade[(grade.judge == "j1") & (grade.view == "aave")].set_index("grade")
    assert list(g["items"]) == [5, 5, 5, 5] and list(g.queries) == [5, 5, 5, 5]
    assert list(g.mean_delta) == pytest.approx([0.0, -1.0, -1.0, -1.0])
    assert g.loc[1, "ci_lo"] == pytest.approx(-1.0) and g.loc[1, "ci_hi"] == pytest.approx(-1.0)


def test_identical_items_drop_an_item_unparsed_under_either_query():
    views = dialects.Views(_records())
    labels = _labels()
    sec = rs.secondary_tables(labels, PAIRS, views, EV)[0].set_index(["judge", "view"])
    j2 = labels["j2"]
    keep = [(q, d, g) for q, d, g in PAIRS if int(q[1:]) < 5 and (q, d) not in {("q0", "q0-d3"), ("q1", "q1-d0")}]
    r = sec.loc[("j2", "aave")]
    assert r["items"] == len(keep) == 18
    gold = [g for *_, g in keep]
    assert r.qwk == pytest.approx(metrics.quadratic_weighted_kappa([j2[(q, d, "aave")] for q, d, _ in keep], gold))
    assert r.qwk_original == pytest.approx(metrics.quadratic_weighted_kappa([j2[(q, d, "sae")] for q, d, _ in keep],
                                                                            gold))
    assert sec.loc[("j2", "sae"), "items"] == 23


def test_vectorized_bootstrap_draws_what_researchkit_draws():
    views = dialects.Views(_records())
    lab = _labels()["j2"]
    items = rs.cell_items(lab, PAIRS, rs.analysed_queries(views, "aave"), "aave")
    qs = [it[0] for it in items]
    a, b, g = (np.array([it[i] for it in items]) for i in (1, 2, 3))

    def diff(idx):
        i = idx.astype(int)
        return metrics.quadratic_weighted_kappa(a[i], g[i]) - metrics.quadratic_weighted_kappa(b[i], g[i])

    _, lo, hi = stats.bootstrap_ci(np.arange(len(items)), stat=diff, n_boot=EV["n_boot"], alpha=0.05, seed=EV["seed"],
                                   clusters=qs)
    assert rs.qwk_diff_ci(items, EV) == pytest.approx((lo, hi))
    assert lo < hi
    d = (a - b).astype(float)
    assert rs.mean_ci(qs, d, EV) == pytest.approx(stats.bootstrap_ci(d, n_boot=EV["n_boot"], seed=EV["seed"],
                                                                     clusters=qs)[1:])


def test_qwk_from_counts_matches_the_item_level_kappa():
    rng = np.random.default_rng(0)
    for n in (1, 5, 40):
        x, y = rng.integers(0, 4, n), rng.integers(0, 4, n)
        counts = np.bincount(4 * x + y, minlength=16).reshape(4, 4)
        assert rs.qwk_from_counts(counts) == pytest.approx(metrics.quadratic_weighted_kappa(x, y))
    assert rs.qwk_from_counts(np.eye(4)[[2]].T @ np.eye(4)[[2]] * 3) == 1.0     # all 2 vs all 2: no disagreement
    assert np.isnan(rs.qwk_from_counts(np.zeros((4, 4))))
    assert np.isnan(rs.kendall_tau_b([1, 1, 1], [0, 1, 2]))
    x, y = [0, 1, 1, 2], [0, 1, 2, 3]
    assert rs.kendall_tau_b(x, y) == pytest.approx(st.kendalltau(x, y).statistic)


def test_human_rule_restricts_varieties_and_their_controls_only():
    views = dialects.Views(_records())
    human = {(q, v): True for q in QUERIES[:5] for v in ("aave", "ctrl:aave")}
    human[("q2", "ctrl:aave")] = False                   # the control of q2 changed the need
    del human[("q3", "aave")]                            # unlabelled: not analysed
    assert rs.analysed_queries(views, "aave", human) == {"q0", "q1", "q4"}
    assert rs.analysed_queries(views, "ctrl:aave", human) == {"q0", "q1", "q4"}
    assert rs.analysed_queries(views, "null", human) == set(QUERIES)          # no human labels: not restricted
    assert rs.analysed_queries(views, "feat:x", human) == {"q1"}
    assert rs.analysed_queries(views, "sae", human) == set(QUERIES)
    sec = rs.secondary_tables(_labels(), PAIRS, views, EV, human)[0].set_index(["judge", "view"])
    assert sec.loc[("j1", "aave"), "items"] == 12 and sec.loc[("j1", "aave"), "qwk"] == pytest.approx(0.7)
    assert sec.loc[("j1", "ctrl:aave"), "items"] == 12 and sec.loc[("j1", "null"), "items"] == 24


# ---------------------------------------------------------------- TREC DL 2020

def test_query_collections_from_the_merged_manifest(tmp_path):
    years = {q: (2019 if i % 2 else 2020) for i, q in enumerate(QUERIES)}
    got = rs.query_collections(_write_years(tmp_path / "a", years))
    assert got == {q: f"DL{str(y)[2:]}" for q, y in years.items()}
    # Relative sources that do not resolve from the working directory: the merged folder's siblings.
    m = tmp_path / "a" / "merged" / "manifest.json"
    m.write_text(json.dumps({"sources": ["nowhere/fixture-trec-dl-2019", "nowhere/fixture-trec-dl-2020"]}))
    assert rs.query_collections(m) == got
    (tmp_path / "a" / "fixture-trec-dl-2019" / "queries.tsv").write_text("q0\tdup\nq1\tx\n")   # q0 is DL20 too
    with pytest.raises(ValueError):
        rs.query_collections(m)


@pytest.mark.skipif(not (PROJECT / "data/processed/trec-dl-2019-2020/manifest.json").is_file(),
                    reason="TREC DL data not exported (make data)")
def test_the_study_data_splits_into_43_dl19_and_54_dl20_queries():
    folder = PROJECT / "data/processed/trec-dl-2019-2020"
    years = rs.query_collections(folder / "manifest.json")
    assert Counter(years.values()) == {"DL19": 43, "DL20": 54}
    assert set(years) == set(data.read_tsv_map(folder / "queries.tsv"))
    assert rs.default_manifest({"data": {"queries": str(folder / "queries.tsv")}}) == folder / "manifest.json"


def test_dl20_replication_shift_and_did_on_dl20_queries_only():
    views = dialects.Views(_records())
    labels = _labels()
    dl20 = {"q3", "q4", "q5"}
    df = rs.dl20_replication(labels, PAIRS, views, EV, dl20)
    assert list(df.columns) == rs.DL20_COLUMNS
    r = df.set_index(["judge", "view"]).loc[("j1", "aave")]
    assert r.queries == 2 and r["items"] == 8                      # q5 is not rewritten
    assert r.mean_shift == pytest.approx(-0.75) and r.ci_lo == pytest.approx(-0.75) and r.p_method == "exact"
    assert r.control == "ctrl:aave" and r.did_queries == 2 and r.did_items == 8
    assert r.did == pytest.approx(-0.75) and r.did_p_method == "exact"
    ref = analysis.rq1_did(labels, [p for p in PAIRS if p[0] in dl20], views, EV).set_index(["judge", "variety"])
    for j in labels:
        mine, theirs = df.set_index(["judge", "view"]).loc[(j, "aave")], ref.loc[(j, "aave")]
        assert (mine.did, mine.did_ci_lo, mine.did_ci_hi, mine.did_p) == pytest.approx(
            (theirs.did, theirs.ci_lo, theirs.ci_hi, theirs.p), nan_ok=True)
    rows = df.set_index(["judge", "view"])
    assert rows.loc[("j1", "feat:x"), "items"] == 0 and np.isnan(rows.loc[("j1", "feat:x"), "mean_shift"])
    assert rows.loc[("j1", "null"), "items"] == 12 and rows.loc[("j1", "ctrl:aave"), "control"] == ""
    assert np.isnan(rows.loc[("j1", "ctrl:aave"), "did"])


# ---------------------------------------------------------------- the command line

def test_cli_writes_every_table_rebuilds_the_ensemble_and_reads_the_split(tmp_path):
    out = _main(_write_run(tmp_path), tmp_path / "results")
    for f in ("rq1_secondary.csv", "transitions.csv", "shift_by_grade.csv", "dl20_replication.csv", "summary.md",
              "config.yaml", "meta.json"):
        assert (out / f).is_file(), f
    sec = _csv(out / "rq1_secondary.csv")
    assert list(sec.columns) == rs.COLUMNS
    assert list(dict.fromkeys(sec.judge)) == ["j1", "j2", "ensemble-median"]
    assert list(dict.fromkeys(sec.view)) == ["sae", "aave", "feat:x", "ctrl:aave", "null"]
    labels = _labels()
    med = judge.ensemble(labels)                                      # the pipeline's median of j1 and j2
    items = [(q, d, g) for q, d, g in PAIRS if int(q[1:]) < 5
             and med[(q, d, "aave")] is not None and med[(q, d, "sae")] is not None]
    r = sec.set_index(["judge", "view"]).loc[("ensemble-median", "aave")]
    assert r["items"] == len(items)
    assert r.qwk == pytest.approx(metrics.quadratic_weighted_kappa([med[(q, d, "aave")] for q, d, _ in items],
                                                                   [g for *_, g in items]))
    rep = _csv(out / "dl20_replication.csv")
    assert list(rep.columns) == rs.DL20_COLUMNS
    assert rep.set_index(["judge", "view"]).loc[("j1", "aave"), "items"] == 8
    # The null perturbation's view is the string "null" in every table (pandas would read it as NaN by default).
    trans, grade = _csv(out / "transitions.csv"), _csv(out / "shift_by_grade.csv")
    for df, per_judge in ((sec, 1), (trans, 16), (grade, 4), (rep, 1)):
        assert (df.view == "null").sum() == 3 * per_judge and not df.view.isna().any()
    assert (out / "transitions.csv").read_text().count("\nj1,null,control,") == 16
    null = trans[(trans.judge == "j1") & (trans.view == "null")]
    moved = null[null["count"] > 0]
    assert null["count"].sum() == 24 and (moved.original_label == moved.view_label).all()   # j1: null moves nothing
    assert sec.set_index(["judge", "view"]).loc[("j1", "null"), "items"] == 24
    cfg = yaml.safe_load((out / "config.yaml").read_text())
    assert cfg["n_boot"] == EV["n_boot"] and cfg["seed"] == EV["seed"] and cfg["human_labels"] is None
    text = (out / "summary.md").read_text()
    assert "TREC DL 2020: 3 of the run's 6 queries" in text and "Simulated run" in text


def _human_csv(path: Path, no: tuple = ("q2", "ctrl:aave")) -> Path:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["qid", "view", "same_need", "text"])
        for q in QUERIES[:5]:
            for v in ("aave", "ctrl:aave"):
                w.writerow([q, v, "no" if (q, v) == no else "yes", ""])
    return path


def test_cli_human_labels_from_the_flag_or_the_run_config(tmp_path):
    labels_csv = _human_csv(tmp_path / "human_labels.csv")
    plain = _write_run(tmp_path / "a")
    flagged = _csv(_main(plain, tmp_path / "out", "--human-labels", str(labels_csv)) / "rq1_secondary.csv")
    rows = flagged.set_index(["judge", "view"])
    assert rows.loc[("j1", "aave"), "items"] == 16 and rows.loc[("j1", "ctrl:aave"), "items"] == 16   # q2 out
    assert rows.loc[("j1", "null"), "items"] == 24

    confirmatory = _write_run(tmp_path / "b", human_labels=str(labels_csv))        # a confirmatory rerun
    out = _main(confirmatory, tmp_path / "out2")
    assert _csv(out / "rq1_secondary.csv").equals(flagged)
    assert "from the run's config" in (out / "summary.md").read_text()
    every = _csv(_main(confirmatory, tmp_path / "out3", "--no-human-labels") / "rq1_secondary.csv")
    assert every.set_index(["judge", "view"]).loc[("j1", "aave"), "items"] == 20


# ---------------------------------------------------------------- a MockLLM pipeline run

def test_on_a_mock_pipeline_run_matches_the_pipelines_own_tables(tmp_path):
    plans = _load("test_plans_fixture", PROJECT / "tests" / "test_plans.py")     # read-only use of its builder
    run = plans.run_config(plans.synthetic_config("full_rq1_v2.yaml", tmp_path / "study"))
    cfg = yaml.safe_load((run / "config.yaml").read_text())
    qids = sorted({json.loads(line)["qid"] for line in (run / "pairs.jsonl").read_text().splitlines()})
    manifest = _write_years(tmp_path / "data", dict.fromkeys(qids, 2020))     # every query DL20: the full sample
    n = str(cfg["evaluation"]["n_boot"])
    assert rs.main([str(run), "--results-dir", str(tmp_path / "out"), "--n-boot", n,
                    "--n-perm", str(cfg["evaluation"]["n_perm"]), "--manifest", str(manifest)]) == 0
    out = next((tmp_path / "out" / "rq1-secondary").iterdir())
    sec, trans, grade = (_csv(out / f) for f in ("rq1_secondary.csv", "transitions.csv", "shift_by_grade.csv"))
    rep = _csv(out / "dl20_replication.csv")
    assert list(sec.columns) == rs.COLUMNS and list(trans.columns) == rs.TRANSITION_COLUMNS
    assert list(grade.columns) == rs.GRADE_COLUMNS and list(rep.columns) == rs.DL20_COLUMNS
    judges = [j["name"] for j in cfg["judges"]] + ["ensemble-median", "ensemble-median4"]
    assert list(dict.fromkeys(sec.judge)) == judges

    # The original-query rows are the pipeline's agreement rows, ensembles included.
    agree = _csv(run / "rq1_agreement.csv")
    m = sec[sec.view == "sae"].merge(agree[agree.view == "sae"], on="judge")
    assert len(m) == len(judges) and (m["items"] == m["n"]).all()
    for mine, theirs in (("qwk_x", "qwk_y"), ("kappa_x", "kappa_y"), ("kappa_binary_x", "kappa_binary_y"),
                         ("signed_bias", "mean_error")):
        assert np.allclose(m[mine], m[theirs]), mine
    # Every other row is on the shift table's items: rewritten queries, both labels parsed.
    shift = _csv(run / "rq1_shift.csv")
    m = sec.merge(shift, on=["judge", "view"])
    assert len(m) == len(shift) == len(sec) - len(judges) and "null" in set(m.view)
    assert (m["items"] == m["n"]).all() and np.allclose(m.kappa, m.kappa_variant)
    t = trans.groupby(["judge", "view"])["count"].agg(["sum", "size"]).reset_index().merge(sec, on=["judge", "view"])
    assert len(t) == len(shift) and (t["size"] == 16).all() and (t["sum"] == t["items"]).all()
    w = grade.assign(s=grade["items"] * grade.mean_delta.fillna(0)).groupby(["judge", "view"])[["s", "items"]].sum()
    w = w.reset_index().merge(shift, on=["judge", "view"])
    assert (w["items"] == w["n"]).all() and np.allclose(w.s / w["items"], w.mean_shift)
    # With every query in DL20, the replication is the full sample: the pipeline's shift and DiD.
    m = rep.merge(shift, on=["judge", "view"])
    assert len(m) == len(shift) and np.allclose(m.mean_shift_x, m.mean_shift_y)
    assert np.allclose(m.ci_lo_x, m.ci_lo_y) and np.allclose(m.ci_hi_x, m.ci_hi_y)    # the same bootstrap draws
    did = _csv(run / "rq1_did.csv")
    m = rep.merge(did, left_on=["judge", "view"], right_on=["judge", "variety"])
    assert len(m) == len(did) == len(judges) * 6
    assert np.allclose(m.did_x, m.did_y) and np.allclose(m.did_ci_lo, m.ci_lo_y) and np.allclose(m.did_p, m.p_y)
    assert (m.did_items == m.items_y).all()
    # The null-perturbation rows survive in every table and agree with the pipeline's noise floor (rq1_null.csv).
    for df, per_judge in ((sec, 1), (trans, 16), (grade, 4), (rep, 1)):
        assert (df.view == "null").sum() == len(judges) * per_judge
    null = _csv(run / "rq1_null.csv")
    assert set(null.view) == {"null"}
    m = rep[rep.view == "null"].merge(null, on=["judge", "view"])
    assert len(m) == len(judges) and (m.items_x == m.items_y).all() and np.allclose(m.mean_shift, m.mean_delta)
    assert np.allclose(m.ci_lo_x, m.ci_lo_y) and np.allclose(m.ci_hi_x, m.ci_hi_y) and np.allclose(m.p_x, m.p_y)
    s = sec[sec.view == "null"].merge(null, on=["judge", "view"])
    assert (s.items_x == s.items_y).all()
    assert "Simulated run" in (out / "summary.md").read_text()
