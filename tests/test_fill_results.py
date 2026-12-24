"""scripts/fill_results.py on synthetic run folders, and a syntax check of scripts/postlabel.sh."""

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import fill_results  # noqa: E402

V = ["aave", "indian", "singapore", "nigerian", "appalachian", "chicano"]


def _csv(folder: Path, name: str, rows: list) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(folder / name, index=False)


def _fixture(tmp: Path) -> dict:
    r = {k: tmp / "results" / k.lower() / "20270101T000000Z" for k in
         ("MC_RUN", "V2A3", "SEC", "MITA3", "NULLA3", "GAPA3", "SEL", "RQ2A3", "A3S")}
    _csv(r["MC_RUN"], "changed_share.csv",
         [{"kind": "variety", "variety": x, "labelled": 10, "changed": 1, "share_changed": 0.12345,
           "ci_lo": 0.01, "ci_hi": 0.5} for x in V + ["all"]])
    _csv(r["MC_RUN"], "confirmatory.csv", [{"variety": "all", "family": "", "confirmatory_pairs": 40, "excluded": 3}])
    _csv(r["MC_RUN"], "kappa.csv", [{"comparison": c, "method": m, "items": 100, "agreement": 0.9, "kappa": 0.7779,
                                     "ci_lo": 0.6, "ci_hi": 0.8, "n_boot": 10, "boot_undefined": 0, "seed": 0}
                                    for c in ("volunteer", "audit") for m in ("unsure_as_category", "unsure_dropped")])
    did = [{"judge": j, "variety": x, "family": "confirmatory" if x != "chicano" else "descriptive",
            "did": -0.0129 if x == "aave" else 0.05, "ci_lo": -0.1, "ci_hi": 0.1,
            "p_bh": 0.01 if x == "aave" else 0.5, "mde": 0.2, "equivalent": x == "indian", "items_missing_label": 1}
           for j in ("ensemble-median", "qwen2.5-14b") for x in V]
    _csv(r["V2A3"], "rq1_did.csv", did)
    _csv(r["V2A3"], "rq1_null.csv", [{"judge": "ensemble-median", "view": "null", "mean_delta": 0.00097, "churn": 0.11}])
    _csv(r["SEC"], "rq1_secondary.csv", [{"judge": "ensemble-median", "view": x, "kind": "variety", "qwk_diff": 0.01}
                                         for x in V])
    _csv(r["MITA3"], "mitigation_effects.csv", [{"mitigation": m, "judge": "j", "variety": "aave", "rejects": True,
                                                 "removes": False} for m in ("M1", "M2")])
    _csv(r["MITA3"], "prompt_robustness.csv", [{"judge": "j", "variety": "aave", "agree": True}])
    _csv(r["NULLA3"], "rq2_rank_correlation.csv", [{"judge": "j", "view": x, "tau_vs_nist": t}
                                                    for x, t in (("sae", 0.99), ("aave", 0.8), ("null", 0.9))])
    _csv(r["GAPA3"], "rq2_gaps.csv", [{"view": "aave", "gap": 0.1, "p_bh": 0.01}, {"view": "indian", "gap": 0, "p_bh": 0.9}])
    _csv(r["GAPA3"], "queries.csv", [{"view": "aave", "validated_not_judged": 2},
                                     {"view": "indian", "validated_not_judged": 1}])
    for k in ("GAPA3", "RQ2A3"):
        _csv(r[k], "rq3_ppi.csv", [{"target": "gap", "method": "ppi", "nominal": 0.95, "coverage": c} for c in (0.9, 0.96)])
    _csv(r["SEL"], "selection.csv", [{"judge": "qwen2.5-14b", "chosen_dl19": True},
                                     {"judge": "phi4-14b", "chosen_dl19": True},
                                     {"judge": "llama3.1-8b", "chosen_dl19": False}])
    _csv(r["A3S"], "a3_summary.csv", [{"contrasts": 30, "agree": 29, "differ": 1}, {"contrasts": 5, "agree": 5, "differ": 0}])
    _csv(r["A3S"], "cutoff_accounting.csv", [{"g1_flag": "yes", "unexpected_changes": 0},
                                             {"g1_flag": "no", "unexpected_changes": 0}])
    return r


