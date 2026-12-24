"""End-to-end: the smoke config through the CLI (offline: synthetic data, simulated judges)."""

import json
from pathlib import Path

import pandas as pd
import yaml

from p01_dialect_llm_judges import cli

PROJECT = Path(__file__).resolve().parents[1]


def _config(tmp_path: Path, **changes) -> Path:
    cfg = yaml.safe_load((PROJECT / "configs" / "smoke.yaml").read_text())
    cfg.update(results_dir=str(tmp_path / "results"), llm_cache=str(tmp_path / "cache.sqlite"), **changes)
    path = tmp_path / "smoke.yaml"
    path.write_text(yaml.safe_dump(cfg))
    return path


def _run_dir(tmp_path: Path, name: str = "smoke") -> Path:
    runs = sorted((tmp_path / "results" / name).iterdir())
    assert len(runs) == 1
    return runs[0]


def test_smoke_run_writes_every_table_and_recovers_the_planted_effect(tmp_path):
    assert cli.main(["run", "--config", str(_config(tmp_path)), "--quiet"]) == 0
    out = _run_dir(tmp_path)
    summary = json.loads((out / "summary.json").read_text())
    assert summary["simulated"] is True
    for f in ("rq1_agreement.csv", "rq1_shift.csv", "rq2_rank_correlation.csv", "rq2_gaps.csv", "rq3_ppi.csv",
              "nugget_shift.csv", "judgments.jsonl", "variants.jsonl", "config.yaml", "meta.json"):
        assert (out / f).exists(), f
    shift = pd.read_csv(out / "rq1_shift.csv").set_index(["judge", "view"])
    # The exact-match simulated judge loses relevance when -s endings change; the stem judge does not.
    assert shift.loc[("sim-exact", "rules-morph"), "mean_shift"] < -0.1
    assert abs(shift.loc[("sim-stem", "rules-morph"), "mean_shift"]) < 0.1
    assert {"ci_lo", "ci_hi", "p_shift_bh", "p_equivalent"} <= set(shift.columns)
    stats = pd.read_csv(out / "judge_stats.csv").set_index("judge")
    assert stats.loc["sim-exact", "retried"] > 0 and stats.loc["sim-exact", "failed"] == 0
    assert "Simulated run" in (out / "summary.md").read_text()


def test_rerun_reproduces_every_label(tmp_path):
    path = _config(tmp_path, name="again", rag=None, ppi=None)
    cli.main(["run", "--config", str(path), "--quiet"])
    cli.main(["run", "--config", str(path), "--quiet"])
    runs = sorted((tmp_path / "results" / "again").iterdir())
    assert len(runs) == 2

    def labels(run):
        rows = [json.loads(line) for line in (run / "judgments.jsonl").read_text().splitlines()]
        return {(r["judge"], r["qid"], r["docid"], r["view"]): r["label"] for r in rows}

    assert labels(runs[0]) == labels(runs[1])


def test_variants_only_stops_after_rewrites(tmp_path):
    cli.main(["run", "--config", str(_config(tmp_path, name="v", variants_only=True)), "--quiet"])
    out = _run_dir(tmp_path, "v")
    assert (out / "variants" / "rules-morph.tsv").exists()
    assert not (out / "judgments.jsonl").exists()
