"""Offline checks of scripts/test_retest.py: item sampling and the first-vs-second comparison."""

import importlib.util
import math
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "test_retest_script", Path(__file__).resolve().parents[1] / "scripts" / "test_retest.py")
retest = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(retest)


def _pairs(n_queries=20, per_query=10):
    return [{"qid": f"q{i}", "docid": f"d{i}-{j}", "grade": j % 4} for i in range(n_queries) for j in range(per_query)]


def test_sample_items_is_seeded_sorted_and_ten_percent():
    pairs = _pairs()
    a, b = retest.sample_items(pairs, 0.1, 0), retest.sample_items(pairs, 0.1, 0)
    assert a == b == sorted(a)
    assert len(a) == 20 and len(set(a)) == 20
    assert retest.sample_items(pairs, 0.1, 1) != a
    assert set(a) <= {(p["qid"], p["docid"]) for p in pairs}


def _row(first, second, raw_first="x", raw_second="x"):
    return {"label_first": first, "label_retest": second, "raw_first": raw_first, "raw_retest": raw_second}


def test_compare_counts_agreement_and_unparsed():
    rows = [_row(0, 0), _row(1, 1), _row(2, 3, raw_second="y"), _row(3, 3), _row(None, 2, raw_first=None)]
    out = retest.compare(rows)
    assert out["items"] == 5 and out["both_parsed"] == 4
    assert out["unparsed_first"] == 1 and out["unparsed_retest"] == 0
    assert out["labels_equal"] == 3 and math.isclose(out["share_labels_equal"], 0.75)
    assert out["replies_identical"] == 3
    assert 0 < out["kappa"] < 1


def test_compare_perfect_retest_has_kappa_one():
    rows = [_row(g, g) for g in (0, 1, 2, 3, 0, 1, 2, 3)]
    out = retest.compare(rows)
    assert out["share_labels_equal"] == 1.0 and math.isclose(out["kappa"], 1.0) and math.isclose(out["qwk"], 1.0)


_gate_spec = importlib.util.spec_from_file_location(
    "smoke_gate_script", Path(__file__).resolve().parents[1] / "scripts" / "smoke_gate.py")
gate = importlib.util.module_from_spec(_gate_spec)
_gate_spec.loader.exec_module(gate)


def _report(values, latencies, finish="stop", olmo_ok=8):
    gpt = [{"max_tokens": 1024, "value": v, "status": "final" if v is not None else "unparsed", "latency_s": s}
           for v, s in zip(values, latencies)] + [{"max_tokens": 64, "value": None, "status": "unparsed", "latency_s": 2}]
    replies = [{"max_tokens": 1024, "finish_reason": finish} for _ in values] + [{"max_tokens": 64, "finish_reason": "length"}]
    olmo = [{"clean": "a paraphrase"}] * olmo_ok + [{"error": "x"}] * (8 - olmo_ok)
    return {"settings": {"max_tokens": 1024}, "gpt_oss": gpt, "gpt_oss_replies": replies, "olmo": olmo}


def test_smoke_gate_passes_clean_fast_runs_and_ignores_the_64_token_probe():
    ok, _ = gate.check(_report([3, 2, 1, 0, 2], [40, 5, 6, 5, 7]))
    assert ok


def test_smoke_gate_fails_on_unparsed_truncated_slow_or_bad_olmo():
    assert not gate.check(_report([3, None, 1, 0, 2], [5] * 5))[0]
    assert not gate.check(_report([3, 2, 1, 0, 2], [5] * 5, finish="length"))[0]
    assert not gate.check(_report([3, 2, 1, 0, 2], [31, 40, 35, 50, 33]))[0]
    assert not gate.check(_report([3, 2, 1, 0, 2], [5] * 5, olmo_ok=5))[0]
