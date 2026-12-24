"""Offline checks of the two RQ2 analyses that amendment 1 pre-specifies and the pipeline lacked
(docs/amendment-1-rq2-implementation-notes-2026-10-21.md):
- scripts/rq2_human_gaps.py: "Gaps. All five label conditions, on human-validated rewrites";
- scripts/rq2_judge_selection.py: "Judges are chosen on DL 2019 and evaluated on DL 2020".

Every input is synthetic and built here in tmp_path: pipeline runs of a small synthetic collection with
simulated (mock) judges, hand-made human labels and a hand-made TREC DL year split. No saved run is read
and no model is called."""

import csv
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from p01_dialect_llm_judges import cli, data, metrics, synthetic
from p01_dialect_llm_judges.dialects import VariantRecord

PROJECT = Path(__file__).resolve().parents[1]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


hg = _load("rq2_human_gaps_script", PROJECT / "scripts" / "rq2_human_gaps.py")
sel = _load("rq2_judge_selection_script", PROJECT / "scripts" / "rq2_judge_selection.py")
a3 = _load("a3_sensitivity_script_for_rq2", PROJECT / "scripts" / "a3_sensitivity.py")

SMOKE = yaml.safe_load((PROJECT / "configs" / "smoke.yaml").read_text(encoding="utf-8"))
JUDGES = [{"name": "sim-a", "spec": "mock", "mock": {"match": "stem", "noise": 0.02, "seed": 1}},
          {"name": "sim-b", "spec": "mock", "mock": {"match": "exact", "noise": 0.25, "seed": 2}},
          {"name": "sim-c", "spec": "mock", "mock": {"match": "exact", "noise": 0.5, "seed": 3}}]
KEYS = ["view", "system", "judge", "condition"]
DL19 = [f"q{i:03d}" for i in range(1, 7)]           # the synthetic collection's q001 ... q012, split in two
DL20 = [f"q{i:03d}" for i in range(7, 13)]


def _csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, keep_default_na=False, na_values=[""], float_precision="round_trip")


def pipeline_run(tmp: Path, name: str, judges: list, *, pairs: bool = False, pool: bool = True,
                 cutoff: bool = False) -> Path:
    cfg = {"name": name, "seed": 0, "results_dir": str(tmp / "results"), "llm_cache": str(tmp / "cache.sqlite"),
           "data": dict(SMOKE["data"]), "varieties": SMOKE["varieties"], "filter": {"kind": "none"},
           "judges": judges,
           "judge": {"temperature": 0.0, "max_tokens": 64, "parse_retries": 1, "workers": 1, "progress_every": 0},
           "evaluation": {"k": 10, "rel_threshold": 2, "n_boot": 100, "n_perm": 100, "alpha": 0.05, "fdr_q": 0.05,
                          "equivalence_margin": 0.1}}
    if cutoff:
        cfg["judge"]["cutoff_rule"] = True
    if pairs:
        cfg["pairs"] = {"per_query": 6, "stratify": True}
    if pool:
        cfg["pool"] = {"depth": 10}
        cfg["ppi"] = {"labeled_queries": [3, 4], "repeats": 20, "alpha": 0.1}
    path = tmp / f"{name}.yaml"
    path.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    assert cli.main(["run", "--config", str(path), "--quiet"]) == 0
    return sorted((tmp / "results" / name).iterdir())[-1]


def records(run: Path) -> list:
    return [json.loads(line) for line in (run / "variants.jsonl").read_text(encoding="utf-8").splitlines()]


FIRST = ("no", "unsure", "")      # the labels of each view's first three changed rewrites; the rest are 'yes'


