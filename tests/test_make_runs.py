"""Offline tests for the pure helpers of scripts/make_runs.py (no Java, network or models)."""

import importlib.util
from pathlib import Path

import pytest

from p01_dialect_llm_judges import data

_SPEC = importlib.util.spec_from_file_location(
    "make_runs", Path(__file__).resolve().parents[1] / "scripts" / "make_runs.py")
make_runs = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(make_runs)


def test_canonical_ranking_orders_like_trec_eval_and_truncates():
    scores = {"10": 1.0, "9": 1.0, "11": 2.0, "100": 0.5, "8": 1.0000004}   # 8 ties 9/10 once rounded
    assert make_runs.canonical_ranking(scores) == [
        ("11", 2.0), ("9", 1.0), ("8", 1.0), ("10", 1.0), ("100", 0.5)]   # ties: docid descending, string order
    assert [d for d, _ in make_runs.canonical_ranking(scores, depth=2)] == ["11", "9"]
    assert make_runs.canonical_ranking([("a", 1.0), ("a", 5.0), ("b", 2.0)]) == [("b", 2.0), ("a", 1.0)]
    with pytest.raises(ValueError):
        make_runs.canonical_ranking({"a": float("nan")})


def test_written_run_reads_back_in_the_same_order(tmp_path):
    run = {"q2": make_runs.canonical_ranking({"d1": 0.3, "d2": 0.3, "d3": 0.9}),
           "q1": make_runs.canonical_ranking({"x": -1.25, "y": 3.0})}
    path = tmp_path / "sys.run"
    sha = make_runs.write_run_file(path, run, tag="sys")
    lines = path.read_text().splitlines()
    assert lines[0] == "q1 Q0 y 1 3.000000 sys" and lines[-1] == "q2 Q0 d1 3 0.300000 sys"
    assert sha == make_runs.sha256_file(path) and not list(tmp_path.glob("*.tmp"))
    assert data.read_run(path) == {q: [d for d, _ in v] for q, v in run.items()}
    assert data.load_runs_dir(tmp_path.parent, [tmp_path.name]) == {tmp_path.name: {"sys": data.read_run(path)}}


def test_parse_systems_expands_groups_in_registry_order():
    assert make_runs.parse_systems("rr-e5-large, bm25") == ["bm25", "rr-e5-large"]
    assert make_runs.parse_systems("lexical") == ["bm25", "bm25-tuned", "bm25-rm3"]
    assert make_runs.parse_systems("neural,bm25,neural") == ["bm25"] + make_runs.GROUPS["neural"]
    assert make_runs.parse_systems("all") == list(make_runs.SYSTEMS) and len(make_runs.SYSTEMS) == 8
    for bad in ("bm25,nope", "", " , "):
        with pytest.raises(ValueError):
            make_runs.parse_systems(bad)
