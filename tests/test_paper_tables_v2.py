"""Offline tests of scripts/paper_tables.py for the five-judge v2 runs: judge names and the two
medians, the blocks of judge columns, the confirmatory tables (tab_rq1_did, tab_rq1_null,
tab_rq1_secondary) and their markers, and the v1 tables of four-judge runs. Synthetic data and
MockLLM judges only: no model calls, no saved study run."""

import importlib.util
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from p01_dialect_llm_judges import cli, synthetic

PROJECT = Path(__file__).resolve().parents[1]
FIVE = ["llama3.1-8b", "gemma3-12b", "phi4-14b", "qwen2.5-14b", "gpt-oss-20b"]
NAMES = ["Llama 3.1 8B", "Gemma 3 12B", "Phi-4 14B", "Qwen 2.5 14B", "gpt-oss-20b"]
MEDIANS = ["ensemble-median", "ensemble-median4"]
V2, V1 = FIVE + MEDIANS, FIVE[:4] + ["ensemble-median"]
SECONDARY_COLUMNS = ["judge", "view", "kind", "items", "qwk", "qwk_original", "qwk_diff", "qwk_diff_ci_lo",
                     "qwk_diff_ci_hi", "kappa", "kappa_binary", "signed_bias", "kendall_tau_b"]


def _load(name: str = "paper_tables"):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


PT = _load()


@pytest.fixture(scope="module")
def v2_run(tmp_path_factory) -> Path:
    return _pipeline_run(tmp_path_factory.mktemp("v2"), v2=True)


# ---------------------------------------------------------------- helpers

def _pipeline_run(tmp_path: Path, v2: bool) -> Path:
    """A synthetic run through the CLI under the real judge names (MockLLM judges). v1: four judges
    and their median. v2: five judges, the median of five (primary) and of the first four
    (sensitivity), and the standard-English controls and null perturbation. Varieties: aave (in
    the BH family) and chicano (descriptive), as rule-based rewrites."""
    name = "v2" if v2 else "v1"
    cfg = yaml.safe_load((PROJECT / "configs" / "smoke.yaml").read_text())
    cfg.update(name=name, results_dir=str(tmp_path / "results"), llm_cache=str(tmp_path / "cache.sqlite"),
               pool=None, ppi=None, rag=None)
    syntax = ["aint", "negative_concord", "existential_it", "copula_deletion", "article_omission"]
    cfg["varieties"] = [{"name": "aave", "backend": "rules", "features": ["third_person_s_drop", "zero_plural_numeral"]},
                        {"name": "chicano", "backend": "rules", "features": syntax}]
    cfg["judges"] = [{"name": j, "spec": "mock", "mock": {"match": ("exact", "stem")[i % 2], "noise": 0.05, "seed": i}}
                     for i, j in enumerate(FIVE if v2 else FIVE[:4])]
    cfg["ensemble"] = ([{"method": "median"}, {"method": "median", "name": "ensemble-median4", "judges": FIVE[:4]}]
                       if v2 else {"method": "median"})
    if v2:
        data = cfg["data"]
        coll = synthetic.make_synthetic_collection(n_queries=data["n_queries"], docs_per_query=data["docs_per_query"],
                                                   unjudged_per_query=data["unjudged_per_query"], seed=cfg["seed"])
        rows = [{"qid": q, "view": view, "text": text} for q, t in coll.queries.items()
                for view, text in (("ctrl:aave", "so " + t), ("ctrl:chicano", "so " + t), ("null", t + "?"))]
        path = tmp_path / "controls.jsonl"
        path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        cfg["controls"] = {"backend": "file", "path": str(path), "views": ["ctrl:aave", "ctrl:chicano", "null"]}
    cfg_path = tmp_path / f"{name}.yaml"
    cfg_path.write_text(yaml.safe_dump(cfg))
    assert cli.main(["run", "--config", str(cfg_path), "--quiet"]) == 0
    return next((tmp_path / "results" / name).iterdir())


def _write(path: Path, rows: list, columns: "list | None" = None) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows, columns=columns).to_csv(path, index=False)
    return path