def write_labels(run: Path, path: Path) -> dict:
    """A human-labels CSV for the run's changed variety rewrites: per view (in qid order) 'no', 'unsure',
    blank, then 'yes'. The first view's fourth label names another text (stale). One control row is added
    (RQ2 ignores it). Returns {(qid, view): the label used, or 'stale'}."""
    changed = sorted((r for r in records(run) if r["kind"] == "variety" and r["changed"]),
                     key=lambda r: (r["view"], r["qid"]))
    rows, used, seen = [], {}, {}
    for r in changed:
        i = seen[r["view"]] = seen.get(r["view"], -1) + 1
        label = FIRST[i] if i < len(FIRST) else "yes"
        stale = i == 3 and r["view"] == changed[0]["view"]
        text = r["text"] + " altered" if stale else r["text"]
        rows.append({"qid": r["qid"], "view": r["view"], "same_need": label, "kind": "variety", "text": text})
        used[(r["qid"], r["view"])] = "stale" if stale else label
    rows.append({"qid": changed[0]["qid"], "view": "ctrl:" + changed[0]["view"], "same_need": "yes", "kind": "control",
                 "text": "a control"})
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["qid", "view", "same_need", "kind", "text"])
        w.writeheader()
        w.writerows(rows)
    return used


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("rq2")
    rq2 = pipeline_run(tmp, "full-rq2", JUDGES[:2])
    rq1 = pipeline_run(tmp, "full-rq1-v2", JUDGES, pairs=True, pool=False)
    labels = tmp / "human_labels.csv"
    used = write_labels(rq2, labels)
    return {"tmp": tmp, "rq2": rq2, "rq1": rq1, "labels": labels, "used": used}


def manifest(tmp: Path) -> Path:
    """A merged-data manifest whose two sources are TREC DL 2019 (q001-q006) and 2020 (q007-q012)."""
    queries = synthetic.make_synthetic_collection(12, 10, 2, seed=0).queries
    srcs = []
    for year, qids in (("2019", DL19), ("2020", DL20)):
        d = tmp / "years" / f"trec-dl-{year}"
        d.mkdir(parents=True, exist_ok=True)
        data.write_tsv_map(d / "queries.tsv", {q: queries[q] for q in qids})
        (d / "manifest.json").write_text(json.dumps({"dataset": f"msmarco-passage/trec-dl-{year}/judged"}))
        srcs.append(str(d))
    m = tmp / "years" / "merged" / "manifest.json"
    m.parent.mkdir(parents=True, exist_ok=True)
    m.write_text(json.dumps({"sources": srcs}))
    return m


# ---------------------------------------------------------------- (a) gaps on the human-validated rewrites

def test_restrict_keeps_only_changed_validated_judged_rewrites(tmp_path):
    recs = [VariantRecord("q1", "sae", "reference", "a b"), VariantRecord("q2", "sae", "reference", "c d"),
            VariantRecord("q3", "sae", "reference", "e f"), VariantRecord("q4", "sae", "reference", "g h"),
            VariantRecord("q1", "v", "variety", "a be", changed=True),                      # yes: analysed
            VariantRecord("q2", "v", "variety", "c dee", changed=True),                     # no
            VariantRecord("q3", "v", "variety", "e eff", changed=True, kept=False),         # yes, filter dropped
            VariantRecord("q4", "v", "variety", "g h")]                                     # unchanged
    path = tmp_path / "labels.csv"
    path.write_text("qid,view,same_need,text\nq1,v,yes,a be\nq2,v,no,c dee\nq3,v,yes,e eff\n", encoding="utf-8")
    human, info = hg.human_labels(path, recs)
    assert human == {("q1", "v"): True, ("q2", "v"): False, ("q3", "v"): True} and info["stale_ignored"] == 0
    views, counts = hg.restrict(recs, human, path)
    assert views.get("q1", "v") == "a be" and all(views.get(q, "v") is None for q in ("q2", "q3", "q4"))
    assert all(views.get(q, "sae") is not None for q in ("q1", "q2", "q3", "q4"))
    row = counts.set_index("view").loc["v"]
    assert (row.queries, row.rewritten, row.same_need, row.changed_need, row.validated_not_judged) == (4, 3, 2, 1, 1)
    # without human labels: the run's own views, the unchanged query included and the dropped one not
    own, _ = hg.restrict(recs, None)
    assert own.get("q4", "v") == "g h" and own.get("q3", "v") is None and own.get("q2", "v") == "c dee"


