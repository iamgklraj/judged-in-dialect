"""Test-retest of the relevance judges (docs/preregistration-amendment-2026-10-16.md, A1).

    python3 scripts/test_retest.py results/<rq1 run>/<timestamp> [--fraction 0.1] [--seed 0]

A random share of the original-query items, the same items for every judge, is judged again
with the cache bypassed. `make retest` first restarts Ollama (shared/ops/restart_ollama.sh),
so the second labels come from a fresh server process. Prompts are rebuilt exactly as the
pipeline built them, from the run's own config snapshot, query texts and passages. The first
label of each item is read from the run's judgments.jsonl.

Writes results/test-retest/<timestamp>/:
  retest.jsonl  one row per judge x item: first and second label, status and reply
  retest.csv    per judge: items, labels equal, replies identical, Cohen's kappa and
                quadratic-weighted kappa between the two labels, unparsed counts
  server.json   the Ollama server's version, pid and start time during the retest
"""

import argparse
import json
import random
import subprocess
import urllib.request
from pathlib import Path

import pandas as pd
import yaml
from researchkit import RunDir, read_jsonl, write_jsonl

from p01_dialect_llm_judges import data, judge
from p01_dialect_llm_judges.judge import CachedRunner, Request
from p01_dialect_llm_judges.metrics import agreement
from p01_dialect_llm_judges.pipeline import _runner_settings

ORIGINAL = "sae"   # the pipeline's name for the original-query view


def sample_items(pairs: list, fraction: float, seed: int) -> list:
    """A seeded random ``fraction`` of the (qid, docid) items, in sorted order."""
    items = sorted({(p["qid"], p["docid"]) for p in pairs})
    k = max(1, round(fraction * len(items)))
    return sorted(random.Random(seed).sample(items, k))


def compare(rows: list, rel_threshold: int = 2) -> dict:
    """Agreement between first and second labels for one judge (rows from ``retest.jsonl``)."""
    both = [r for r in rows if r["label_first"] is not None and r["label_retest"] is not None]
    out = {"items": len(rows), "unparsed_first": sum(r["label_first"] is None for r in rows),
           "unparsed_retest": sum(r["label_retest"] is None for r in rows), "both_parsed": len(both),
           "labels_equal": sum(r["label_first"] == r["label_retest"] for r in both),
           "replies_identical": sum(r["raw_first"] == r["raw_retest"] for r in rows)}
    out["share_labels_equal"] = out["labels_equal"] / len(both) if both else float("nan")
    out["share_replies_identical"] = out["replies_identical"] / len(rows) if rows else float("nan")
    a = agreement([r["label_retest"] for r in both], [r["label_first"] for r in both], rel_threshold)
    out["kappa"], out["qwk"] = a["kappa"], a["qwk"]
    return out


def server_info(host: str = "http://localhost:11434") -> dict:
    info = {}
    try:
        with urllib.request.urlopen(f"{host}/api/version", timeout=5) as resp:
            info["version"] = json.loads(resp.read())
    except OSError as e:
        info["version_error"] = str(e)
    pid = subprocess.run(["pgrep", "-f", "ollama serve"], capture_output=True, text=True).stdout.split()
    if pid:
        info["serve_pid"] = int(pid[0])
        info["serve_started"] = subprocess.run(["ps", "-o", "lstart=", "-p", pid[0]], capture_output=True,
                                               text=True).stdout.strip()
    return info


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", type=Path, help="saved RQ1 run (config.yaml, pairs.jsonl, variants.jsonl, judgments.jsonl)")
    ap.add_argument("--fraction", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    cfg = yaml.safe_load((args.run / "config.yaml").read_text(encoding="utf-8"))
    pairs = read_jsonl(args.run / "pairs.jsonl")
    query = {r["qid"]: r["text"] for r in read_jsonl(args.run / "variants.jsonl") if r["view"] == ORIGINAL}
    first = {(r["judge"], r["qid"], r["docid"]): r for r in read_jsonl(args.run / "judgments.jsonl")
             if r["view"] == ORIGINAL}
    items = sample_items(pairs, args.fraction, args.seed)

    jcfg = cfg.get("judge") or {}
    template = judge.load_template(jcfg.get("prompt_file"))
    system = jcfg.get("system", judge.DEFAULT_SYSTEM)
    passages = data.load_collection(cfg.get("data") or {}, seed=int(cfg.get("seed", 0))).texts(
        sorted({d for _, d in items}))

    run = RunDir("results", "test-retest", {"source_run": str(args.run), "fraction": args.fraction,
                                            "seed": args.seed, "items": len(items)})
    server = {"before": server_info()}
    rows, table = [], []
    for js in judge.judge_specs(cfg.get("judges")):
        if not any((js.name, q, d) in first for q, d in items):
            print(f"skip {js.name}: no first labels in {args.run}")
            continue
        # cutoff_check: amendment 3's rule, applied only when the source run's config has
        # judge.cutoff_rule true (the -a3 runs); as-registered runs behave as before.
        runner = CachedRunner(judge.build_llm(js, cache=None), js.name, judge.parse_label_result,
                              judge.LABEL_REMINDER, cutoff_check=judge.cutoff_accepts,
                              **_runner_settings(jcfg, js))
        results = runner.run([Request((q, d), judge.relevance_messages(query[q], passages[d], template, system))
                              for q, d in items])
        mine = []
        for q, d in items:
            f, r = first.get((js.name, q, d)) or {}, results[(q, d)]
            mine.append({"judge": js.name, "qid": q, "docid": d, "label_first": f.get("label"),
                         "label_retest": r["value"], "status_first": f.get("status"), "status_retest": r["status"],
                         "cached_retest": r["cached"], "latency_s": r["latency_s"],
                         "raw_first": f.get("raw"), "raw_retest": r["raw"]})
        rows += mine
        table.append({"judge": js.name, "spec": js.spec, **compare(mine, int((cfg.get("evaluation") or {})
                                                                              .get("rel_threshold", 2)))})
        print(table[-1])
    server["after"] = server_info()
    write_jsonl(run.file("retest.jsonl"), rows)
    pd.DataFrame(table).to_csv(run.file("retest.csv"), index=False)
    run.save_json("server.json", server)
    print(f"-> {run.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