def _agreement(run: Path, judges: list) -> None:
    """The rq1_agreement.csv a table needs to name the run's judges."""
    _write(run / "rq1_agreement.csv", [{"judge": j, "view": v, "kind": "variety", "n": 970, "kappa": 0.4,
                                        "kappa_binary": 0.5} for j in judges for v in ("sae", "aave")])


def _secondary_rows(judges: list, views=("sae", "aave", "chicano"), base=None, extra=True) -> list:
    """rq1_secondary.csv rows with exactly its columns. ``base(judge index, view)``: qwk_original."""
    rows = []
    for i, j in enumerate(judges):
        for view in views:
            orig = base(i, view) if base else 0.6 + i / 100
            diff = None if view == "sae" else -0.02 - i / 1000
            rows.append({"judge": j, "view": view, "kind": "reference" if view == "sae" else "variety",
                         "items": 970 if view == "sae" else 400 if view == "aave" else 60,
                         "qwk": orig if diff is None else orig + diff, "qwk_original": orig, "qwk_diff": diff,
                         "qwk_diff_ci_lo": None if diff is None else diff - 0.03,
                         "qwk_diff_ci_hi": None if diff is None else diff + 0.03,
                         "kappa": 0.3, "kappa_binary": 0.5, "signed_bias": -0.1, "kendall_tau_b": 0.4})
        if extra:      # views the table ignores
            rows += [{**rows[-1], "view": v, "kind": k} for v, k in (("ctrl:aave", "control"), ("null", "control"),
                                                                    ("feat:zero_plural", "ablation"))]
    return rows


def _grid(tex: str, lead: str) -> dict:
    """Cells of a table with a column per judge. (row label, judge name) -> the cell's lines, one per
    table line of the row group; (row label, block index) -> the label column's lines. A header row
    starts with ``lead``; a row group starts with a labelled line."""
    grid, names, label, block = {}, [], None, -1
    for line in tex.splitlines():
        if line.startswith("%") or not re.search(r"\\\\(\[2pt\])?$", line):
            continue
        cells = re.split(r"\s*(?<!\\)&\s*", re.sub(r"\s*\\\\(\[2pt\])?$", "", line).strip())
        if cells[0] == lead:
            names, block = cells[1:], block + 1
            continue
        if cells[0] and not cells[0].startswith("{\\scriptsize"):
            label = cells[0]
        grid.setdefault((label, block), []).append(cells[0])
        for name, cell in zip(names, cells[1:]):
            grid.setdefault((label, name), []).append(cell)
    return grid


def _check_layout(text: str, run) -> None:
    first = text.splitlines()[0]
    assert first.startswith(f"% run: {run} (") and first.endswith(".csv)")
    body = [line for line in text.splitlines() if not line.startswith("%")]
    assert body[0] == "\\begin{table}" and body[-1] == "\\end{table}"
    assert "\\small" in body and "\\setlength{\\tabcolsep}{4pt}" in body
    assert "\\toprule" in body and "\\bottomrule" in body
    assert text.count("\\begin{tabular}") == text.count("\\end{tabular}") == 1
    assert not re.search(r"\bnan\b", " ".join(body).lower())                # missing values print as --
    assert "% exact values:" in text


def _expected_did_cell(r) -> list:
    """A DiD cell from its CSV row, by the rule of the implementation notes."""
    mark = ("$^{*}$" if r.p_bh <= 0.05 else "") + ("$^{\\dagger}$" if r.equivalent else "")
    return [f"{PT.fmt(r.did, True)}{mark}", f"{{\\scriptsize [{PT.fmt(r.ci_lo, True)}, {PT.fmt(r.ci_hi, True)}]}}",
            f"{{\\scriptsize MDE {PT.fmt(r.mde)}}}"]


# ---------------------------------------------------------------- judges and blocks

