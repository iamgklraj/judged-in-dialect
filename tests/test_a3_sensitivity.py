"""Offline checks of scripts/a3_sensitivity.py, amendment 3's pre-specified sensitivity analysis
(docs/preregistration-amendment-3-2026-10-19.md, section 3): whether an amended run and its
as-registered run reach the same conclusions (BH decision and TOST classification per contrast).

Every input is synthetic and built here in tmp_path:
- RQ1 tables come from analysis.rq1_did and rq1_tables on a hand-made design with known labels;
- the amendment-2 and RQ2 tables are hand-made frames with the scripts' own columns.
No saved run is read and no model is called."""

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from p01_dialect_llm_judges import analysis, dialects
from p01_dialect_llm_judges.dialects import VariantRecord

PROJECT = Path(__file__).resolve().parents[1]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


a3 = _load("a3_sensitivity_script", PROJECT / "scripts" / "a3_sensitivity.py")
rm = _load("rq1_mitigation_script_for_a3", PROJECT / "scripts" / "rq1_mitigation.py")


def _csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, keep_default_na=False, na_values=[""])


# ---------------------------------------------------------------- a hand-made RQ1 design
# 8 queries x 4 passages (NIST grades 1, 2, 1, 2), six varieties that rewrite every query, each with a
# matched control. A label is the grade, moved by the variety's rewrite only.

QUERIES = [f"q{i}" for i in range(8)]
VARIETIES = ["aave", "indian", "singapore", "nigerian", "appalachian", "chicano"]
FAMILY = ("aave", "indian", "singapore", "nigerian", "appalachian")
GRADES = (1, 2, 1, 2)
PAIRS = [(q, f"{q}-d{k}", g) for q in QUERIES for k, g in enumerate(GRADES)]
JUDGES = ["phi4-14b", "qwen2.5-14b"]
EV = {"n_boot": 200, "n_perm": 200, "alpha": 0.05, "fdr_q": 0.05, "equivalence_margin": 0.1, "seed": 0,
      "rel_threshold": 2, "mde_power": 0.8, "exact_max_queries": 20}
MISSING_ITEM = ("qwen2.5-14b", "q0", "q0-d2", "aave")          # still missing after the amended retry
RETRY_ITEM = ("phi4-14b", "q1", "q1-d3", "ctrl:aave")         # a retry the amended run rejects


def views() -> dialects.Views:
    rec = []
    for i, q in enumerate(QUERIES):
        rec.append(VariantRecord(q, "sae", "reference", f"query {i}"))
        rec += [VariantRecord(q, v, "variety", f"{v} query {i}", changed=True) for v in VARIETIES]
        rec += [VariantRecord(q, f"ctrl:{v}", "control", f"the query {i}", changed=True) for v in VARIETIES]
    return dialects.Views(rec)


def registered_labels() -> dict:
    """Both judges: the rewrite costs passages 0 and 1 a grade, so DiD = -0.5 in every cell (significant,
    not equivalent)."""
    out = {}
    for j in JUDGES:
        lab = {}
        for q, d, g in PAIRS:
            k = int(d.rsplit("d", 1)[1])
            lab[(q, d, "sae")] = g
            for v in VARIETIES:
                lab[(q, d, v)] = g - (1 if k in (0, 1) else 0)
                lab[(q, d, f"ctrl:{v}")] = g
        out[j] = lab
    return out


def amended_labels() -> dict:
    """As registered, except what the rule changed: Qwen's AAE rewrites were all rejected and re-asked;
    the retries give the grade (DiD 0 there: not significant, and equivalent), one stays missing; and one
    of Phi-4's AAE controls loses its label (a retry the rule rejects)."""
    out = {j: dict(lab) for j, lab in registered_labels().items()}
    for q, d, g in PAIRS:
        out["qwen2.5-14b"][(q, d, "aave")] = g
    out["qwen2.5-14b"][MISSING_ITEM[1:]] = None
    out["phi4-14b"][RETRY_ITEM[1:]] = None
    return out


def did_table(labels: dict) -> pd.DataFrame:
    return analysis.rq1_did(labels, PAIRS, views(), EV, None, confirmatory_judges=JUDGES,
                            confirmatory_varieties=FAMILY)


def shift_table(labels: dict) -> pd.DataFrame:
    return analysis.rq1_tables(labels, PAIRS, views(), EV)[1]


