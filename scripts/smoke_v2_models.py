"""Smoke test of the two models new in RQ1 v2 (plan amendment 1): at most 8 OLMo 2 calls and 6 gpt-oss calls.

    .venv/bin/python scripts/smoke_v2_models.py        # only while no other Ollama model is loaded

* OLMo 2 (``ollama:olmo2:7b``): the paraphrase prompt of ``make_controls.py`` on the first 4
  queries x seeds 0-1 (8 calls), through ``controls.paraphrase_candidates``.
* gpt-oss-20b: the judge exactly as ``configs/full_rq1_v2.yaml`` sets it up (``judge.build_llm``,
  ``CachedRunner``, ``parse_label``; parse retries off) on 5 pilot prompts (NIST grades 3, 2, 1, 0
  and one AAE rewrite: 5 calls), then the first prompt again at max_tokens 64 (1 call), which
  shows whether 64 tokens leave room for the label after the reasoning.

Calls are sequential and never retried, so the counts are exact and each latency is one call's
own (the first call of each model includes loading it). Every request and raw reply is
recorded, including any reasoning field the server returns. Output:
``results/smoke-v2-models/<UTC timestamp>/{report.json, summary.md}``. The LLM cache is
``<run dir>/cache.sqlite`` unless ``--cache`` names another (``--cache .cache/p01/llm.sqlite``
lets ``make controls`` reuse the 8 paraphrases).

It refuses to start while another model is loaded: Ollama swaps a model out only when it is
idle, and a running judging job keeps its model busy, so the calls would just wait
(``--force`` overrides).
"""

import argparse
import json
import sys
import threading
import time
from pathlib import Path

import httpx
import yaml

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(PROJECT / "vendor"))

from researchkit import Cache, RunDir, make_llm, read_jsonl  # noqa: E402

from p01_dialect_llm_judges import controls as C  # noqa: E402
from p01_dialect_llm_judges import data, judge, pipeline  # noqa: E402
from p01_dialect_llm_judges.judge import CachedRunner, Request  # noqa: E402

MAX_OLMO, MAX_GPT = 8, 6
CONFIG = PROJECT / "configs" / "full_rq1_v2.yaml"
JUDGE_NAME = "gpt-oss-20b"
OLLAMA = "http://localhost:11434"


class Recorder(httpx.BaseTransport):
    """An httpx transport that records each request and raw reply and enforces a call cap."""

    def __init__(self, cap: int, inner: "httpx.BaseTransport | None" = None):
        self.inner, self.cap, self.log, self.lock = inner or httpx.HTTPTransport(), cap, [], threading.Lock()

    def handle_request(self, request):
        with self.lock:
            if len(self.log) >= self.cap:
                raise RuntimeError(f"call cap of {self.cap} reached")
            entry = {"request": json.loads(request.content), "sent": time.time()}
            self.log.append(entry)
        resp = self.inner.handle_request(request)
        resp.read()
        entry.update(done=time.time(), status=resp.status_code,
                     response=resp.json() if resp.status_code == 200 else resp.text[:500])
        return resp


def pilot_prompts(pilot: Path, dl19: Path) -> list:
    """(qid, docid, view, query, NIST grade, passage): one pair per grade 3, 2, 1, 0 from four
    different queries, then a grade >= 2 pair of a fifth query under its AAE rewrite."""
    pairs = read_jsonl(pilot / "pairs.jsonl")
    aave = {(v["qid"], v["view"]): v["text"] for v in read_jsonl(pilot / "variants.jsonl") if v["changed"] and v["kept"]}
    queries, docs = data.read_tsv_map(dl19 / "queries.tsv"), data.read_tsv_map(dl19 / "passages.tsv")
    out, used = [], set()
    for grade in (3, 2, 1, 0):
        p = next(p for p in pairs if p["grade"] == grade and p["qid"] not in used)
        used.add(p["qid"])
        out.append((p["qid"], p["docid"], "sae", queries[p["qid"]], grade, docs[p["docid"]]))
    p = next(p for p in pairs if p["grade"] >= 2 and p["qid"] not in used and (p["qid"], "aave") in aave)
    out.append((p["qid"], p["docid"], "aave", aave[(p["qid"], "aave")], p["grade"], docs[p["docid"]]))
    return out