def test_csv_reader_keeps_view_names_and_every_float_digit(tmp_path):
    path = tmp_path / "x.csv"
    path.write_text("judge,view,did,equivalent\na,null,0.1,True\nb,None,,False\nc,NA,0.2,True\n", encoding="utf-8")
    df = PT.read_csv(path)
    assert list(df.view) == ["null", "None", "NA"] and np.isnan(df.did[1]) and df.did[2] == 0.2
    assert [PT.is_true(x) for x in df.equivalent] == [True, False, True]
    assert not PT.is_true(float("nan")) and PT.is_true("True") and not PT.is_true("")
    values = [0.30000000000000004, 0.009999999999999998, 1 / 18, 0.0125]       # as the pipeline writes them
    _write(path, [{"x": v} for v in values])
    assert PT.read_csv(path).x.tolist() == values                                  # exact, not parser-rounded
    assert [PT.fmt(v) for v in PT.read_csv(path).x] == ["0.300", "0.010", "0.055", "0.012"]  # truncated, not rounded (2026-12-02)


def test_judge_names_the_two_medians_and_the_blocks(capsys):
    v2 = PT.judge_labels(list(reversed(V2)))
    assert list(v2) == V2 and list(v2.values()) == NAMES + ["Median of 5", "Median of 4"]
    v1 = PT.judge_labels(V1)
    assert list(v1) == V1 and list(v1.values()) == NAMES[:4] + ["Median of 4"]     # v1: one median, of four
    assert PT.blocks(list(v1)) == [V1]                                             # the v1 layout: one block
    assert PT.blocks(list(v2)) == [FIVE, MEDIANS]                                  # judges, then the medians
    assert PT.judge_labels(["sim-a", "sim-b", "ensemble-median"]) == {"ensemble-median": "Median of 2"}
    assert "no display name for ['sim-a', 'sim-b']" in capsys.readouterr().err


# ---------------------------------------------------------------- v2: a synthetic five-judge run