def test_without_human_labels_the_run_is_reproduced(runs, tmp_path):
    assert hg.main([str(runs["rq2"]), "--no-human-labels", "--results-dir", str(tmp_path)]) == 0
    out = next((tmp_path / "rq2-human-gaps").iterdir())
    mine, theirs = _csv(out / "rq2_gaps.csv"), _csv(runs["rq2"] / "rq2_gaps.csv")
    m = mine.merge(theirs, on=KEYS, suffixes=("", "_run"))
    assert len(m) == len(mine) == len(theirs) > 0
    for col in hg.GAP_VALUES:
        assert np.allclose(m[col], m[f"{col}_run"], equal_nan=True), col
    assert "every row of the run's rq2_gaps.csv is reproduced" in (out / "summary.md").read_text()
    # RQ3: the gap target is the run's own
    ppi, run_ppi = _csv(out / "rq3_ppi.csv"), _csv(runs["rq2"] / "rq3_ppi.csv")
    assert set(ppi.target) == {"gap"}
    keys = ["target", "judge", "view", "condition", "n_labeled", "method"]
    pm = ppi.merge(run_ppi[run_ppi.target == "gap"], on=keys, suffixes=("", "_run"))
    assert len(pm) == len(ppi) == (run_ppi.target == "gap").sum()
    for col in ("mean_bias", "rmse", "coverage", "width"):
        assert np.allclose(pm[col], pm[f"{col}_run"]), col


def test_gaps_on_the_human_validated_rewrites(runs, tmp_path):
    assert hg.main([str(runs["rq2"]), "--human-labels", str(runs["labels"]), "--results-dir", str(tmp_path)]) == 0
    out = next((tmp_path / "rq2-human-gaps").iterdir())
    used = runs["used"]
    queries = _csv(out / "queries.csv").set_index("view")
    gaps = _csv(out / "rq2_gaps.csv")
    run = hg.load_rq2_run(runs["rq2"])
    for view in ("rules-morph", "rules-syntax"):
        validated = sorted(q for (q, v), lab in used.items() if v == view and lab == "yes")
        row = queries.loc[view]
        assert row.rewritten == sum(v == view for (_, v) in used) and row.analysed == len(validated)
        assert row.same_need == len(validated) and row.stale_ignored == sum(
            v == view and lab == "stale" for (_, v), lab in used.items())
        assert (gaps[gaps.view == view]["queries"] == len(validated)).all()
        # independent check of one cell: NIST labels, unjudged = 0, over exactly the validated rewrites
        cell = gaps[(gaps.view == view) & (gaps.system == gaps.system.iloc[0]) & (gaps.condition == "qrels")].iloc[0]
        s = cell.system
        a = metrics.per_query_ndcg(run["runs"]["sae"][s], run["qrels"], validated, 10, False, ideal=run["qrels"])
        b = metrics.per_query_ndcg(run["runs"][view][s], run["qrels"], validated, 10, False, ideal=run["qrels"])
        assert cell.gap == pytest.approx(float((a - b).mean()))
    assert set(gaps.condition) == {"qrels", "qrels_condensed", "judge_naive", "judge_sae_need", "hybrid_naive",
                                   "hybrid_sae_need"}
    ppi = _csv(out / "rq3_ppi.csv")
    assert set(ppi.target) == {"gap"} and set(ppi.judge) == {"sim-a", "sim-b"}
    cfg = yaml.safe_load((out / "config.yaml").read_text())
    assert cfg["analysis"] == "rq2_human_gaps" and cfg["source_run"] == str(runs["rq2"])
    text = (out / "summary.md").read_text()
    assert "Simulated run" in text and "1 ignored as stale" in text