def gpt_spec(cfg: dict):
    spec = next(j for j in judge.judge_specs(cfg["judges"]) if j.name == JUDGE_NAME)
    settings = {**pipeline._runner_settings(cfg.get("judge") or {}, spec), "parse_retries": 0, "workers": 1,
                "progress_every": 0}
    return spec, settings


def run_smoke(olmo, gpt, settings: dict, queries: list, prompts: list, template: str, system: str = "") -> dict:
    """The 8 paraphrase calls, then the 6 judge calls; returns the report (without raw logs)."""
    report = {"olmo": [], "gpt_oss": []}
    for qid, query in queries[:4]:
        for seed in (0, 1):
            t0 = time.perf_counter()
            try:
                c = C.paraphrase_candidates(olmo, query, seeds=[seed])[0]
                row = {"raw": c.raw, "clean": c.text, "changed": not C._same(c.text, query)}
            except Exception as e:  # noqa: BLE001 -- a failed call is a result here
                row = {"error": f"{type(e).__name__}: {e}"[:300]}
            report["olmo"].append({"qid": qid, "query": query, "seed": seed, **row,
                                   "latency_s": round(time.perf_counter() - t0, 2)})
    runs = [(settings, prompts), ({**settings, "max_tokens": 64}, prompts[:1])]
    for s, batch in runs:
        runner = CachedRunner(gpt, f"{JUDGE_NAME}@{s['max_tokens']}", judge.parse_label_result, judge.LABEL_REMINDER, **s)
        reqs = [Request((q, d, v), judge.relevance_messages(text, passage, template, system))
                for q, d, v, text, _, passage in batch]
        for (q, d, v, text, grade, _), req in zip(batch, reqs):
            try:
                r = runner.run([req])[req.key]
            except Exception as e:  # noqa: BLE001
                r = {"value": None, "status": f"error: {type(e).__name__}: {e}"[:300], "raw": "", "attempts": 1,
                     "latency_s": None, "stop_reason": None, "tokens_in": 0, "tokens_out": 0}
            report["gpt_oss"].append({"qid": q, "docid": d, "view": v, "query": text, "nist_grade": grade,
                                      "max_tokens": s["max_tokens"], **{k: r.get(k) for k in (
                                          "value", "status", "raw", "attempts", "latency_s", "stop_reason",
                                          "tokens_in", "tokens_out")}})
    return report


def _reasoning(log: list) -> list:
    """Per gpt-oss reply: finish reason, usage, message fields and the reasoning text's length."""
    out = []
    for e in log:
        resp = e.get("response")
        choice = (resp.get("choices") or [{}])[0] if isinstance(resp, dict) else {}
        msg = choice.get("message") or {}
        field = next((k for k in ("reasoning", "reasoning_content", "thinking") if msg.get(k)), None)
        out.append({"status": e.get("status"), "max_tokens": e["request"].get("max_tokens"),
                    "reasoning_effort": e["request"].get("reasoning_effort"), "finish_reason": choice.get("finish_reason"),
                    "usage": resp.get("usage") if isinstance(resp, dict) else None, "message_fields": sorted(msg),
                    "reasoning_field": field, "reasoning_chars": len(msg[field]) if field else 0,
                    "content": msg.get("content"), "seconds": round(e["done"] - e["sent"], 2) if "done" in e else None})
    return out