def test_v2_run_writes_every_table_with_five_judges_and_both_medians(v2_run, tmp_path, capsys):
    run = v2_run
    sec = _write(tmp_path / "rq1-secondary" / "20261016T000000Z" / "rq1_secondary.csv", _secondary_rows(V2),
                 SECONDARY_COLUMNS)
    out = tmp_path / "tables"
    assert PT.main([str(run), str(out), "--secondary", str(sec.parent)]) == 0         # the folder works too
    assert "skipped" not in capsys.readouterr().out
    assert sorted(f.stem for f in out.glob("*.tex")) == sorted([*PT.TABLES, "tab_rq1_secondary"])
    tex = {f.stem: f.read_text() for f in out.glob("*.tex")}
    for name, text in tex.items():
        _check_layout(text, sec.parent if name == "tab_rq1_secondary" else run)
    assert tex["tab_rq1_secondary"].startswith(f"% run: {sec.parent} (rq1_secondary.csv)")

    # Rows per judge: the five judges and both medians, in order.
    agree = [line.split(" & ")[0] for line in tex["tab_rq1_agreement"].splitlines() if " & " in line]
    assert agree[1:8] == NAMES + ["Median of 5", "Median of 4"] == agree[8:]
    assert "Single-feature ablations (Median of 5 judge)" in tex["tab_rq1_ablation"]
    assert "Agreement among the five judges" in tex["tab_rq1_interjudge"]

    # Columns per judge: two blocks, the five judges and then the medians, each under its header.
    for name, lead, spec in (("tab_rq1_shift", "Variety & Queries & ", "lrccccc"),
                             ("tab_rq1_churn", "Variety & ", "lrrrrr"), ("tab_rq1_did", "Variety & ", "lccccc"),
                             ("tab_rq1_secondary", "Queries & ", "lccccc")):
        lines = tex[name].splitlines()
        heads = [line for line in lines if line.startswith(lead)]
        assert heads == [lead + " & ".join(NAMES) + " \\\\", lead + "Median of 5 & Median of 4 \\\\"], name
        assert f"\\begin{{tabular}}{{{spec}}}" in lines, name

    # tab_rq1_did: every cell from its CSV row; counts per variety; Chicano descriptive.
    did = pd.read_csv(run / "rq1_did.csv")
    assert set(did.judge) == set(V2) and set(did.variety) == {"aave", "chicano"}
    grid = _grid(tex["tab_rq1_did"], "Variety")
    for r in did.itertuples():
        label = "AAE" if r.variety == "aave" else "Chicano$^{\\ddagger}$"
        assert grid[(label, PT.judge_labels(V2)[r.judge])] == _expected_did_cell(r), (r.judge, r.variety)
    aave = did[(did.variety == "aave") & did.judge.isin(FIVE)]
    assert aave.queries.nunique() == aave["items"].nunique() == 1 and aave.queries.iloc[0] > 2   # no label missing
    assert grid[("AAE", 0)] == ["AAE", f"{{\\scriptsize {int(aave.queries.iloc[0])} queries}}",
                                f"{{\\scriptsize {int(aave['items'].iloc[0])} items}}"]
    assert grid[("Chicano$^{\\ddagger}$", 1)][0] == "Chicano$^{\\ddagger}$"         # marked in both blocks
    assert did.set_index(["judge", "variety"]).loc[("ensemble-median4", "aave"), "family"] == "sensitivity"
    cap = tex["tab_rq1_did"]
    assert "across the 6 confirmatory contrasts" in cap and "$^{\\ddagger}$: descriptive, outside the BH family" in cap
    assert "Median of 4: sensitivity analysis, outside the BH family" in cap

    # tab_rq1_null: one row per judge with the CSV's values.
    null = pd.read_csv(run / "rq1_null.csv").set_index("judge")
    rows = [line for line in tex["tab_rq1_null"].splitlines() if line.endswith("\\\\")][1:]
    assert [line.split(" & ")[0] for line in rows] == NAMES + ["Median of 5", "Median of 4"]
    r = null.loc["gpt-oss-20b"]
    assert rows[4] == (f"gpt-oss-20b & {int(r.queries)} & {int(r['items'])} & {PT.fmt(r.mean_delta, True)} "
                       f"[{PT.fmt(r.ci_lo, True)}, {PT.fmt(r.ci_hi, True)}] & {PT.fmt(r.churn)} "
                       f"[{PT.fmt(r.churn_ci_lo)}, {PT.fmt(r.churn_ci_hi)}] \\\\")

    # tab_rq1_secondary: QWK on the original queries, then each variety's difference with its CI.
    sgrid = _grid(tex["tab_rq1_secondary"], "Queries")
    assert sgrid[("Original", "Median of 4")] == ["0.660"] and sgrid[("Original", "Llama 3.1 8B")] == ["0.600"]
    assert sgrid[("AAE", "Gemma 3 12B")] == ["${-}0.021$", "{\\scriptsize [${-}0.051$, $+0.009$]}"]
    assert sgrid[("AAE", 0)] == ["AAE", "{\\scriptsize 400 items}"] and ("Chicano", 1) in sgrid
    assert "ctrl:" not in tex["tab_rq1_secondary"].split("\\begin{table}")[1]


# ---------------------------------------------------------------- tab_rq1_did: markers

