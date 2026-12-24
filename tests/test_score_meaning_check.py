"""Offline tests of scripts/score_meaning_check.py (amendment A2). The sheets are made in tmp_path by
scripts/make_meaning_sheet.py from a synthetic collection, filled in, loaded with its --load step
and then scored. No model is called."""

import csv
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pytest
import yaml
from researchkit import stats
from scipy.stats import binomtest

from p01_dialect_llm_judges import analysis, dialects, pipeline

PROJECT = Path(__file__).resolve().parents[1]


def _script(name: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sm, ms = _script("score_meaning_check"), _script("make_meaning_sheet")


def _quiet(*_):
    pass


# ---------------------------------------------------------------- synthetic collection and sheets

N, CHICANO = 12, 4          # aave and indian rewrite all 12 queries; chicano rewrites q0-q3 (controls: q0-q2)
QUERIES = {f"q{i}": f"what is the boiling point of water in town {i}" for i in range(N)}


def _rewrite(view: str, q: str) -> str:
    t = QUERIES[q]
    if view == "aave":
        return t.replace("what is the", "what the")
    if view == "indian":
        return t.replace("is the", "is")
    return t.replace("water", "waters") if int(q[1:]) < CHICANO else t        # chicano, unchanged from q4 on


def _control(variety: str, q: str) -> str:
    t = QUERIES[q]
    return {"aave": t.replace("what is", "what's"), "indian": t.replace("point of", "point for"),
            "chicano": t.replace("in town", "in the town")}[variety]


def _dataset(d: Path) -> Path:
    d.mkdir(parents=True)
    (d / "queries.tsv").write_text("".join(f"{q}\t{t}\n" for q, t in QUERIES.items()), encoding="utf-8")
    variants = [{"qid": q, "view": v, "text": _rewrite(v, q), "features": []}
                for v in ("aave", "indian", "chicano") for q in QUERIES]
    variants += [{"qid": q, "view": "feat:zero_plural", "text": t + "s", "features": ["zero_plural"]}
                 for q, t in QUERIES.items()]
    controls = [{"qid": q, "view": f"ctrl:{v}", "text": _control(v, q)} for v in ("aave", "indian") for q in QUERIES]
    controls += [{"qid": f"q{i}", "view": "ctrl:chicano", "text": _control("chicano", f"q{i}")}
                 for i in range(CHICANO - 1)]
    controls += [{"qid": q, "view": "null", "text": t + "?"} for q, t in QUERIES.items()]
    for name, rows in (("variants_multivalue.jsonl", variants), ("controls.jsonl", controls)):
        (d / name).write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return d / "meaning_check"


def _csv(path) -> list:
    with Path(path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _write_csv(path: Path, rows: list) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def _fill(sheet: Path, labels: dict) -> None:
    """Fill a sheet's same_need column from {item number: label}. Items not given stay blank."""
    rows = _csv(sheet)
    for r in rows:
        r["same_need"] = labels.get(int(r["item"]), "")
    _write_csv(sheet, rows)


# The author's labels that are not "yes", by (kind, variety, qid); "" = left blank.
PLAN = {("variety", "aave", "q0"): "no", ("variety", "aave", "q1"): "unsure", ("variety", "aave", "q2"): "",
        ("variety", "indian", "q0"): "no", ("variety", "indian", "q1"): "no",
        ("control", "aave", "q3"): "no", ("control", "aave", "q4"): "unsure", ("control", "indian", "q11"): ""}


def _author_labels(out: Path) -> Path:
    key = json.loads((out / "meaning_check_key.json").read_text(encoding="utf-8"))
    _fill(out / "meaning_check.csv",
          {k["item"]: PLAN.get((k["kind"], k["view"].split(":")[-1], k["qid"]), "yes") for k in key})
    return ms.load_labels([out / "meaning_check.csv"], log=_quiet)


def _audit(d: Path) -> "tuple[Path, Path]":
    """An audit in make_audit.py's format: 4 of its 6 items are on the sheets."""
    rows = [("q0", "aave", _rewrite("aave", "q0"), "yes"),           # author: no
            ("q5", "aave", _rewrite("aave", "q5"), "yes"),           # author: yes
            ("q6", "indian", _rewrite("indian", "q6"), "no"),        # author: yes
            ("q7", "indian", "what is boiling points", "yes"),       # another text than the sheet's
            ("q99", "aave", "who robert gray", "yes"),               # not on the sheets
            ("q1", "aave", _rewrite("aave", "q1"), "unsure")]        # author: unsure
    a = d / "audit"
    a.mkdir()
    with (a / "audit.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["item", "original_query", "rewritten_query", "same_need", "notes"])
        for i, (q, _, text, label) in enumerate(rows, 1):
            w.writerow([i, QUERIES.get(q, "who is robert gray"), text, label, ""])
    key = [{"item": i, "qid": q, "view": v, "features": []} for i, (q, v, _, _) in enumerate(rows, 1)]
    (a / "audit_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    return a / "audit.csv", a / "audit_key.json"


def _filter_run(path: Path, dropped: set, other_text: set, absent: set) -> Path:
    """A run's variants.jsonl (dialects.VariantRecord rows) whose meaning filter dropped ``dropped``."""
    rows = [{"qid": q, "view": "sae", "kind": "reference", "text": t, "changed": False, "kept": True,
             "filter_reason": ""} for q, t in QUERIES.items()]
    for v in ("aave", "indian", "chicano"):
        for q in QUERIES:
            if (q, v) not in absent:
                text = "boiling point" if (q, v) in other_text else _rewrite(v, q)
                rows.append({"qid": q, "view": v, "kind": "variety", "text": text, "changed": text != QUERIES[q],
                             "kept": (q, v) not in dropped,
                             "filter_reason": "llm says " + ("NO" if (q, v) in dropped else "YES")})
    rows += [{"qid": q, "view": "ctrl:aave", "kind": "control", "text": _control("aave", q), "changed": True,
              "kept": False, "filter_reason": ""} for q in QUERIES]                  # controls: ignored
    path.parent.mkdir(parents=True)
    path.write_text("".join(json.dumps({"features": [], "filter_score": None, **r}) + "\n" for r in rows),
                    encoding="utf-8")
    return path


# ---------------------------------------------------------------- counts, shares, confirmatory pairs, matrices

def test_counts_shares_confirmatory_pairs_and_matrices_against_audit_and_filter(tmp_path, capsys):
    d = tmp_path / "dl"
    out = _dataset(d)
    ms.make_sheets(d, n_volunteer=0, log=_quiet)
    labels = _author_labels(out)
    audit, audit_key = _audit(d)
    llm_run = _filter_run(tmp_path / "runs" / "llm" / "variants.jsonl",
                          dropped={("q0", "aave"), ("q5", "aave"), ("q0", "indian"), ("q2", "aave")},
                          other_text={("q8", "indian")}, absent={("q9", "indian")})
    assert sm.main(["--labels", str(labels), "--key", str(out / "meaning_check_key.json"), "--audit", str(audit),
                    "--audit-key", str(audit_key), "--filter", f"llm={llm_run}", "--n-boot", "500",
                    "--results", str(tmp_path / "results")]) == 0
    [run] = list((tmp_path / "results" / "meaning-check").iterdir())

    counts = {(r["kind"], r["variety"]): r for r in _csv(run / "counts.csv")}
    assert list(counts) == ([("variety", v) for v in ("aave", "indian", "chicano", "all")]
                            + [("control", v) for v in ("aave", "indian", "chicano", "all")] + [("all", "all")])
    expected = {("variety", "aave"): [12, 9, 1, 1, 1], ("variety", "indian"): [12, 10, 2, 0, 0],
                ("variety", "chicano"): [4, 4, 0, 0, 0], ("variety", "all"): [28, 23, 3, 1, 1],
                ("control", "aave"): [12, 10, 1, 1, 0], ("control", "indian"): [12, 11, 0, 0, 1],
                ("control", "chicano"): [3, 3, 0, 0, 0], ("control", "all"): [27, 24, 1, 1, 1],
                ("all", "all"): [55, 47, 4, 2, 2]}
    for cell, want in expected.items():
        assert [int(counts[cell][c]) for c in ("items", "same_need", "changed", "unsure", "unlabelled")] == want, cell

    shares = {(r["kind"], r["variety"]): r for r in _csv(run / "changed_share.csv")}
    for cell, (k, n) in {("variety", "aave"): (1, 11), ("variety", "indian"): (2, 12), ("variety", "chicano"): (0, 4),
                         ("variety", "all"): (3, 27), ("control", "aave"): (1, 12), ("control", "indian"): (0, 11),
                         ("control", "all"): (1, 26)}.items():
        r = shares[cell]
        exact = binomtest(k, n).proportion_ci(confidence_level=0.95, method="exact")
        assert (int(r["changed"]), int(r["labelled"])) == (k, n) and math.isclose(float(r["share_changed"]), k / n)
        assert math.isclose(float(r["ci_lo"]), exact.low, abs_tol=1e-9)
        assert math.isclose(float(r["ci_hi"]), exact.high, abs_tol=1e-9)

    conf = {r["variety"]: r for r in _csv(run / "confirmatory.csv")}
    assert list(conf) == ["aave", "indian", "chicano", "all"]
    assert [conf[v]["family"] for v in ("aave", "indian", "chicano")] == ["confirmatory", "confirmatory", "descriptive"]

    def pick(v, *cols):
        return [int(conf[v][c]) for c in cols]

    assert pick("aave", "rewrites", "pairs", "confirmatory_pairs", "excluded") == [12, 12, 7, 5]
    assert pick("aave", "rewrite_changed", "rewrite_unsure", "rewrite_unlabelled",
                "control_changed", "control_unsure", "control_unlabelled") == [1, 1, 1, 1, 1, 0]
    assert pick("indian", "rewrites", "pairs", "confirmatory_pairs", "rewrite_changed", "control_unlabelled") == [
        12, 12, 9, 2, 1]
    assert pick("chicano", "rewrites", "pairs", "confirmatory_pairs") == [4, 3, 3]       # q3 has no control
    assert pick("all", "pairs", "confirmatory_pairs") == [27, 19]

    # The same queries as the pipeline's exclusion rule for rq1_did (amendment A2), from the same labels.
    key = json.loads((out / "meaning_check_key.json").read_text(encoding="utf-8"))
    recs = [dialects.VariantRecord(q, "sae", "reference", t) for q, t in QUERIES.items()]
    recs += [dialects.VariantRecord(k["qid"], k["view"], k["kind"], k["text"], changed=True) for k in key]
    views = dialects.Views(recs)
    human = pipeline._human_labels(str(labels), views, {})
    for v in ("aave", "indian", "chicano"):
        queries, excluded = analysis._did_queries(views, v, f"ctrl:{v}", human)
        assert (len(queries), len(queries) + excluded) == (int(conf[v]["confirmatory_pairs"]), int(conf[v]["pairs"]))

    cols = ("same_need", "changed", "unsure", "unlabelled")
    audit_cm = {r["author"]: [int(r[c]) for c in cols] for r in _csv(run / "confusion_audit.csv")}
    assert audit_cm == {"same_need": [1, 1, 0, 0], "changed": [1, 0, 0, 0], "unsure": [0, 0, 1, 0],
                        "unlabelled": [0, 0, 0, 0]}
    llm = {r["author"]: (int(r["kept"]), int(r["dropped"])) for r in _csv(run / "confusion_filter_llm.csv")}
    assert llm == {"same_need": (20, 1), "changed": (1, 2), "unsure": (1, 0), "unlabelled": (0, 1)}

    kap = {(r["comparison"], r["method"]): r for r in _csv(run / "kappa.csv")}
    assert set(kap) == {("audit", "unsure_as_category"), ("audit", "unsure_dropped"), ("filter:llm", "unsure_dropped")}
    assert math.isclose(float(kap[("audit", "unsure_as_category")]["kappa"]), 0.2)     # po 2/4, pe 6/16
    assert math.isclose(float(kap[("audit", "unsure_dropped")]["kappa"]), -0.5)        # po 1/3, pe 5/9
    assert int(kap[("filter:llm", "unsure_dropped")]["items"]) == 24
    assert math.isclose(float(kap[("filter:llm", "unsure_dropped")]["kappa"]), 13 / 21)   # po 22/24, pe 450/576

    summary = (run / "summary.md").read_text(encoding="utf-8")
    assert "Author: 53 of 55 items labelled" in summary and "not a human" in summary
    assert "4 on the sheets, 1 on the sheets with another text, 1 not on the sheets" in summary
    assert "26 matched, 1 with another text in the run, 1 absent from the run" in summary
    assert "Confirmatory family (aave, indian): 16 pairs; all varieties: 19." in summary
    cfg = yaml.safe_load((run / "config.yaml").read_text(encoding="utf-8"))
    assert cfg["filters"] == {"llm": str(llm_run)} and cfg["n_boot"] == 500 and cfg["volunteer"] is None
    assert set(cfg["sha256"]) == {str(p) for p in (labels, out / "meaning_check_key.json", audit, audit_key, llm_run)}
    assert "Confirmatory family" in capsys.readouterr().out


# ---------------------------------------------------------------- kappa

# (author, volunteer) on the volunteer's 22 items; both raters labelled the first 20.
#   Unsure as a category: po = 15/20, pe = (15*14 + 4*5 + 1*1)/400 = 231/400, kappa = 69/169.
#   Unsure dropped (18 items): po = 15/18, pe = (14*13 + 4*5)/324 = 202/324, kappa = 34/61.
PAIRS = ([("yes", "yes")] * 12 + [("no", "no")] * 3 + [("yes", "no")] * 2
         + [("no", "yes"), ("unsure", "yes"), ("yes", "unsure"), ("yes", ""), ("", "no")])


def test_kappa_between_author_and_volunteer_on_the_double_labelled_items(tmp_path):
    d = tmp_path / "dl"
    out = _dataset(d)
    ms.make_sheets(d, n_volunteer=len(PAIRS), log=_quiet)
    vkey = json.loads((out / "volunteer_key.json").read_text(encoding="utf-8"))
    assert len(vkey) == len(PAIRS)
    author = {k["main_item"]: a for k, (a, _) in zip(vkey, PAIRS)}
    _fill(out / "meaning_check.csv", {i: author.get(i, "yes") for i in range(1, 56)})
    _fill(out / f"volunteer_{len(PAIRS)}.csv", {k["item"]: b for k, (_, b) in zip(vkey, PAIRS)})
    labels = ms.load_labels([out / "meaning_check.csv"], log=_quiet)
    vlabels = ms.load_labels([out / f"volunteer_{len(PAIRS)}.csv"], log=_quiet)
    assert vlabels.name == "volunteer_labels.csv"

    def run_once():
        return sm.score(labels, [out / "meaning_check_key.json"], vlabels, out / "volunteer_key.json",
                        results=tmp_path / "results", n_boot=2000, log=_quiet)

    run = run_once()
    kap = {r["method"]: r for r in _csv(run / "kappa.csv") if r["comparison"] == "volunteer"}
    cat, drop = kap["unsure_as_category"], kap["unsure_dropped"]
    assert int(cat["items"]) == 20 and math.isclose(float(cat["agreement"]), 0.75)
    assert math.isclose(float(cat["kappa"]), 69 / 169)
    assert int(drop["items"]) == 18 and math.isclose(float(drop["agreement"]), 15 / 18)
    assert math.isclose(float(drop["kappa"]), 34 / 61)
    for r in (cat, drop):
        assert -1 <= float(r["ci_lo"]) < float(r["kappa"]) < float(r["ci_hi"]) <= 1
        assert (int(r["n_boot"]), int(r["seed"])) == (2000, 0)
    assert _csv(run_once() / "kappa.csv") == _csv(run / "kappa.csv")                 # seeded

    cols = ("same_need", "changed", "unsure", "unlabelled")
    cm = {r["author"]: [int(r[c]) for c in cols] for r in _csv(run / "confusion_volunteer.csv")}
    assert cm == {"same_need": [12, 2, 1, 1], "changed": [1, 3, 0, 0], "unsure": [1, 0, 0, 0],
                  "unlabelled": [0, 1, 0, 0]}
    assert "the volunteer labelled 21, both raters 20" in (run / "summary.md").read_text(encoding="utf-8")


def test_kappa_ci_matches_researchkit_bootstrap_and_leaves_out_undefined_resamples():
    a = np.array([0] * 12 + [1] * 3 + [0] * 2 + [1, 2, 0])                # the 20 double-labelled PAIRS
    b = np.array([0] * 12 + [1] * 3 + [1] * 2 + [0, 0, 2])

    def rk(x, y, seed, n_boot=2000):
        return stats.bootstrap_ci(x * 3 + y, stat=lambda c: stats.cohen_kappa(c // 3, c % 3), n_boot=n_boot, seed=seed)

    assert math.isclose(sm.kappa(a, b), 69 / 169) and math.isclose(sm.kappa(a, b), stats.cohen_kappa(a, b))
    lo, hi, undefined = sm.kappa_ci(a, b, n_boot=2000, seed=3)
    assert undefined == 0 and (lo, hi) == rk(a, b, 3)[1:]

    one = np.array([1] + [0] * 29)          # both raters: "changed" on one item, "same need" on 29
    assert sm.kappa(one, one) == 1.0 and math.isnan(sm.kappa(np.zeros(30), np.zeros(30)))
    lo, hi, undefined = sm.kappa_ci(one, one, n_boot=1000, seed=0)
    assert (lo, hi) == (1.0, 1.0) and 250 < undefined < 480                 # about (29/30)^30 = 36% undefined

    # One "changed" each, on different items: kappa < 0 and so is every defined resample. researchkit's
    # bootstrap counts the all-"same need" resamples (about 13%) as kappa = 1, which puts its upper bound at 1.
    a, b = np.array([1] + [0] * 29), np.array([0] * 29 + [1])
    assert sm.kappa(a, b) < 0
    lo, hi, undefined = sm.kappa_ci(a, b, n_boot=2000, seed=0)
    assert lo < hi <= 0 and undefined > 100
    assert rk(a, b, 0)[2] == 1.0


# ---------------------------------------------------------------- Clopper-Pearson

@pytest.mark.parametrize("k, n", [(0, 10), (1, 11), (5, 10), (3, 27), (17, 390), (10, 10)])
def test_clopper_pearson_is_the_exact_binomial_interval(k, n):
    lo, hi = sm.clopper_pearson(k, n)
    exact = binomtest(k, n).proportion_ci(confidence_level=0.95, method="exact")
    assert math.isclose(lo, exact.low, abs_tol=1e-9) and math.isclose(hi, exact.high, abs_tol=1e-9)


def test_clopper_pearson_bounds_in_closed_form():
    assert sm.clopper_pearson(0, 10) == (0.0, pytest.approx(1 - 0.025 ** 0.1))      # (0, 0.3085)
    assert sm.clopper_pearson(10, 10) == (pytest.approx(0.025 ** 0.1), 1.0)         # (0.6915, 1)
    assert sm.clopper_pearson(5, 10) == pytest.approx((0.1870860, 0.8129140), abs=1e-7)
    lo, hi = sm.clopper_pearson(5, 10, alpha=0.10)
    assert 0.1870860 < lo < 0.5 < hi < 0.8129140                                     # 90%: narrower
    assert all(math.isnan(x) for x in sm.clopper_pearson(0, 0))


# ---------------------------------------------------------------- later rounds and refused inputs

def test_a_later_sheet_supersedes_a_control_chosen_again(tmp_path):
    d = tmp_path / "dl"
    out = _dataset(d)
    ms.make_sheets(d, n_volunteer=0, log=_quiet)
    first = _author_labels(out)                                     # (q3, ctrl:aave) labelled changed
    rows = [json.loads(line) for line in (d / "controls.jsonl").read_text(encoding="utf-8").splitlines()]
    for r in rows:
        if (r["qid"], r["view"]) == ("q3", "ctrl:aave"):
            r["text"] = "boiling point of water in town 3, what is it"
    (d / "controls.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    ms.make_sheets(d, n_volunteer=0, name="meaning_check_round2", skip_labelled=first, log=_quiet)
    key2 = json.loads((out / "meaning_check_round2_key.json").read_text(encoding="utf-8"))
    _fill(out / "meaning_check_round2.csv",
          {k["item"]: "yes" for k in key2 if (k["qid"], k["view"]) == ("q3", "ctrl:aave")})
    labels = ms.load_labels([out / "meaning_check.csv", out / "meaning_check_round2.csv"], log=_quiet)
    keys = [out / "meaning_check_key.json", out / "meaning_check_round2_key.json"]
    run = sm.score(labels, keys, results=tmp_path / "results", n_boot=200, log=_quiet)
    conf = {r["variety"]: r for r in _csv(run / "confirmatory.csv")}
    assert int(conf["aave"]["confirmatory_pairs"]) == 8 and int(conf["aave"]["control_changed"]) == 0
    counts = {(r["kind"], r["variety"]): r for r in _csv(run / "counts.csv")}
    assert (int(counts[("control", "aave")]["items"]), int(counts[("control", "aave")]["changed"])) == (12, 0)
    summary = (run / "summary.md").read_text(encoding="utf-8")
    assert "Superseded by a later sheet's text: 1 item(s) (1 changed)" in summary
    with pytest.raises(SystemExit, match="in no key"):              # round-2 labels need the round-2 key
        sm.score(labels, keys[:1], results=tmp_path / "results", log=_quiet)


def test_refuses_edited_texts_the_wrong_rater_and_bad_arguments(tmp_path):
    d = tmp_path / "dl"
    out = _dataset(d)
    ms.make_sheets(d, n_volunteer=6, log=_quiet)
    labels, key = _author_labels(out), out / "meaning_check_key.json"
    results = tmp_path / "results"
    rows = _csv(labels)
    rows[0]["text"] = "an edited text"
    _write_csv(tmp_path / "edited.csv", rows)
    with pytest.raises(SystemExit, match="in no key"):
        sm.score(tmp_path / "edited.csv", [key], results=results, log=_quiet)
    vlabels = ms.load_labels([out / "volunteer_6.csv"], log=_quiet)
    with pytest.raises(SystemExit, match="expected 'author'"):     # the volunteer's file given as the author's
        sm.score(vlabels, [key], results=results, log=_quiet)
    for argv in (["--volunteer", str(vlabels)],                     # without --volunteer-key
                 ["--filter", "no-equals-sign"], ["--filter", "a b=x.jsonl"],
                 ["--filter", f"x={labels}", "--filter", f"x={labels}"],
                 ["--audit", str(tmp_path / "missing.csv"), "--audit-key", str(key)]):
        with pytest.raises(SystemExit):
            sm.main(["--labels", str(labels), "--key", str(key), *argv])
    assert not results.exists()                                     # nothing written for a refused input