def summary_md(report: dict) -> str:
    lines = ["# Smoke test: OLMo 2 paraphrases and the gpt-oss-20b judge\n",
             f"OLMo calls: {report['calls']['olmo']} of {MAX_OLMO}; gpt-oss calls: {report['calls']['gpt']} of {MAX_GPT}.\n",
             "\n## gpt-oss-20b (settings of configs/full_rq1_v2.yaml, parse retries off)\n",
             "| query | grade | max_tokens | status | label | latency s | tokens out | finish | reasoning chars |",
             "|---|---|---|---|---|---|---|---|---|"]
    for g, raw in zip(report["gpt_oss"], report["gpt_oss_replies"] + [{}] * len(report["gpt_oss"])):
        lines.append(f"| {g['query']} | {g['nist_grade']} | {g['max_tokens']} | {g['status']} | {g['value']} | "
                     f"{g['latency_s']} | {g['tokens_out']} | {raw.get('finish_reason')} | {raw.get('reasoning_chars')} |")
    lines += ["\n## OLMo 2 paraphrases (temperature 0.7)\n", "| query | seed | paraphrase | latency s |", "|---|---|---|---|"]
    lines += [f"| {o['query']} | {o['seed']} | {o.get('clean', o.get('error'))} | {o['latency_s']} |" for o in report["olmo"]]
    return "\n".join(lines) + "\n"


def _busy_models() -> list:
    try:
        models = httpx.get(f"{OLLAMA}/api/ps", timeout=10).json().get("models") or []
    except httpx.HTTPError as e:
        raise SystemExit(f"cannot reach Ollama at {OLLAMA}: {e}") from e
    return [m.get("name") for m in models if m.get("name") not in ("olmo2:7b", "gpt-oss:20b")]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--cache", help="researchkit LLM cache (default: <run dir>/cache.sqlite)")
    ap.add_argument("--timeout", type=float, default=900.0, help="seconds per call")
    ap.add_argument("--force", action="store_true", help="run even while another Ollama model is loaded")
    args = ap.parse_args(argv)
    busy = _busy_models()
    if busy and not args.force:
        raise SystemExit(f"other models are loaded in Ollama ({busy}); run between GPU jobs (or --force)")
    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    spec, settings = gpt_spec(cfg)
    pilot = sorted((PROJECT / "results" / "pilot-dl19").glob("*/pairs.jsonl"))[-1].parent
    prompts = pilot_prompts(pilot, PROJECT / "data" / "processed" / "trec-dl-2019")
    queries = list(data.read_tsv_map(PROJECT / cfg["data"]["queries"]).items())
    run_dir = RunDir(PROJECT / "results", "smoke-v2-models",
                     config={"gpt_oss": {"spec": spec.spec, "kwargs": spec.kwargs, **settings},
                             "olmo": {"spec": C.PARAPHRASE_SPEC, "temperature": C.PARAPHRASE_TEMPERATURE,
                                      "max_tokens": C.PARAPHRASE_MAX_TOKENS, "seeds": [0, 1]}})
    cache = Cache(args.cache or run_dir.file("cache.sqlite"))
    rec_olmo, rec_gpt = Recorder(MAX_OLMO), Recorder(MAX_GPT)
    olmo = make_llm(C.PARAPHRASE_SPEC, cache=cache, timeout=args.timeout, max_retries=0, transport=rec_olmo)
    spec.kwargs = {**spec.kwargs, "timeout": args.timeout, "max_retries": 0, "transport": rec_gpt}
    gpt = judge.build_llm(spec, cache)
    template = judge.load_template(PROJECT / cfg["judge"]["prompt_file"])
    report = run_smoke(olmo, gpt, settings, queries, prompts, template, cfg["judge"].get("system", ""))
    report.update(calls={"olmo": len(rec_olmo.log), "gpt": len(rec_gpt.log)}, settings=settings,
                  gpt_oss_replies=_reasoning(rec_gpt.log), raw_gpt=rec_gpt.log, raw_olmo=rec_olmo.log)
    run_dir.save_json("report.json", report)
    run_dir.file("summary.md").write_text(summary_md(report), encoding="utf-8")
    print(summary_md(report))
    print(f"report: {run_dir.path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