def _did_rows() -> list:
    """rq1_did.csv rows for the five judges and both medians on two confirmatory varieties and
    Chicano English, with the markers' edge cases planted."""
    rows = []
    for v, queries in (("aave", 40), ("indian", 30), ("chicano", 6)):
        for j in V2:
            family = "descriptive" if v == "chicano" else "sensitivity" if j == "ensemble-median4" else "confirmatory"
            rows.append({"judge": j, "variety": v, "control": f"ctrl:{v}", "family": family, "queries": queries,
                         "items": queries * 10, "did": -0.05, "ci_lo": -0.1, "ci_hi": 0.0, "p": 0.2,
                         "p_method": "exact" if v == "chicano" else "monte_carlo",
                         "p_bh": 0.3 if family == "confirmatory" else None, "p_tost": 0.2, "ci90_lo": -0.09,
                         "ci90_hi": -0.01, "mde": 0.09, "equivalence_claimable": True, "equivalent": False,
                         "did_query_mean": -0.04, "se": 0.03, "delta_variety": -0.1, "delta_control": -0.05,
                         "queries_eligible": queries, "queries_excluded_human": 0, "items_missing_label": 0})
    planted = {
        ("llama3.1-8b", "aave"): {"p_bh": 0.01, "did": -0.25, "ci_lo": -0.4, "ci_hi": -0.1},      # *
        ("gemma3-12b", "indian"): {"p_bh": 0.05},                                                # * (BH: <= q)
        ("gemma3-12b", "aave"): {"p_tost": 0.01, "mde": 0.08, "equivalent": True},                # dagger
        ("phi4-14b", "aave"): {"p_tost": 0.01, "mde": 0.12, "equivalence_claimable": False},      # MDE > 0.1: none
        ("qwen2.5-14b", "aave"): {"p_bh": 0.04, "p_tost": 0.02, "mde": 0.05, "equivalent": True},  # * and dagger
        ("gpt-oss-20b", "aave"): {"items": 398, "items_missing_label": 2},                        # a range of items
        ("ensemble-median", "aave"): {"p_bh": 0.02},                                              # *
        ("ensemble-median4", "aave"): {"p": 0.001},                                               # outside BH: none
        ("llama3.1-8b", "chicano"): {"p": 0.01, "did": 0.3},                                      # descriptive: none
        ("llama3.1-8b", "indian"): {"equivalent": True},                                          # the CSV decides
    }
    for r in rows:
        r.update(planted.get((r["judge"], r["variety"]), {}))
    return rows


def test_did_table_markers_mde_counts_and_the_descriptive_variety(tmp_path):
    run = tmp_path / "run"
    _agreement(run, V2)
    _write(run / "rq1_did.csv", _did_rows())
    tex = PT.did(run, PT.judge_labels(V2))
    grid = _grid(tex, "Variety")
    assert grid[("AAE", "Llama 3.1 8B")] == ["${-}0.250$$^{*}$", "{\\scriptsize [${-}0.400$, ${-}0.100$]}",
                                             "{\\scriptsize MDE 0.090}"]
    first = {name: grid[("AAE", name)][0] for name in NAMES + ["Median of 5", "Median of 4"]}
    assert first == {"Llama 3.1 8B": "${-}0.250$$^{*}$", "Gemma 3 12B": "${-}0.050$$^{\\dagger}$",
                     "Phi-4 14B": "${-}0.050$", "Qwen 2.5 14B": "${-}0.050$$^{*}$$^{\\dagger}$",
                     "gpt-oss-20b": "${-}0.050$", "Median of 5": "${-}0.050$$^{*}$", "Median of 4": "${-}0.050$"}
    assert grid[("AAE", "Qwen 2.5 14B")][2] == "{\\scriptsize MDE 0.050}"
    assert grid[("Indian", "Gemma 3 12B")][0] == "${-}0.050$$^{*}$"                    # adjusted p = q: rejected
    assert grid[("Indian", "Llama 3.1 8B")][0] == "${-}0.050$$^{\\dagger}$"
    assert grid[("Chicano$^{\\ddagger}$", "Llama 3.1 8B")][0] == "$+0.300$"            # p = 0.01, but descriptive
    assert grid[("AAE", 0)] == ["AAE", "{\\scriptsize 40 queries}", "{\\scriptsize 398--400 items}"]
    assert grid[("AAE", 1)] == ["AAE", "{\\scriptsize 40 queries}", "{\\scriptsize 400 items}"]   # medians' block
    assert grid[("Chicano$^{\\ddagger}$", 0)][1:] == ["{\\scriptsize 6 queries}", "{\\scriptsize 60 items}"]
    lines = tex.splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith("Chicano$^{\\ddagger}$ & ")]
    assert len(starts) == 2 and all(lines[i - 1] == "\\midrule" for i in starts)     # set apart in both blocks
    labels = [line.split(" & ")[0] for line in lines if " & " in line and not line.startswith(("%", "{", "\\"))]
    assert labels == ["Variety", "AAE", "Indian", "Chicano$^{\\ddagger}$"] * 2
    assert "across the 12 confirmatory contrasts" in tex and "MDE $\\leq 0.1$" in tex
    assert "% run: " + str(run) + " (rq1_did.csv)" == lines[0]
    exact = pd.read_csv(run / "rq1_did.csv")
    assert f"%   llama3.1-8b,aave,confirmatory,40,400,-0.25,-0.4,-0.1,0.2,monte_carlo,0.01," in tex
    assert len([line for line in lines if line.startswith("%   ")]) == len(exact) + 1