def judgments(labels: dict, amended: bool) -> list:
    """judgments.jsonl rows. As registered every reply parsed at once, except RETRY_ITEM, whose first
    reply did not parse and whose retry did. Amended: the rejected first replies took the retry."""
    rows = []
    for j, lab in labels.items():
        for (q, d, v), label in lab.items():
            attempts, status = 1, "fallback"
            if (j, q, d, v) == RETRY_ITEM:
                attempts, status = 2, "cut_off" if amended else "ok"
            elif amended and j == "qwen2.5-14b" and v == "aave":
                attempts, status = 2, "cut_off" if label is None else "ok"
            rows.append({"judge": j, "qid": q, "docid": d, "view": v, "label": label, "status": status,
                         "attempts": attempts, "cached": True, "latency_s": 0.0, "stop_reason": "stop", "raw": "x"})
    return rows


def pipeline_cfg(name: str, cutoff: bool) -> dict:
    cfg = {"name": name, "seed": 0, "results_dir": "results",
           "judges": [{"name": j, "spec": f"ollama:{j}"} for j in JUDGES],
           "judge": {"prompt_file": "configs/prompts/umbrela_zeroshot_bing.txt", "temperature": 0.0, "max_tokens": 64,
                     "seed": 0, "parse_retries": 1},
           "evaluation": {"alpha": 0.05, "fdr_q": 0.05, "equivalence_margin": 0.1},
           "human_labels": "data/processed/trec-dl-2019-2020/meaning_check/human_labels.csv"}
    if cutoff:
        cfg["judge"]["cutoff_rule"] = True
    return cfg


