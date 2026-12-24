"""Offline tests for the helper scripts in scripts/ (no network, no models)."""

import csv
import importlib.util
import json
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _fixture(d: Path) -> None:
    queries = {f"q{i}": f"how do lunar eclipses happen in winter {i}" for i in range(12)}
    (d / "queries.tsv").write_text("".join(f"{q}\t{t}\n" for q, t in queries.items()), encoding="utf-8")
    rows = []
    for v in ("aave", "indian", "singapore", "nigerian", "appalachian", "chicano"):
        for i, (q, t) in enumerate(queries.items()):
            text = t if i % 4 == 0 else t.replace("eclipses", "eclipse").replace("happen", "be happening")
            if i in (5, 6, 7):
                text = f"price of tea {i}"                # changes the need
            rows.append({"qid": q, "view": v, "text": text, "features": []})
    (d / "variants_multivalue.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def test_audit_sample_llm_decisions_and_score(tmp_path, capsys):
    audit = _load("make_audit")
    _fixture(tmp_path)
    audit.sample(tmp_path, share=0.10, floor=3, seed=0)
    with (tmp_path / "audit" / "audit.csv").open(encoding="utf-8") as f:
        items = list(csv.DictReader(f))
    assert len(items) == 6 * 3 and set(items[0]) == {"item", "original_query", "rewritten_query", "same_need", "notes"}
    assert all(r["original_query"] != r["rewritten_query"] for r in items)       # only rewritten pairs
    key = json.loads((tmp_path / "audit" / "audit_key.json").read_text())
    assert [k["item"] for k in key] == list(range(1, 19))

    audit.llm_decisions(tmp_path, "mock", cache_path=str(tmp_path / "cache.sqlite"))
    llm = [json.loads(line) for line in (tmp_path / "audit" / "llm_filter.jsonl").read_text().splitlines()]
    assert [r["item"] for r in llm] == list(range(1, 19)) and "view" not in llm[0]   # blind: no variety
    by_item = {r["item"]: r["keep"] for r in llm}
    for k, row in zip(key, items):
        assert by_item[k["item"]] == (not row["rewritten_query"].startswith("price of tea"))
    assert 0 < sum(by_item.values()) < len(by_item)                                # both decisions occur

    for row in items:                                  # a labeller who agrees with the LLM filter
        row["same_need"] = "no" if row["rewritten_query"].startswith("price of tea") else "yes"
    with (tmp_path / "audit" / "audit.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(items[0]))
        w.writeheader()
        w.writerows(items)
    audit.score(tmp_path)
    out = capsys.readouterr().out
    assert "18 labelled items" in out and "LLM filter (18 items): agreement 1.000, kappa 1.000" in out


def test_missing_pool_docids_is_the_depth_k_pool_minus_judged():
    export = _load("export_pool_passages")
    runs = {"sae": {"bm25": {"q1": ["d1", "d2", "d3"], "q2": ["d4"]}, "rr": {"q1": ["d5", "d1"]}},
            "aave": {"bm25": {"q1": ["d6", "d2"]}}}
    assert export.missing_pool_docids(runs, depth=2, known={"d1", "d4"}) == ["d2", "d5", "d6"]
    assert export.missing_pool_docids(runs, depth=1, known=set()) == ["d1", "d4", "d5", "d6"]


def test_repro_table_records_the_servers_that_served_each_run(tmp_path):
    """Serving settings come from the Ollama server starts that were up while each run was
    written, not from the server up now (another project's job may run a longer context)."""
    import os
    from datetime import datetime

    import pandas as pd

    repro = _load("repro_table")
    logs = tmp_path / "logs"
    logs.mkdir()

    def start(when, ctx):
        return (f'time={when} level=INFO source=routes.go:1955 msg="server config" env="map[HTTP_PROXY: '
                f'OLLAMA_CONTEXT_LENGTH:{ctx} OLLAMA_FLASH_ATTENTION:false OLLAMA_KEEP_ALIVE:5m0s '
                'OLLAMA_KV_CACHE_TYPE: OLLAMA_MAX_LOADED_MODELS:0 OLLAMA_NUM_PARALLEL:1 no_proxy:]"\n'
                f'time={when} level=INFO source=routes.go:2012 msg="Listening on 127.0.0.1:11434 (version 0.33.3)"\n'
                '[GIN] 2026/10/18 - 14:05:00 | 200 |  5.1s |       127.0.0.1 | POST     "/v1/chat/completions"\n')

    (logs / "server-1.log").write_text(start("2026-10-17T16:31:05.424-04:00", 4096), encoding="utf-8")
    (logs / "server.log").write_text(start("2026-10-19T03:34:42.821-04:00", 16384), encoding="utf-8")
    starts = repro.server_starts(logs)
    assert [(s["log"], s["OLLAMA_CONTEXT_LENGTH"], s["version"]) for s in starts] == [
        ("server-1.log", "4096", "0.33.3"), ("server.log", "16384", "0.33.3")]
    assert starts[0]["OLLAMA_KV_CACHE_TYPE"] == "" and starts[0]["end"] == starts[1]["start"]

    def run(name, stamp, last_write, judged=True):
        d = tmp_path / "results" / name / stamp
        d.mkdir(parents=True)
        (d / "meta.json").write_text(json.dumps({"created_utc": stamp}), encoding="utf-8")
        if judged:
            (d / "config.yaml").write_text("judges:\n- name: phi4-14b\n  spec: ollama:phi4:14b\n  max_tokens: 1024\n"
                                           "judge:\n  temperature: 0.0\n  seed: 0\n  max_tokens: 64\n", encoding="utf-8")
            (d / "judge_stats.csv").write_text("judge,prompts,cached,failed,mean_latency_s,spec\n"
                                               "phi4-14b,10,0,0,1.5,ollama:phi4:14b\n", encoding="utf-8")
        else:                              # reads saved runs only, like the parse-path audit
            (d / "config.yaml").write_text("source_runs:\n- results/full-rq1-p2/20261018T180435Z\n", encoding="utf-8")
        t = datetime.fromisoformat(last_write).timestamp()
        for p in d.iterdir():
            os.utime(p, (t, t))
        return d

    done = run("full-rq1-p2", "20261018T180435Z", "2026-10-19T07:34:02+00:00")   # ends 40 s before the restart
    old = run("pilot-dl19", "20261014T022751Z", "2026-10-14T03:39:00+00:00")     # its server is out of the logs
    audit = run("parse-audit", "20261020T000439Z", "2026-10-20T00:04:40+00:00", judged=False)  # under the 16,384 server
    rows, served = repro.run_rows([done, old, audit], starts)
    assert [s["log"] for s in served[str(done)]] == ["server-1.log"] and served[str(old)] is None
    assert served[str(audit)] == [] and rows[2]["calls_models"] is False and rows[2]["OLLAMA_CONTEXT_LENGTH"] is None
    assert (rows[0]["OLLAMA_CONTEXT_LENGTH"], rows[0]["max_tokens"], rows[0]["temperature"]) == ("4096", 1024, 0.0)
    assert rows[1]["OLLAMA_CONTEXT_LENGTH"] is None
    assert repro.first_use([done, old]) == {"phi4:14b": repro._utc("20261014T022751Z")}

    records = tmp_path / "records"        # an earlier record keeps the start the logs have dropped
    (records / "20261019T120000Z").mkdir(parents=True)
    (records / "20261019T120000Z" / "environment.json").write_text(json.dumps({"server_starts_on_record": [
        {"start": "2026-10-13T03:23:36Z", "log": "server-5.log", "version": "0.33.3", "OLLAMA_CONTEXT_LENGTH": "4096",
         "end": "2026-10-14T17:01:02Z"},
        {"start": "2026-10-17T20:31:05Z", "log": "server-1.log", "version": "0.33.3", "OLLAMA_CONTEXT_LENGTH": "1"}]}),
        encoding="utf-8")
    merged = repro.merge_starts(starts, repro.recorded_starts(records))
    assert [(s.get("recorded_in", s["log"]), s["OLLAMA_CONTEXT_LENGTH"]) for s in merged] == [
        (str(records / "20261019T120000Z"), "4096"), ("server-1.log", "4096"), ("server.log", "16384")]
    assert repro.run_rows([old], merged)[1][str(old)][0]["start"] == repro._utc("2026-10-13T03:23:36Z")

    record = repro.serving_record(starts, served)
    assert record["server_settings"]["OLLAMA_CONTEXT_LENGTH"] == "4096" and record["served_versions"] == "0.33.3"
    assert record["runs_not_on_record"] == [str(old)] and len(record["server_starts_on_record"]) == 2
    assert repro.serving_record(starts, {})["server_settings"]["OLLAMA_CONTEXT_LENGTH"] == "16384"  # no runs: now

    env = {**record, "hardware": {"Model Name": "MacBook Pro", "Model Identifier": "Mac16,8", "Chip": "Apple M4 Pro",
                                  "Total Number of Cores": "12 (8 Performance and 4 Efficiency)", "Memory": "24 GB",
                                  "GPU Cores": "16", "macOS": "26.6.2"}}
    models = pd.DataFrame([{"role": "meaning filter, normalizer", "tag": "mistral-nemo:12b", "present": True,
                            "digest": "e7e06d107c6c86ed", "quantization": "Q4_0", "parameter_size": "12.2B"},
                           {"role": "judge", "tag": "gpt-oss:20b", "present": False}])
    out = repro.tex(models, env, Path("results/repro/20261019T000000Z"), pd.DataFrame(rows))
    assert all(f"% run: {r} (meta.json)" in out for r in (done, old, audit))
    assert ("Ollama 0.33.3 on one MacBook Pro (Mac16,8; Apple M4 Pro with 12 CPU and 16 GPU cores, 24\\,GB of "
            "memory; macOS 26.6.2), with one request slot, a 4,096-token context, flash attention off and the "
            "default f16 KV cache. Judges decode at temperature 0 with seed 0. The runs that use these models "
            "started between 2026-10-14 and 2026-10-18 (UTC).") in out          # the audit's date is not counted
    assert "16,384" not in out and "gpt-oss" not in out
    assert "meaning filter, normalizer & \\texttt{mistral-nemo:12b} & \\texttt{e7e06d107c6c} & Q4\\_0 & 12.2B" in out


def test_parse_audit_counts_parse_paths_and_cutoffs_without_labels(tmp_path, monkeypatch):
    """scripts/parse_audit.py on synthetic judgments: counts per judge and parse status, masked
    openings, replies cut off at the output cap (from a synthetic cache), and no label column."""
    import sqlite3
    import sys

    import pandas as pd

    pa = _load("parse_audit")
    run = tmp_path / "results" / "full-rq1-v2" / "20261017T091448Z"
    run.mkdir(parents=True)
    replies = [("ok", "##final score: 2", 2),
               ("fallback", "<think>3 steps</think>The passage is related, so 1", 1),
               ("fallback", "Out of 3 options the answer would be 2", 2),
               ("failed", "I cannot judge this.", None)]
    (run / "judgments.jsonl").write_text("".join(json.dumps({"judge": "phi4-14b", "status": s, "raw": t, "label": y})
                                                 + "\n" for s, t, y in replies), encoding="utf-8")
    (run / "judge_stats.csv").write_text("judge,prompts,spec\nphi4-14b,4,ollama:phi4:14b\n", encoding="utf-8")
    cache = tmp_path / "llm.sqlite"
    db = sqlite3.connect(cache)
    db.execute("CREATE TABLE kv (k TEXT PRIMARY KEY, v TEXT NOT NULL)")
    cached = [("##final score: 2", "stop"), (replies[1][1], "length"), (replies[1][1], "stop"),  # both: unmatched
              (replies[2][1], "length")]
    db.executemany("INSERT INTO kv VALUES (?, ?)", [(str(i), json.dumps({"model": "phi4:14b", "text": t,
                                                                          "stop_reason": r}))
                                                    for i, (t, r) in enumerate(cached)])
    db.commit()
    db.close()

    rows, top, ctx, prompts = pa.audit(run, pa.load_stop_reasons(cache))
    by = {r["status"]: r for r in rows}
    assert {s: (r["replies"], r["parsed_is_first_number"], r["parsed_within_lead"]) for s, r in by.items()} == {
        "failed": (1, 0, 0), "fallback": (2, 1, 0), "ok": (1, 1, 1)}
    assert {s: (r["cut_off"], r["stopped"], r["unmatched"]) for s, r in by.items()} == {
        "failed": (0, 0, 1), "fallback": (1, 0, 1), "ok": (0, 1, 0)}
    assert ("ok", "##final score: N", 1) in {(t["status"], t["opening"], t["replies"]) for t in top}
    assert [(c["status"], c["context"]) for c in ctx] == [("fallback", "options the answer would be [N]")]
    # amendment 3: the cut-off fallback has no final-score marker and does not open with its label
    assert {s: r["cutoff_rejected"] for s, r in by.items()} == {"failed": 0, "fallback": 1, "ok": 0}
    assert [p["cutoff_rejected_prompts"] for p in prompts] == [1]
    assert "cut_off" not in pa.audit(run)[0][0]                    # without the cache: no cut-off columns

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["parse_audit.py", "results/full-rq1-v2/20261017T091448Z", "--cache", str(cache)])
    assert pa.main() == 0
    out = next((tmp_path / "results" / "parse-audit").iterdir())
    for name in ("parse_audit.csv", "reply_openings.csv", "cutoff_contexts.csv"):
        assert "label" not in pd.read_csv(out / name).columns