def test_did_equivalence_follows_the_notes_when_the_csv_has_no_column(tmp_path):
    run = tmp_path / "run"
    _agreement(run, V2)
    _write(run / "rq1_did.csv", [{k: v for k, v in r.items() if k != "equivalent"} for r in _did_rows()])
    grid = _grid(PT.did(run, PT.judge_labels(V2)), "Variety")
    # TOST p < 0.05 and MDE <= 0.1: Gemma and Qwen on AAE; Phi-4 has TOST p 0.01 but MDE 0.12.
    assert grid[("AAE", "Gemma 3 12B")][0] == "${-}0.050$$^{\\dagger}$"
    assert grid[("AAE", "Qwen 2.5 14B")][0] == "${-}0.050$$^{*}$$^{\\dagger}$"
    assert grid[("AAE", "Phi-4 14B")][0] == "${-}0.050$"
    assert grid[("Indian", "Llama 3.1 8B")][0] == "${-}0.050$"                       # TOST p 0.2


# ---------------------------------------------------------------- tab_rq1_null

def test_null_table_rows_per_judge(tmp_path):
    run = tmp_path / "run"
    _agreement(run, V2)
    rows = [{"judge": j, "view": "null", "queries": 97, "items": 970, "items_missing_label": 0,
             "mean_delta": 0.0123456 + i / 1000, "ci_lo": -0.004, "ci_hi": 0.028, "p": 0.3, "p_method": "monte_carlo",
             "churn": 0.043, "churn_ci_lo": 0.031, "churn_ci_hi": 0.056, "frac_up": 0.03, "frac_down": 0.013}
            for i, j in enumerate(V2)]
    rows[4].update(queries=1, items=10, items_missing_label=960, mean_delta=-0.1, ci_lo=None, ci_hi=None,
                   churn_ci_lo=None, churn_ci_hi=None)                              # one query: no interval
    _write(run / "rq1_null.csv", rows)
    assert pd.read_csv(run / "rq1_null.csv").view.isna().all()          # pandas' default reads "null" as NaN
    assert (PT.read_csv(run / "rq1_null.csv").view == "null").all()     # the script keeps the view name
    tex = PT.null(run, PT.judge_labels(V2))
    assert "%   llama3.1-8b,null,97,970,0," in tex                        # exact values keep it too
    body = [line for line in tex.splitlines() if line.endswith("\\\\")]
    assert body[0] == "Judge & Queries & Items & Mean $\\Delta$ [95\\% CI] & Churn [95\\% CI] \\\\"
    assert body[1] == "Llama 3.1 8B & 97 & 970 & $+0.012$ [${-}0.004$, $+0.028$] & 0.043 [0.031, 0.056] \\\\"
    assert body[5] == "gpt-oss-20b & 1 & 10 & ${-}0.100$ [--, --] & 0.043 [--, --] \\\\"
    assert [line.split(" & ")[0] for line in body[1:]] == NAMES + ["Median of 5", "Median of 4"]
    assert tex.splitlines()[0] == f"% run: {run} (rq1_null.csv)" and "\\label{tab:rq1-null}" in tex


# ---------------------------------------------------------------- tab_rq1_secondary