def write_run(d: Path, cfg: dict, tables: dict, jsonl: "list | None" = None) -> Path:
    d.mkdir(parents=True)
    (d / "config.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    for name, df in tables.items():
        df.to_csv(d / name, index=False)
    if jsonl is not None:
        (d / "judgments.jsonl").write_text("".join(json.dumps(r) + "\n" for r in jsonl), encoding="utf-8")
    return d


def rq1_pair(tmp: Path) -> "tuple[Path, Path]":
    reg, am = registered_labels(), amended_labels()
    a = write_run(tmp / "full-rq1-v2-a3-human" / "20270101T000000Z", pipeline_cfg("full-rq1-v2-a3-human", True),
                  {"rq1_did.csv": did_table(am), "rq1_shift.csv": shift_table(am)}, judgments(am, True))
    r = write_run(tmp / "full-rq1-v2-human" / "20270101T000000Z", pipeline_cfg("full-rq1-v2-human", False),
                  {"rq1_did.csv": did_table(reg), "rq1_shift.csv": shift_table(reg)}, judgments(reg, False))
    return a, r


def run(tmp: Path, *pairs, extra=()) -> Path:
    argv = [x for a, r in pairs for x in ("--pair", str(a), str(r))]
    assert a3.main(argv + ["--results-dir", str(tmp / "out"), *extra]) == 0
    return sorted((tmp / "out" / "a3-sensitivity").iterdir())[-1]


# ---------------------------------------------------------------- RQ1 (pipeline runs)

def test_the_design_has_the_planted_change():
    reg, am = did_table(registered_labels()), did_table(amended_labels())
    r, a = reg.set_index(["judge", "variety"]), am.set_index(["judge", "variety"])
    assert (reg.family == "confirmatory").sum() == 10 and set(reg[reg.family == "descriptive"].variety) == {"chicano"}
    assert (r.loc[r.family == "confirmatory", "p_bh"] <= 0.05).all() and not r.equivalent.any()
    cell = a.loc[("qwen2.5-14b", "aave")]
    assert cell.did == 0 and cell.p_bh > 0.05 and cell.equivalent
    assert a.loc[("phi4-14b", "aave"), "did"] != r.loc[("phi4-14b", "aave"), "did"]      # an item fewer
    assert a.loc[("phi4-14b", "aave"), "p_bh"] <= 0.05 and not a.loc[("phi4-14b", "aave"), "equivalent"]


def test_rq1_agreement_per_contrast(tmp_path):
    a, r = rq1_pair(tmp_path)
    out = run(tmp_path, (a, r))
    detail = _csv(out / "a3_sensitivity.csv")
    did = detail[detail.table == "rq1_did.csv"].set_index(["key_judge", "key_variety"])
    conf = did[did.classified]
    assert len(conf) == 10 and set(conf.analysis) == {"RQ1: confirmatory DiD"}
    off = conf.loc[("qwen2.5-14b", "aave")]
    assert (off.bh_amended, off.bh_registered, off.same_bh) == (False, True, False)
    assert (off.tost_amended, off.tost_registered, off.same_tost) == (True, False, False)
    assert off.agree == False and off.estimate_amended == 0 and off.estimate_registered == -0.5  # noqa: E712
    assert conf.drop(("qwen2.5-14b", "aave")).agree.all()
    # an estimate that moved without changing a conclusion still agrees
    moved = conf.loc[("phi4-14b", "aave")]
    assert moved.estimate_difference != 0 and moved.agree == True and moved.n_amended == moved.n_registered - 1  # noqa: E712
    # Chicano English is outside the BH family: listed, not classified
    chicano = did.xs("chicano", level="key_variety")
    assert not chicano.classified.any() and chicano.agree.isna().all() and chicano.same_bh.isna().all()

    summary = _csv(out / "a3_summary.csv").set_index("analysis")
    row = summary.loc["RQ1: confirmatory DiD"]
    assert (row.contrasts, row.same_bh, row.bh_compared, row.same_tost, row.agree) == (10, 9, 10, 9, 9)
    assert row.class_compared == 0 and row.differ == "judge=qwen2.5-14b; variety=aave"
    assert summary.loc["RQ1: raw shift, varieties", "contrasts"] == 12


def test_cutoff_accounting(tmp_path):
    a, r = rq1_pair(tmp_path)
    acc = _csv(run(tmp_path, (a, r)) / "cutoff_accounting.csv").set_index(["judge", "view"])
    q = acc.loc[("qwen2.5-14b", "aave")]
    assert (q["items"], q.first_rejected, q.recovered, q.still_missing, q.label_changed) == (32, 32, 31, 1, 16)
    assert (q.missing_registered, q.missing_amended) == (0, 1)
    p = acc.loc[("phi4-14b", "ctrl:aave")]
    assert (p.first_rejected, p.retry_rejected, p.still_missing, p.missing_amended) == (0, 1, 1, 1)
    assert acc.unexpected_changes.sum() == 0
    total = acc.loc[("qwen2.5-14b", "(all)")]
    items = len(PAIRS) * (1 + 2 * len(VARIETIES))
    assert total["items"] == items and total.missing_share_amended == pytest.approx(1 / items)
    assert total.g1_flag == False and acc.loc[("qwen2.5-14b", "aave"), "g1_flag"] != True  # noqa: E712


def test_count_pairs_add_only_to_the_accounting(tmp_path):
    a, r = rq1_pair(tmp_path)
    am, reg = amended_labels(), registered_labels()
    m_a = write_run(tmp_path / "full-rq1-m1-a3" / "t", pipeline_cfg("full-rq1-m1-a3", True), {}, judgments(am, True))
    m_r = write_run(tmp_path / "full-rq1-m1" / "t", pipeline_cfg("full-rq1-m1", False), {}, judgments(reg, False))
    out = run(tmp_path, (a, r), extra=["--count", str(m_a), str(m_r)])
    acc = _csv(out / "cutoff_accounting.csv")
    assert set(acc.pair) == {1, 2} and acc[(acc.pair == 2) & (acc.view == "(all)")]["items"].tolist() == [416, 416]
    assert set(_csv(out / "a3_summary.csv").pair) == {1}
    assert str(m_a) not in (out / "tab_a3_sensitivity.tex").read_text()
    assert "cut-off accounting only" in (out / "summary.md").read_text()
    mit_a, mit_r = mitigation_pair(tmp_path / "m")
    with pytest.raises(SystemExit, match="needs two pipeline runs"):
        a3.main(["--pair", str(a), str(r), "--count", str(mit_a), str(mit_r), "--results-dir", str(tmp_path / "x")])


def test_a_change_on_an_untouched_item_is_flagged(tmp_path):
    a, r = rq1_pair(tmp_path)
    rows = [json.loads(line) for line in (a / "judgments.jsonl").read_text().splitlines()]
    for row in rows:
        if (row["judge"], row["qid"], row["docid"], row["view"]) == ("phi4-14b", "q3", "q3-d0", "sae"):
            row["label"] = 3
    (a / "judgments.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows), encoding="utf-8")
    out = run(tmp_path, (a, r))
    acc = _csv(out / "cutoff_accounting.csv").set_index(["judge", "view"])
    assert acc.loc[("phi4-14b", "sae"), "unexpected_changes"] == 1
    assert "Warning" in (out / "summary.md").read_text()


def test_the_latex_table(tmp_path):
    a, r = rq1_pair(tmp_path)
    out = run(tmp_path, (a, r), extra=["--tex", str(tmp_path / "paper" / "tables" / "tab_a3_sensitivity.tex")])
    tex = (out / "tab_a3_sensitivity.tex").read_text()
    assert tex == (tmp_path / "paper" / "tables" / "tab_a3_sensitivity.tex").read_text()
    lines = tex.splitlines()
    assert lines[0] == f"% run: {out} (a3_sensitivity.csv, a3_summary.csv)"
    assert f"% run: {a} (rq1_did.csv, rq1_shift.csv)" in lines and f"% run: {r} (rq1_did.csv, rq1_shift.csv)" in lines
    assert "% exact values:" in lines and "\\label{tab:a3-sensitivity}" in lines
    assert lines.count("\\begin{table}") == 1 and lines[-1] == "\\end{table}"
    row = next(x for x in lines if x.startswith("\\raggedright RQ1: confirmatory DiD &"))
    assert row == "\\raggedright RQ1: confirmatory DiD & 10 & 9 & 9 & -- & 9 & \\raggedright Qwen 2.5 14B, AAE \\tabularnewline"
    # special characters are escaped; feature views are typeset as code
    assert a3.tex_escape("a_b & 50%") == "a\\_b \\& 50\\%"
    assert a3.contrast_label("judge=ensemble-median; view=feat:zero_plural") == "Median, \\texttt{zero\\_plural}"
    assert a3.contrast_label("mitigation=M2; judge=phi4-14b; variety=ctrl:indian") == "M2, Phi-4 14B, control Indian"
    text = (out / "summary.md").read_text()
    assert "Contrasts whose conclusions differ" in text and "qwen2.5-14b" in text


# ---------------------------------------------------------------- the checks that the pair is a pair

def test_the_pair_must_be_amended_then_as_registered(tmp_path):
    a, r = rq1_pair(tmp_path)
    with pytest.raises(SystemExit, match="must have judge.cutoff_rule=true"):
        a3.main(["--pair", str(r), str(a), "--results-dir", str(tmp_path / "out")])
    cfg = yaml.safe_load((r / "config.yaml").read_text())
    cfg["judges"][0]["cutoff_rule"] = True                     # one judge of the registered run uses the rule
    (r / "config.yaml").write_text(yaml.safe_dump(cfg))
    with pytest.raises(SystemExit, match="must not use the cut-off rule"):
        a3.main(["--pair", str(a), str(r), "--results-dir", str(tmp_path / "out")])


def test_configs_must_match_apart_from_name_and_rule(tmp_path):
    a, r = rq1_pair(tmp_path)
    cfg = yaml.safe_load((r / "config.yaml").read_text())
    cfg.pop("human_labels")                                    # e.g. the original run, without human labels
    (r / "config.yaml").write_text(yaml.safe_dump(cfg))
    with pytest.raises(SystemExit, match="differ in \\['human_labels'\\]"):
        a3.main(["--pair", str(a), str(r), "--results-dir", str(tmp_path / "out")])
    out = run(tmp_path, (a, r), extra=["--allow-config-diff", "human_labels"])
    assert "accepted with --allow-config-diff: human_labels" in (out / "summary.md").read_text()


def test_the_design_and_the_contrasts_must_match(tmp_path):
    a, r = rq1_pair(tmp_path)
    did = _csv(r / "rq1_did.csv")
    did.loc[0, "queries_excluded_human"] = 3                   # other human labels
    did.to_csv(r / "rq1_did.csv", index=False)
    with pytest.raises(SystemExit, match="do not share the design"):
        a3.main(["--pair", str(a), str(r), "--results-dir", str(tmp_path / "out")])
    did.iloc[1:].to_csv(r / "rq1_did.csv", index=False)        # a contrast missing
    with pytest.raises(SystemExit, match="different contrasts"):
        a3.main(["--pair", str(a), str(r), "--results-dir", str(tmp_path / "out")])


def test_pairs_without_a_shared_table_or_of_two_kinds_are_refused(tmp_path):
    a, r = rq1_pair(tmp_path)
    for f in ("rq1_did.csv", "rq1_shift.csv"):
        (r / f).unlink()
    with pytest.raises(SystemExit, match="share no table"):
        a3.main(["--pair", str(a), str(r), "--results-dir", str(tmp_path / "out")])
    m_a, _ = mitigation_pair(tmp_path / "m")
    with pytest.raises(SystemExit, match="mitigation output but"):
        a3.main(["--pair", str(m_a), str(a), "--results-dir", str(tmp_path / "out")])


# ---------------------------------------------------------------- amendment 2 (rq1_mitigation outputs)

def robust_frame(changed: bool) -> pd.DataFrame:
    rows = []
    for j in JUDGES:
        for v in VARIETIES:
            sec = v in FAMILY
            sig = sec and not (changed and (j, v) == ("phi4-14b", "indian"))
            rows.append({**dict.fromkeys(rm.ROBUST_COLUMNS, np.nan), "judge": j, "variety": v,
                         "family": "secondary" if sec else "descriptive", "queries": 8, "did_p2": -0.5 if sig else -0.1,
                         "p_bh_p2": (0.01 if sig else 0.3) if sec else np.nan, "bh_significant_p2": sig if sec else None,
                         "equivalent_p2": False, "agree": (sig is True) if sec else None})
    return pd.DataFrame(rows, columns=rm.ROBUST_COLUMNS)


def effects_frame(changed: bool) -> pd.DataFrame:
    rows = []
    for m in ("M1", "M2"):
        for j in JUDGES:
            for v in VARIETIES:
                sec = v in FAMILY
                removes = changed and (m, j, v) == ("M2", "qwen2.5-14b", "nigerian")
                rows.append({**dict.fromkeys(rm.EFFECT_COLUMNS, np.nan), "mitigation": m, "judge": j, "variety": v,
                             "family": "secondary" if sec else "descriptive", "queries": 8, "effect": 0.4,
                             "p_bh": 0.01 if sec else np.nan, "rejects": True if sec else None,
                             "conclusion": ("removes" if removes else "reduces") if sec else "descriptive"})
    return pd.DataFrame(rows, columns=rm.EFFECT_COLUMNS)


def mitigation_pair(tmp: Path) -> "tuple[Path, Path]":
    dirs = {}
    for side, cutoff in (("amended", True), ("registered", False)):
        runs = {}
        for cond, name in (("standard", "full-rq1-v2"), ("M1", "full-rq1-m1"), ("M2", "full-rq1-m2"), ("P2", "full-rq1-p2")):
            src = write_run(tmp / "src" / side / name, pipeline_cfg(name + ("-a3" if cutoff else ""), cutoff), {})
            runs[cond] = str(src)
        cfg = {"runs": runs, "judges": JUDGES, "human_labels": "human_labels.csv", "n_boot": 200, "n_perm": 200,
               "seed": 0, "alpha": 0.05, "fdr_q": 0.05, "equivalence_margin": 0.1,
               "confirmatory_varieties": list(FAMILY), "kappa_cost": 0.05}
        dirs[side] = write_run(tmp / "rq1-mitigation" / side, cfg,
                               {"prompt_robustness.csv": robust_frame(cutoff), "mitigation_effects.csv": effects_frame(cutoff)})
    return dirs["amended"], dirs["registered"]


def test_mitigation_tables(tmp_path):
    assert {"judge", "variety", "family", "did_p2", "queries", "p_bh_p2", "bh_significant_p2", "equivalent_p2",
            "agree"} <= set(rm.ROBUST_COLUMNS)                 # the columns the script reads exist
    assert {"mitigation", "judge", "variety", "family", "effect", "queries", "p_bh", "rejects",
            "conclusion"} <= set(rm.EFFECT_COLUMNS)
    a, r = mitigation_pair(tmp_path)
    out = run(tmp_path, (a, r))
    summary = _csv(out / "a3_summary.csv").set_index("analysis")
    p2 = summary.loc["P2: second prompt"]
    assert (p2.contrasts, p2.same_bh, p2.same_tost, p2.same_class, p2.agree) == (10, 9, 10, 9, 9)
    assert p2.differ == "judge=phi4-14b; variety=indian"
    eff = summary.loc["M1, M2: mitigation effects"]
    assert (eff.contrasts, eff.same_bh, eff.tost_compared, eff.same_class, eff.agree) == (20, 20, 0, 19, 19)
    assert eff.differ == "mitigation=M2; judge=qwen2.5-14b; variety=nigerian"
    tex = (out / "tab_a3_sensitivity.tex").read_text()
    assert "M1, M2: mitigation effects & 20 & 20 & -- & 19 & 19 & \\raggedright M2, Qwen 2.5 14B, Nigerian \\tabularnewline" in tex
    assert not (out / "cutoff_accounting.csv").exists()


def test_mitigation_source_runs_are_checked(tmp_path):
    a, r = mitigation_pair(tmp_path)
    cfg = yaml.safe_load((a / "config.yaml").read_text())
    src = Path(cfg["runs"]["M1"])
    run_cfg = yaml.safe_load((src / "config.yaml").read_text())
    run_cfg["judge"].pop("cutoff_rule")
    (src / "config.yaml").write_text(yaml.safe_dump(run_cfg))
    with pytest.raises(SystemExit, match="its M1 run .* lacks the cut-off rule"):
        a3.main(["--pair", str(a), str(r), "--results-dir", str(tmp_path / "out")])


# ---------------------------------------------------------------- RQ2 gaps (pipeline runs) and several pairs

def gaps_frame(changed: bool) -> pd.DataFrame:
    rows = []
    for view in ("aave", "indian"):
        for system in ("bm25", "rr-minilm-ce"):
            for judge, cond in (("nist", "qrels"), ("nist", "qrels_condensed"), ("qwen2.5-14b", "judge_naive"),
                                ("qwen2.5-14b", "judge_sae_need")):
                flip = changed and (view, system, cond) == ("indian", "bm25", "judge_naive")
                rows.append({"view": view, "system": system, "judge": judge, "condition": cond, "queries": 90,
                             "ndcg_sae": 0.5, "ndcg_variant": 0.45, "gap": 0.05, "ci_lo": 0.01, "ci_hi": 0.09,
                             "p": 0.01, "p_bh": 0.2 if flip else 0.02})
    return pd.DataFrame(rows)


def test_rq2_gaps_and_several_pairs_in_one_table(tmp_path):
    rq1_a, rq1_r = rq1_pair(tmp_path / "rq1")
    g_a = write_run(tmp_path / "full-rq2-a3" / "t", pipeline_cfg("full-rq2-a3", True), {"rq2_gaps.csv": gaps_frame(True)})
    g_r = write_run(tmp_path / "full-rq2" / "t", pipeline_cfg("full-rq2", False), {"rq2_gaps.csv": gaps_frame(False)})
    out = run(tmp_path, (rq1_a, rq1_r), (g_a, g_r))
    summary = _csv(out / "a3_summary.csv").set_index("analysis")
    assert set(summary.pair) == {1, 2}
    naive = summary.loc["RQ2: gaps, judge, run's query"]
    assert (naive.contrasts, naive.same_bh, naive.agree, naive.tost_compared) == (4, 3, 3, 0)
    assert naive.differ == "view=indian; system=bm25; judge=qwen2.5-14b; condition=judge_naive"
    assert summary.loc["RQ2: gaps, NIST labels", "agree"] == 4
    tex = (out / "tab_a3_sensitivity.tex").read_text()
    assert "Qwen 2.5 14B, Indian, \\texttt{bm25}" in tex
    assert f"% run: {g_a} (rq2_gaps.csv)" in tex and f"% run: {rq1_a} (rq1_did.csv, rq1_shift.csv)" in tex
    acc = _csv(out / "cutoff_accounting.csv")
    assert set(acc.pair) == {1}                                # only the pair with judgments.jsonl
    # one pair whose every row is classified (boolean columns without a missing value)
    alone = _csv(run(tmp_path / "alone", (g_a, g_r)) / "a3_summary.csv").set_index("analysis")
    assert alone.loc["RQ2: gaps, judge, run's query", "agree"] == 3 and alone["contrasts"].sum() == 16
    assert alone.loc["RQ2: gaps, judge, run's query", "differ"] == naive.differ


def test_decision_cells_read_back_from_csv():
    assert [a3.as_bool(x) for x in (True, "True", "false", "", None, float("nan"), "maybe")] == \
        [True, True, False, None, None, None, None]
    assert a3.same(None, None) is None and a3.same(True, None) is False and a3.same(False, False) is True
    spec = next(t for t in a3.TABLES if t.file == "rq1_did.csv")
    row = pd.Series({"p_bh": 0.05, "p_tost": 0.01, "mde": 0.2, "family": "confirmatory"})
    ev = {"fdr_q": 0.05, "alpha": 0.05, "margin": 0.1}
    assert a3.bh_decision(spec, row, ev) is True               # BH rejects at p_bh <= q
    assert spec.tost(row, ev) is False                         # no 'equivalent' column: TOST p and MDE <= margin
    assert spec.tost(pd.Series({"p_tost": 0.01, "mde": 0.05}), ev) is True