def test_human_labels_or_their_absence_must_be_explicit(runs, tmp_path):
    with pytest.raises(SystemExit):
        hg.main([str(runs["rq2"]), "--results-dir", str(tmp_path)])
    with pytest.raises(SystemExit, match="not an RQ2 run"):
        hg.main([str(runs["rq1"]), "--no-human-labels", "--results-dir", str(tmp_path)])


# ---------------------------------------------------------------- (b) chosen on DL 2019, evaluated on DL 2020

def _judgments(run: Path) -> dict:
    out = {}
    for line in (run / "judgments.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        out.setdefault(r["judge"], {})[(r["qid"], r["docid"], r["view"])] = r["label"]
    return out


def test_the_choice_on_dl19(runs, tmp_path):
    m = manifest(tmp_path)
    assert sel.main(["--rq1", str(runs["rq1"]), "--rq2", str(runs["rq2"]), "--no-human-labels", "--manifest", str(m),
                     "--candidates", "sim-a,sim-b,sim-c", "--results-dir", str(tmp_path / "out")]) == 0
    out = next((tmp_path / "out" / "rq2-judge-selection").iterdir())
    table = _csv(out / "selection.csv").set_index("judge")
    labels = _judgments(runs["rq1"])
    pairs = [(r["qid"], r["docid"], r["grade"]) for r in map(json.loads, (runs["rq1"] / "pairs.jsonl").read_text().splitlines())]
    expect = {}
    for j in ("sim-a", "sim-b", "sim-c"):
        ok = [(labels[j][(q, d, "sae")], g) for q, d, g in pairs if q in DL19 and labels[j][(q, d, "sae")] is not None]
        expect[j] = metrics.agreement([x for x, _ in ok], [g for _, g in ok], 2)
        assert table.loc[j, "kappa_dl19"] == pytest.approx(expect[j]["kappa"])
        assert table.loc[j, "items_dl19"] == len(ok)
    ranked = sorted(expect, key=lambda j: (-expect[j]["kappa"], -expect[j]["kappa_binary"], j))
    assert [table.loc[j, "rank_dl19"] for j in ranked] == [1, 2, 3]
    assert set(table.index[table.chosen_dl19]) == set(ranked[:2])
    assert set(table.index[table.rq2_judge]) == {"sim-a", "sim-b"}
    assert set(table.index[table.evaluated_dl20]) == set(ranked[:2]) & {"sim-a", "sim-b"}
    text = (out / "summary.md").read_text()
    assert ("equals the registered choice" in text) == (set(ranked[:2]) == {"sim-a", "sim-b"})


def test_the_evaluation_on_dl20(runs, tmp_path):
    m = manifest(tmp_path)
    assert sel.main(["--rq1", str(runs["rq1"]), "--rq2", str(runs["rq2"]), "--no-human-labels", "--manifest", str(m),
                     "--candidates", "sim-a,sim-b,sim-c", "--select", "3", "--results-dir", str(tmp_path / "out")]) == 0
    out = next((tmp_path / "out" / "rq2-judge-selection").iterdir())
    table = _csv(out / "selection.csv").set_index("judge")
    assert table.chosen_dl19.all() and not table.loc["sim-c", "evaluated_dl20"]     # sim-c judged no RQ2 pool
    assert "not evaluable (no RQ2 labels): sim-c" in (out / "summary.md").read_text()
    corr = _csv(out / "rq2_rank_correlation_dl20.csv")
    assert set(corr.judge) == {"sim-a", "sim-b"} and (corr[corr.view == "sae"]["queries"] == len(DL20)).all()
    # independent check: Kendall's tau of sim-a's ordering on the original queries against NIST, DL 2020 only
    run = hg.load_rq2_run(runs["rq2"])
    sae_runs, qrels, lab = run["runs"]["sae"], run["qrels"], run["labels"]["sim-a"]
    pool = data.build_pool(sae_runs, 10, set(DL20))
    judged = {q: {d: lab[(q, d, "sae")] for d in pool[q] if lab.get((q, d, "sae")) is not None} for q in DL20}
    gold = {s: float(metrics.per_query_ndcg(sae_runs[s], qrels, DL20, 10).mean()) for s in sae_runs}
    mine = {s: float(metrics.per_query_ndcg(sae_runs[s], judged, DL20, 10).mean()) for s in sae_runs}
    tau = metrics.rank_correlation(gold, mine)["kendall_tau"]
    row = corr[(corr.judge == "sim-a") & (corr.view == "sae")].iloc[0]
    assert row.tau_vs_nist == pytest.approx(tau)
    gaps = _csv(out / "rq2_gaps_dl20.csv")
    assert gaps["queries"].max() <= len(DL20) and set(gaps.judge) == {"nist", "sim-a", "sim-b"}


def test_dl20_gaps_follow_the_human_rule(runs, tmp_path):
    m = manifest(tmp_path)
    assert sel.main(["--rq1", str(runs["rq1"]), "--rq2", str(runs["rq2"]), "--human-labels", str(runs["labels"]),
                     "--manifest", str(m), "--candidates", "sim-a,sim-b,sim-c",
                     "--results-dir", str(tmp_path / "out")]) == 0
    out = next((tmp_path / "out" / "rq2-judge-selection").iterdir())
    split = _csv(out / "queries.csv")
    per_view = split[split.view != "(all)"].set_index("view")["gap_queries"]
    for view in ("rules-morph", "rules-syntax"):
        expected = sum(v == view and lab == "yes" and q in DL20 for (q, v), lab in runs["used"].items())
        assert per_view[view] == expected
    years = split[split.view == "(all)"].set_index("collection")
    assert years.loc["DL19", "rq2_queries"] == len(DL19) and years.loc["DL20", "rq2_queries"] == len(DL20)


def test_the_choice_needs_the_years_and_the_candidates(runs, tmp_path):
    with pytest.raises(SystemExit, match="pass --manifest"):
        sel.main(["--rq1", str(runs["rq1"]), "--rq2", str(runs["rq2"]), "--no-human-labels",
                  "--candidates", "sim-a,sim-b", "--results-dir", str(tmp_path)])
    with pytest.raises(SystemExit, match="no labels for candidate"):
        sel.main(["--rq1", str(runs["rq1"]), "--rq2", str(runs["rq2"]), "--no-human-labels",
                  "--manifest", str(manifest(tmp_path)), "--results-dir", str(tmp_path)])   # the default four


# ---------------------------------------------------------------- amendment 3's comparison of the human-validated gaps

def test_a3_sensitivity_compares_two_human_gap_outputs(runs, tmp_path):
    amended = pipeline_run(runs["tmp"], "full-rq2-a3", JUDGES[:2], cutoff=True)
    outs = {}
    for side, run in (("amended", amended), ("registered", runs["rq2"])):
        assert hg.main([str(run), "--human-labels", str(runs["labels"]), "--no-check",
                        "--results-dir", str(tmp_path / side)]) == 0
        outs[side] = next((tmp_path / side / "rq2-human-gaps").iterdir())
    assert a3.main(["--pair", str(outs["amended"]), str(outs["registered"]), "--results-dir", str(tmp_path / "a3")]) == 0
    res = next((tmp_path / "a3" / "a3-sensitivity").iterdir())
    summary = _csv(res / "a3_summary.csv")
    assert summary.analysis.str.startswith("RQ2, human-validated: gaps").all()
    assert (summary.agree == summary.contrasts).all()          # the mock judges never hit the output cap
    with pytest.raises(SystemExit, match="lacks the cut-off rule"):
        a3.main(["--pair", str(outs["registered"]), str(outs["amended"]), "--results-dir", str(tmp_path / "a3")])