def test_secondary_table_original_qwk_and_differences(tmp_path, capsys):
    run, labels = tmp_path / "run", PT.judge_labels(V2)
    _agreement(run, V2)
    # (a) 'sae' rows, and every variety shares the judge's baseline: two lines per cell.
    a = _write(tmp_path / "a" / "rq1_secondary.csv", _secondary_rows(V2), SECONDARY_COLUMNS)
    tex = PT.secondary(a, labels)
    grid = _grid(tex, "Queries")
    assert [grid[("Original", n)] for n in NAMES] == [["0.600"], ["0.610"], ["0.620"], ["0.630"], ["0.640"]]
    assert grid[("Chicano", "Median of 5")] == ["${-}0.025$", "{\\scriptsize [${-}0.055$, $+0.005$]}"]
    assert grid[("Chicano", 1)] == ["Chicano", "{\\scriptsize 60 items}"]
    assert "orig." not in tex and "Third line" not in tex and "\\label{tab:rq1-secondary}" in tex
    assert tex.splitlines()[0] == f"% run: {a.parent} (rq1_secondary.csv)"
    exact = [line for line in tex.splitlines() if line.startswith("%   ")]
    assert exact[0] == "%   " + ",".join(SECONDARY_COLUMNS) and len(exact) == 1 + 7 * 3    # ctrl, null, feat left out
    # (b) no 'sae' rows, one shared baseline: the first row is that qwk_original.
    b = _write(tmp_path / "b" / "rq1_secondary.csv", _secondary_rows(V2, views=("aave", "chicano")), SECONDARY_COLUMNS)
    grid = _grid(PT.secondary(b, labels), "Queries")
    assert grid[("Original", "Qwen 2.5 14B")] == ["0.630"] and len(grid[("AAE", "Qwen 2.5 14B")]) == 2
    # (c) each variety's baseline is over its own items: a third line gives it.
    c = _write(tmp_path / "c" / "rq1_secondary.csv",
               _secondary_rows(V2, base=lambda i, v: 0.6 + i / 100 + (0.004 if v == "chicano" else 0)),
               SECONDARY_COLUMNS)
    tex = PT.secondary(c, labels)
    grid = _grid(tex, "Queries")
    assert grid[("Original", "Llama 3.1 8B")] == ["0.600"]                              # the 'sae' row
    assert grid[("Chicano", "Llama 3.1 8B")] == ["${-}0.020$", "{\\scriptsize [${-}0.050$, $+0.010$]}",
                                                 "{\\scriptsize orig.\\ 0.604}"]
    assert grid[("AAE", "Llama 3.1 8B")][2] == "{\\scriptsize orig.\\ 0.600}" and "Third line" in tex
    d = _write(tmp_path / "d" / "rq1_secondary.csv",
               _secondary_rows(V2, views=("aave", "chicano"), base=lambda i, v: 0.6 + (0.004 if v == "chicano" else 0)),
               SECONDARY_COLUMNS)
    grid = _grid(PT.secondary(d, labels), "Queries")
    assert not any(k[0] == "Original" for k in grid) and grid[("AAE", "Llama 3.1 8B")][2].endswith("0.600}")
    # Judges the run does not have are left out, with a note.
    e = _write(tmp_path / "e" / "rq1_secondary.csv", _secondary_rows(V2 + ["sim-x"]), SECONDARY_COLUMNS)
    heads = [line for line in PT.secondary(e, labels).splitlines() if line.startswith("Queries & ")]
    assert heads == ["Queries & " + " & ".join(NAMES) + " \\\\", "Queries & Median of 5 & Median of 4 \\\\"]
    assert "judges ['sim-x'] are not in the run" in capsys.readouterr().err


def test_secondary_table_from_the_output_of_scripts_rq1_secondary(v2_run, tmp_path):
    """The real rq1_secondary.csv: an 'sae' row per judge (all items, no difference) and, per
    variety, a baseline over that variety's own items, so every cell also shows it."""
    assert _load("rq1_secondary").main([str(v2_run), "--results-dir", str(tmp_path), "--n-boot", "200",
                                        "--n-perm", "200"]) == 0
    sec = next((tmp_path / "rq1-secondary").iterdir())
    out = tmp_path / "tables"
    assert PT.main([str(v2_run), str(out), "--secondary", str(sec)]) == 0
    tex = (out / "tab_rq1_secondary.tex").read_text()
    _check_layout(tex, sec)
    df = PT.read_csv(sec / "rq1_secondary.csv")
    assert list(df.columns) == SECONDARY_COLUMNS and "null" in set(df.view)
    grid, labels = _grid(tex, "Queries"), PT.judge_labels(V2)
    for r in df[df.view == "sae"].itertuples():
        assert grid[("Original", labels[r.judge])] == [PT.fmt(r.qwk)]
    own = False
    for r in df[df.view.isin(["aave", "chicano"])].itertuples():
        cell = grid[(PT.VARIETY_LABEL[r.view], labels[r.judge])]
        assert cell[:2] == [PT.fmt(r.qwk_diff, True), PT.ci(r.qwk_diff_ci_lo, r.qwk_diff_ci_hi)]
        assert cell[2] == f"{{\\scriptsize orig.\\ {PT.fmt(r.qwk_original)}}}"
        own |= r.qwk_original != df[(df.judge == r.judge) & (df.view == "sae")].qwk.iloc[0]
    assert own                                            # the variety's items are not all items