def _run(tmp_path, runs):
    man = tmp_path / "m.env"
    man.write_text("".join(f"{k}={v}\n" for k, v in runs.items()) + "# comment\n")
    out = tmp_path / "paper"
    assert fill_results.main(["--manifest", str(man), "--out", str(out)]) == 0
    return (out / "results_values.tex").read_text(), (out / "results_skeleton.tex").read_text()


def macro(tex: str, name: str) -> str:
    head = "\\newcommand{\\" + name + "}{"
    line = next(l for l in tex.splitlines() if l.startswith(head))
    return line[len(head):-1]


def test_values_truncated_and_traced(tmp_path):
    runs = _fixture(tmp_path)
    tex, skel = _run(tmp_path, {k: str(v) for k, v in runs.items()})
    assert macro(tex, "kappaAuthorVolunteer") == "0.777"       # truncated, not rounded (0.778)
    assert macro(tex, "mcShareChangedAll") == "0.123"
    assert "0.012" in macro(tex, "rqOneDidPAave") and "-" in macro(tex, "rqOneDidPAave")
    assert macro(tex, "rqOneNullMeanP") == "0.0009"            # fmt: 4 decimals when 3 truncate to 0
    assert macro(tex, "rqOneNContrasts") == "10"               # chicano is descriptive
    assert macro(tex, "rqOneNSig") == "2" and macro(tex, "rqOneNEquiv") == "2"
    assert macro(tex, "rqTwoTauMax") == "0.900"                # sae excluded
    assert macro(tex, "rqTwoValidatedNotJudged") == "3"
    assert macro(tex, "selChosenDLNineteen") == "qwen2.5-14b, phi4-14b"
    assert macro(tex, "aThreeContrasts") == "35" and macro(tex, "aThreeGOneFlags") == "1"
    assert macro(tex, "mitNRejectsMOne") == "1" and macro(tex, "mitNRemovesMTwo") == "0"
    lines = tex.splitlines()
    # the base macros are all filled; the prose macros (scripts/fill_results_prose.py, comment "[prose]")
    # need inputs this minimal fixture does not have, so they may show the MISSING marker
    base = [l for i, l in enumerate(lines) if l.startswith("\\newcommand") and not lines[i - 1].endswith("[prose]")]
    assert base and not any("MISSING" in l for l in base)
    for i, l in enumerate(lines):
        if l.startswith("\\newcommand"):
            assert lines[i - 1].startswith("% run: ")
    assert "\\input{tables/tab_rq1_did}" in skel and "\\input{tables/tab_a3_sensitivity}" in skel
    used = set(re.findall(r"\\([A-Za-z]+)\{\}", skel))
    defined = set(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", tex))
    assert used and used <= defined


def test_missing_inputs_do_not_crash(tmp_path):
    runs = _fixture(tmp_path)
    shutil.rmtree(runs["A3S"])
    (runs["V2A3"] / "rq1_null.csv").write_text("judge,view\nensemble-median,null\n")
    keep = {k: str(v) for k, v in runs.items() if k != "SEL"}
    tex, _ = _run(tmp_path, keep)
    assert macro(tex, "aThreeContrasts") == "\\textbf{[MISSING: a3\\_summary.csv:contrasts]}"
    assert "MISSING" in macro(tex, "rqOneNullChurnP")
    assert "MISSING" in macro(tex, "selChosenDLNineteen")
    assert macro(tex, "rqOneNSig") == "2"


def test_postlabel_sh_syntax():
    bash = shutil.which("bash")
    if bash is None:
        pytest.skip("no bash")
    subprocess.run([bash, "-n", str(ROOT / "scripts" / "postlabel.sh")], check=True)