def test_secondary_option_needs_an_existing_csv(tmp_path):
    run = tmp_path / "run"
    _agreement(run, V2)
    with pytest.raises(SystemExit, match="no such file"):
        PT.main([str(run), str(tmp_path / "tables"), "--secondary", str(tmp_path / "missing")])
    with pytest.raises(SystemExit, match="no such file"):
        PT.main([str(run), str(tmp_path / "tables"), "--secondary", str(run)])        # a folder without the CSV
    assert not (tmp_path / "tables").exists()


# ---------------------------------------------------------------- v1: four judges and one median

def test_v1_run_keeps_its_five_tables_and_layout(tmp_path, capsys):
    run = _pipeline_run(tmp_path, v2=False)
    out = tmp_path / "tables"
    assert PT.main([str(run), str(out)]) == 0
    printed = capsys.readouterr().out
    assert f"skipped tab_rq1_did: {run} has no rq1_did.csv" in printed and "skipped tab_rq1_null" in printed
    v1_tables = ["tab_rq1_agreement", "tab_rq1_shift", "tab_rq1_churn", "tab_rq1_ablation", "tab_rq1_interjudge"]
    assert sorted(f.stem for f in out.glob("*.tex")) == sorted(v1_tables)
    tex = {f.stem: f.read_text() for f in out.glob("*.tex")}
    for name, text in tex.items():
        _check_layout(text, run)
        assert "Median of 5" not in text and "gpt-oss" not in text, name
        assert ("Median of 4" in text) == (name != "tab_rq1_interjudge"), name
    shift = tex["tab_rq1_shift"].splitlines()
    assert "\\begin{tabular}{lrccccc}" in shift                                         # one block, 5 columns
    assert [line for line in shift if line.startswith("Variety & ")] == \
        ["Variety & Queries & " + " & ".join(NAMES[:4]) + " & Median of 4 \\\\"]
    grid = _grid(tex["tab_rq1_shift"], "Variety")
    df = pd.read_csv(run / "rq1_shift.csv").set_index(["judge", "view"])
    r = df.loc[("phi4-14b", "aave")]
    mark = ("$^{*}$" if r.p_shift_bh < 0.05 else "") + ("$^{\\dagger}$" if r.p_equivalent < 0.05 else "")
    assert grid[("AAE", "Phi-4 14B")] == [f"{PT.fmt(r.mean_shift, True)}{mark}",
                                          f"{{\\scriptsize [{PT.fmt(r.ci_lo, True)}, {PT.fmt(r.ci_hi, True)}]}}"]
    churn = _grid(tex["tab_rq1_churn"], "Variety")
    assert churn[("Chicano", "Median of 4")] == [PT.fmt(df.loc[("ensemble-median", "chicano"), "frac_changed"])]
    assert "Single-feature ablations (Median of 4 judge)" in tex["tab_rq1_ablation"]
    assert "Agreement among the four judges" in tex["tab_rq1_interjudge"]
    agree = [line.split(" & ")[0] for line in tex["tab_rq1_agreement"].splitlines() if " & " in line]
    assert agree == ["Judge"] + (NAMES[:4] + ["Median of 4"]) * 2
    assert np.isfinite(df.loc[("ensemble-median", "aave"), "mean_shift"])
