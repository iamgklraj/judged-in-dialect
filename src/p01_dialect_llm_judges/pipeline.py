"""Runs the study end to end and writes every output into a researchkit RunDir.

Stages (a stage runs when its config section is present):

1. data       queries, NIST qrels, passages, and system runs        ``data``
2. variants   SAE + English-variety rewrites + single-feature
              ablations, then the meaning-preservation filter;
              standard-English controls + null perturbation
              (file-backed, never filtered, RQ1 only)                ``varieties``, ``ablations``, ``filter``,
                                                                     ``controls``
3. judging    label every (query view, passage) pair the analyses
              need, once per judge, through the cached runner        ``judges``, ``judge``, ``ensemble``
4. analyses   RQ1 need-fixed pairs; with controls also the
              difference in differences vs the matched controls
              and the null-perturbation noise floor                  ``pairs`` (+ ``human_labels``)
              RQ2 system rankings on the SAE-run pool and
              measured dialect gaps on variant-query runs            ``pool`` (+ runs)
              (+ the SAE pool under the null-perturbed query, the
              RQ2 noise floor; needs the ``null`` control view)      ``pool.null_view`` (default off)
              RQ3 prediction-powered inference                       ``ppi``
5. nuggets    RAG answers and nugget assignment                      ``rag``

``variants_only: true`` stops after stage 2. That is how the dialect runs for the gap
analysis are made: retrieve with ``variants/<view>.tsv`` from the run directory, save
TREC runs as ``<data.runs_dir>/<view>/<system>.run`` (SAE runs under ``sae/``), and run
again with variants loaded from that run's ``variants.jsonl`` (``backend: file``) so the
rewrites match the runs exactly.
"""

import json
import logging
import time

import numpy as np
import pandas as pd
from researchkit import Cache, RunDir, read_jsonl, set_seed, write_jsonl

from . import analysis, data, dialects, filters, judge, nuggets, synthetic
from .judge import CachedRunner, Request

log = logging.getLogger(__name__)

DEFAULT_CACHE = ".cache/p01/llm.sqlite"
EVAL_DEFAULTS = {"k": 10, "rel_threshold": 2, "n_boot": 10_000, "n_perm": 10_000, "alpha": 0.05,
                 "fdr_q": 0.05, "equivalence_margin": 0.1}
JUDGE_DEFAULTS = {"temperature": 0.0, "max_tokens": 64, "seed": 0, "parse_retries": 1, "workers": 1,
                  "progress_every": 500, "cutoff_rule": False}
NULL_VIEW = "null"      # the null-perturbation control view (amendment A1)


class _Writer:
    """Writes outputs into the run directory and remembers what it wrote."""

    def __init__(self, run_dir: RunDir):
        self.run_dir, self.files = run_dir, []

    def csv(self, name: str, df: "pd.DataFrame | None") -> None:
        if df is not None and not df.empty:
            df.to_csv(self.run_dir.file(name), index=False)
            self.files.append(name)

    def jsonl(self, name: str, rows: list) -> None:
        write_jsonl(self.run_dir.file(name), rows)
        self.files.append(name)


def _is_simulated(cfg: dict) -> bool:
    specs = [j if isinstance(j, str) else j.get("spec") for j in cfg.get("judges") or []]
    return (cfg.get("data") or {}).get("source") == "synthetic" or any(s == "mock" for s in specs)


def run(cfg: dict, run_dir: RunDir) -> dict:
    started = time.time()
    seed = int(cfg.get("seed", 0))
    set_seed(seed)
    ev = {**EVAL_DEFAULTS, **(cfg.get("evaluation") or {}), "seed": seed}
    out = _Writer(run_dir)
    summary = {"name": cfg.get("name"), "run_dir": str(run_dir.path), "simulated": _is_simulated(cfg)}
    tables = {}

    # 1-2. data and variants
    data_cfg = cfg.get("data") or {}
    coll = data.load_collection(data_cfg, seed=seed)
    cache = Cache(cfg.get("llm_cache", DEFAULT_CACHE))
    log.info("%s: %d queries", coll.name, len(coll.queries))
    records = _variants(coll.queries, cfg, cache)
    views = dialects.Views(records)
    human = _human_labels(cfg["human_labels"], views, summary) if cfg.get("human_labels") else None
    out.jsonl("variants.jsonl", [r.to_dict() for r in records])
    for view in views.varieties():
        data.write_tsv_map(run_dir.file(f"variants/{view}.tsv"), views.queries(view))
    summary["collection"] = {"name": coll.name, "queries": len(coll.queries),
                             "qrels": sum(len(v) for v in coll.qrels.values())}
    tables["variants"] = _variant_counts(records)
    out.csv("variant_counts.csv", tables["variants"])
    if cfg.get("variants_only"):
        return _finish(summary, tables, out, started)

    runs = _runs(data_cfg, coll, views, seed)
    summary["runs"] = {v: sorted(r) for v, r in runs.items()}

    # 3. judging plan: every (qid, docid, view) some analysis needs, judged once per judge
    pairs_cfg, pool_cfg = cfg.get("pairs"), cfg.get("pool")
    pairs = data.sample_pairs(coll.qrels, seed=seed, **pairs_cfg) if pairs_cfg else []
    depth = int((pool_cfg or {}).get("depth", ev["k"]))
    if pool_cfg and depth < ev["k"]:
        raise ValueError(f"pool.depth ({depth}) must be >= evaluation.k ({ev['k']}) so top-k lists are fully judged")
    qset = set(coll.queries)
    pool_sae = data.build_pool(runs["sae"], depth, qset) if pool_cfg and runs.get("sae") else {}
    pools_variant = {v: data.build_pool(runs[v], depth, qset) for v in views.varieties()[1:]
                     if pool_cfg and runs.get(v) and runs.get("sae")}
    null_pool = _null_pool(pool_cfg, views)
    need = _judging_plan(pairs, pool_sae, pools_variant, views, null_pool=null_pool)
    summary["plan"] = {"pairs": len(pairs), "pool_sae_docs": sum(map(len, pool_sae.values())),
                       "pool_variant_docs": {v: sum(map(len, p.values())) for v, p in pools_variant.items()},
                       "judgments_per_judge": len(need)}
    if null_pool:
        summary["plan"]["pool_null_docs"] = sum(len(docs) for q, docs in pool_sae.items()
                                                if views.get(q, NULL_VIEW) is not None)
    out.jsonl("pairs.jsonl", [{"qid": q, "docid": d, "grade": g} for q, d, g in pairs])

    labels, stats_rows = _judge_relevance(cfg, coll, views, need, cache, out)
    individual = list(labels)
    primary = _ensembles(cfg.get("ensemble"), labels, individual)
    tables["judges"] = pd.DataFrame(stats_rows)
    out.csv("judge_stats.csv", tables["judges"].drop(columns=["statuses"], errors="ignore"))

    # 4. analyses
    if pairs:
        tables["rq1_agreement"], tables["rq1_shift"], inter = analysis.rq1_tables(labels, pairs, views, ev)
        out.csv("rq1_agreement.csv", tables["rq1_agreement"])
        out.csv("rq1_shift.csv", tables["rq1_shift"])
        out.csv("rq1_judge_agreement.csv", inter)
        if any(f"ctrl:{v}" in views.kind for v in views.varieties()[1:]):
            family = {"confirmatory_judges": individual + ([primary] if primary else []),
                      "confirmatory_varieties": ev.get("confirmatory_varieties") or analysis.CONFIRMATORY_VARIETIES}
            tables["rq1_did"] = analysis.rq1_did(labels, pairs, views, ev, human, **family)
            out.csv("rq1_did.csv", tables["rq1_did"])
            out.csv("rq1_did_bounds.csv", analysis.rq1_did_bounds(labels, pairs, views, ev, human, **family))
        if "null" in views.controls():
            tables["rq1_null"] = analysis.rq1_null(labels, pairs, views, ev)
            out.csv("rq1_null.csv", tables["rq1_null"])
    ranking_pq, gap_pq = {}, {}
    if pool_sae:
        systems, corr, sig, unj, ranking_pq = analysis.rq2_rankings(labels, coll.qrels, runs["sae"], pool_sae, views, ev,
                                                                     extra_views=[NULL_VIEW] if null_pool else ())
        tables["rq2_rank_correlation"], tables["rq2_significance"], tables["rq2_unjudged"] = corr, sig, unj
        out.csv("rq2_systems.csv", systems)
        out.csv("rq2_rank_correlation.csv", corr)
        out.csv("rq2_significance.csv", sig)
        out.csv("rq2_unjudged.csv", unj)
    if pools_variant:
        gaps, gap_pq = analysis.rq2_gaps(labels, coll.qrels, runs, views, ev)
        tables["rq2_gaps"] = gaps
        out.csv("rq2_gaps.csv", gaps)
        out.csv("rq2_gap_inflation.csv", analysis.gap_inflation(gaps))
    if cfg.get("ppi") and (ranking_pq or gap_pq):
        tables["rq3_ppi"] = analysis.rq3_ppi(ranking_pq, gap_pq, ev, cfg["ppi"])
        out.csv("rq3_ppi.csv", tables["rq3_ppi"])

    # 5. nugget judges
    if cfg.get("rag"):
        tables.update(_nugget_stage(cfg, coll, views, runs, cache, ev, out))
    return _finish(summary, tables, out, started)


# ---------------------------------------------------------------- stages

def _variants(queries: dict, cfg: dict, cache: Cache, controls: bool = True) -> list:
    records = dialects.generate_variants(queries, cfg.get("varieties") or [], cfg.get("ablations"),
                                         cfg.get("controls") if controls else None)
    dialects.apply_filter(records, filters.build_filter(cfg.get("filter"), cache=cache))
    return records


def _ensembles(spec, labels: dict, individual: list) -> "str | None":
    """Add the ``ensemble`` judges to ``labels`` and return the primary one's name. ``spec`` is one
    ``{method, judges?, name?}`` or a list of them; the first is primary (it joins the
    confirmatory family), the rest are sensitivity analyses, e.g. the four-judge median of
    the first runs. Default name: ensemble-<method>; default members: every judge."""
    specs = spec if isinstance(spec, list) else [spec] if spec else []
    primary = None
    for e in specs:
        method = e.get("method", "median")
        members = e.get("judges") or individual
        name = e.get("name") or f"ensemble-{method}"
        unknown = sorted(set(members) - set(individual))
        if unknown:
            raise ValueError(f"ensemble {name}: unknown judges {unknown}")
        if name in labels:
            raise ValueError(f"duplicate judge name {name}")
        if len(members) < 2:
            continue
        labels[name] = judge.ensemble({j: labels[j] for j in members}, method)
        primary = primary or name
    return primary


def _human_labels(path: str, views, summary: dict) -> dict:
    """{(qid, view): same need?} from the author's meaning-check labels (amendment A2). Blank and
    'unsure' are left out, so those items are not analysed. A label of a text that is no longer
    the view's text (a control re-selected afterwards) is ignored."""
    labels, stale = {}, 0
    for r in data.read_human_labels(path):
        text, current = (r.get("text") or "").strip(), views.get(r["qid"], r["view"])
        if text and current is not None and " ".join(text.lower().split()) != " ".join(current.lower().split()):
            stale += 1
            continue
        if r["same_need"] in ("yes", "no"):
            labels[(r["qid"], r["view"])] = r["same_need"] == "yes"
    summary["human_labels"] = {"path": str(path), "labels": len(labels), "same_need": sum(labels.values()),
                               "stale_ignored": stale}
    if stale:
        log.warning("human labels %s: %d labels refer to an older text and are ignored", path, stale)
    return labels


def _variant_counts(records: list) -> pd.DataFrame:
    rows = {}
    for r in records:
        row = rows.setdefault(r.view, {"view": r.view, "kind": r.kind, "queries": 0, "changed": 0, "kept": 0,
                                       "dropped_by_filter": 0, "missing": 0})
        row["queries"] += 1
        row["changed"] += int(r.changed)
        row["kept"] += int(r.kept)
        row["dropped_by_filter"] += int(r.changed and not r.kept)
        row["missing"] += int(r.filter_reason == "no variant")
    return pd.DataFrame(list(rows.values()))


def _runs(data_cfg: dict, coll, views, seed: int) -> dict:
    """{view: {system: run}}: simulated for synthetic data, else read from ``runs_dir``."""
    if data_cfg.get("source", "synthetic") == "synthetic":
        n, depth = int(data_cfg.get("systems", 6)), int(data_cfg.get("depth", 10))
        return {v: synthetic.synthetic_runs(views.queries(v), coll, n, depth, seed) for v in views.varieties()}
    if not data_cfg.get("runs_dir"):
        return {}
    runs = data.load_runs_dir(data_cfg["runs_dir"], views.varieties(), depth=data_cfg.get("depth"))
    for view, systems in runs.items():
        kept = set(views.queries(view))
        for name, run in systems.items():
            missing = kept - set(run)
            if missing:
                log.warning("runs %s/%s: %d kept queries have no ranking (they score 0)", view, name, len(missing))
    return runs


def _null_pool(pool_cfg: "dict | None", views) -> bool:
    """``pool.null_view`` (default off): also judge the SAE pool under the null-perturbed query,
    documents fixed, for the RQ2 noise floor (analysis plan amendment 1, section 2). It needs the
    ``null`` control view, i.e. a ``controls`` section that lists "null"."""
    if not (pool_cfg or {}).get("null_view"):
        return False
    if NULL_VIEW not in views.controls():
        raise ValueError('pool.null_view needs the null perturbation: a controls section with view "null"')
    return True


def _judging_plan(pairs: list, pool_sae: dict, pools_variant: dict, views, null_pool: bool = False) -> list:
    need = set()
    for q, d, _ in pairs:                                   # RQ1: every view, incl. ablations
        need.update((q, d, v) for v in views.names if views.get(q, v) is not None)
    for q, docs in pool_sae.items():                        # RQ2 rankings: the variety views
        for v in views.varieties():
            if views.get(q, v) is not None:
                need.update((q, d, v) for d in docs)
    for view, pool in pools_variant.items():                # RQ2 gaps: the run's view and the SAE need
        for q, docs in pool.items():
            for v in (view, "sae"):
                if views.get(q, v) is not None:
                    need.update((q, d, v) for d in docs)
    if null_pool:                                           # RQ2 noise floor (pool.null_view): the SAE
        for q, docs in pool_sae.items():                    # pool under the null-perturbed query
            if views.get(q, NULL_VIEW) is not None:
                need.update((q, d, NULL_VIEW) for d in docs)
    return sorted(need)


def _runner_settings(section: dict, spec: judge.JudgeSpec, **defaults) -> dict:
    merged = {**JUDGE_DEFAULTS, **defaults, **(section or {}), **spec.overrides}
    return {k: merged[k] for k in judge.RUNNER_KEYS}


def _judge_relevance(cfg: dict, coll, views, need: list, cache: Cache, out: _Writer):
    jcfg = cfg.get("judge") or {}
    template = judge.load_template(jcfg.get("prompt_file"))
    system = jcfg.get("system", judge.DEFAULT_SYSTEM)
    passages = coll.texts(sorted({d for _, d, _ in need}))
    labels, stats_rows, rows = {}, [], []
    for js in judge.judge_specs(cfg.get("judges")):
        runner = CachedRunner(judge.build_llm(js, cache), js.name, judge.parse_label_result, judge.LABEL_REMINDER,
                              cutoff_check=judge.cutoff_accepts, **_runner_settings(jcfg, js))
        requests = [Request((q, d, v), judge.relevance_messages(views.get(q, v), passages[d], template, system))
                    for q, d, v in need]
        t0 = time.time()
        results = runner.run(requests)
        labels[js.name] = {key: r["value"] for key, r in results.items()}
        rows += [{"judge": js.name, "qid": q, "docid": d, "view": v, "label": r["value"], "status": r["status"],
                  "attempts": r["attempts"], "cached": r["cached"], "latency_s": r["latency_s"],
                  "stop_reason": r["stop_reason"], "raw": r["raw"]}
                 for (q, d, v), r in results.items()]
        stats_rows.append({**runner.stats(), "spec": js.spec, "requests": len(requests),
                           "wall_s": round(time.time() - t0, 3)})
        log.info("judge %s: %d requests, %d distinct prompts", js.name, len(requests), len(runner.calls))
    out.jsonl("judgments.jsonl", rows)
    out.csv("parse_paths.csv", _parse_paths(rows, views))
    return labels, stats_rows


def _parse_paths(rows: list, views) -> pd.DataFrame:
    """Parse-path counts per judge and condition (amendment 1, section 3): items by final
    parse status, and how many of them needed the retry."""
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["retried"] = df["attempts"] > 1
    out = df.groupby(["judge", "view", "status"], sort=True).agg(items=("qid", "size"), retried=("retried", "sum"))
    out = out.reset_index()
    out.insert(2, "kind", out["view"].map(views.kind))
    return out


def _nugget_stage(cfg: dict, coll, views, runs: dict, cache: Cache, ev: dict, out: _Writer) -> dict:
    rag = cfg["rag"]
    if rag.get("source", "synthetic") == "synthetic":
        topics, tviews, truns = synthetic.make_synthetic_rag(coll, int(rag.get("n_topics", 6))), views, runs
        passages_of = coll.texts
    else:
        topics = {str(r["qid"]): r for r in read_jsonl(rag["topics"])}
        records = _variants({t: v["query"] for t, v in topics.items()}, cfg, cache, controls=False)
        tviews = dialects.Views(records)
        out.jsonl("rag_variants.jsonl", [r.to_dict() for r in records])
        for view in tviews.varieties():
            data.write_tsv_map(out.run_dir.file(f"rag_variants/{view}.tsv"), tviews.queries(view))
        truns = data.load_runs_dir(rag["runs_dir"], tviews.varieties()) if rag.get("runs_dir") else {}
        docs = data.read_docs(rag["passages"])

        def passages_of(ids):
            return {d: docs[d] for d in ids}

    top_k, answer_views = int(rag.get("top_k", 5)), rag.get("answer_views", ["sae"])
    answers, rows = {}, []
    for p in rag.get("pipelines") or []:
        gen = judge.judge_specs([p["generator"]])[0]
        runner = CachedRunner(judge.build_llm(gen, cache), f"generator/{p['name']}", nuggets.parse_answer, None,
                              max_tokens=int(rag.get("answer_max_tokens", 256)), seed=ev["seed"])
        requests = []
        for av in answer_views:
            ranking = (truns.get(av) or {}).get(p["run"])
            if ranking is None:
                log.warning("rag pipeline %s: no %s run for view %s", p["name"], p["run"], av)
                continue
            for tid in topics:
                query = tviews.get(tid, av)
                if query is None or not ranking.get(tid):
                    continue
                texts = passages_of(ranking[tid][:top_k])
                requests.append(Request((p["name"], tid, av), nuggets.answer_messages(query, list(texts.values()))))
        for key, r in runner.run(requests).items():
            if r["value"]:
                answers[key] = r["value"]
                rows.append({"pipeline": key[0], "tid": key[1], "answer_view": key[2], "answer": r["value"]})
    out.jsonl("rag_answers.jsonl", rows)

    score_rows, assign_rows = [], []
    for js in judge.judge_specs(rag.get("judges") or cfg.get("judges")):
        runner = CachedRunner(judge.build_llm(js, cache), js.name, nuggets.parse_nugget_result, nuggets.NUGGET_REMINDER,
                              **_runner_settings(cfg.get("judge") or {}, js,
                                                 max_tokens=int(rag.get("judge_max_tokens", 256))))
        requests = []
        for (pipe, tid, av), answer in sorted(answers.items()):
            texts = [n["text"] for n in topics[tid]["nuggets"]]
            for jv in (tviews.varieties() if av == "sae" else [av, "sae"]):
                query = tviews.get(tid, jv)
                if query is not None:
                    requests.append(Request((pipe, tid, av, jv), nuggets.nugget_messages(query, answer, texts),
                                            meta={"n": len(texts)}))
        for (pipe, tid, av, jv), r in runner.run(requests).items():
            importance = [n.get("importance", "okay") for n in topics[tid]["nuggets"]]
            scores = (nuggets.nugget_scores(r["value"], importance) if r["value"]
                      else dict.fromkeys(("all", "all_strict", "vital", "vital_strict"), float("nan")))
            score_rows.append({"judge": js.name, "pipeline": pipe, "tid": tid, "answer_view": av, "judge_view": jv,
                               "status": r["status"], **scores})
            assign_rows.append({"judge": js.name, "pipeline": pipe, "tid": tid, "answer_view": av, "judge_view": jv,
                                "labels": r["value"], "status": r["status"], "raw": r["raw"]})
    out.jsonl("nugget_judgments.jsonl", assign_rows)
    scores_df = pd.DataFrame(score_rows)
    out.csv("nugget_scores.csv", scores_df)
    shift, gaps = analysis.nugget_tables(scores_df, ev)
    out.csv("nugget_shift.csv", shift)
    out.csv("nugget_gaps.csv", gaps)
    return {"nugget_shift": shift, "nugget_gaps": gaps}


# ---------------------------------------------------------------- summary

def _finish(summary: dict, tables: dict, out: _Writer, started: float) -> dict:
    summary["elapsed_s"] = round(time.time() - started, 2)
    if "judges" in tables:
        summary["judges"] = tables["judges"].to_dict(orient="records")
    summary["outputs"] = sorted(set(out.files)) + ["summary.json", "summary.md"]
    summary["headline"] = _headline(tables)
    out.run_dir.save_json("summary.json", summary)
    out.run_dir.file("summary.md").write_text(_markdown(summary, tables), encoding="utf-8")
    return summary


def _headline(tables: dict) -> dict:
    head = {}
    agree, shift = tables.get("rq1_agreement"), tables.get("rq1_shift")
    if agree is not None and not agree.empty:
        sae = agree[agree.view == "sae"]
        head["kappa_sae"] = {r.judge: round(float(r.kappa), 4) for r in sae.itertuples()}
    if shift is not None and not shift.empty and "mean_shift" in shift:
        var = shift[shift.kind == "variety"]
        head["mean_shift"] = {f"{r.judge}|{r.view}": round(float(r.mean_shift), 4) for r in var.itertuples()
                              if r.mean_shift == r.mean_shift}
    did = tables.get("rq1_did")
    if did is not None and not did.empty:
        head["did"] = {f"{r.judge}|{r.variety}": round(float(r.did), 4) for r in did.itertuples() if r.did == r.did}
    corr = tables.get("rq2_rank_correlation")
    if corr is not None and not corr.empty:
        head["tau_vs_nist"] = {f"{r.judge}|{r.view}": round(float(r.tau_vs_nist), 4) for r in corr.itertuples()
                               if r.tau_vs_nist == r.tau_vs_nist}
    return head


def _fmt(x, nd: int = 3) -> str:
    if isinstance(x, (float, np.floating)):
        return "nan" if np.isnan(x) else f"{x:.{nd}f}"
    return str(x)


def _md_table(df: "pd.DataFrame | None", cols: list, headers: "list | None" = None) -> str:
    if df is None or df.empty:
        return "_no rows_\n"
    cols = [c for c in cols if c in df.columns]
    lines = ["| " + " | ".join(headers or cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(_fmt(v) for v in row) + " |" for row in df[cols].itertuples(index=False)]
    return "\n".join(lines) + "\n"


def _markdown(summary: dict, tables: dict) -> str:
    parts = [f"# Run summary: {summary.get('name')}\n"]
    if summary.get("simulated"):
        parts.append("> **Simulated run** (synthetic data and/or `mock` judges). These numbers only show that the "
                     "pipeline works; they say nothing about real LLM judges.\n")
    parts.append(f"- run dir: `{summary['run_dir']}`\n- elapsed: {summary.get('elapsed_s')} s\n"
                 f"- collection: {json.dumps(summary.get('collection'))}\n- plan: {json.dumps(summary.get('plan'))}\n")
    parts += ["\n## Variants\n", _md_table(tables.get("variants"),
                                           ["view", "kind", "queries", "changed", "kept", "dropped_by_filter", "missing"])]
    parts += ["\n## Judges\n", _md_table(tables.get("judges"),
                                         ["judge", "prompts", "cached", "failed", "retried", "mean_latency_s",
                                          "tokens_in", "tokens_out", "wall_s"])]
    agree = tables.get("rq1_agreement")
    if agree is not None and not agree.empty:
        parts += ["\n## RQ1 -- agreement with NIST labels (need-fixed pairs)\n",
                  _md_table(agree[agree.kind != "ablation"], ["judge", "view", "pairs", "unparsed", "kappa",
                                                              "kappa_binary", "qwk", "fnr", "fpr"])]
    shift = tables.get("rq1_shift")
    if shift is not None and not shift.empty and "mean_shift" in shift:
        s = shift.copy()
        s["shift [95% CI]"] = [f"{_fmt(m)} [{_fmt(lo)}, {_fmt(hi)}]" for m, lo, hi in zip(s.mean_shift, s.ci_lo, s.ci_hi)]
        parts += ["\n## RQ1 -- label shift vs the same judge on the SAE query (rewritten queries only)\n",
                  _md_table(s, ["judge", "view", "n", "queries", "shift [95% CI]", "frac_lost_relevance",
                                "p_shift_bh", "p_equivalent", "fnr_variant", "fnr_sae"])]
    did = tables.get("rq1_did")
    if did is not None and not did.empty:
        d = did.copy()
        d["DiD [95% CI]"] = [f"{_fmt(m)} [{_fmt(lo)}, {_fmt(hi)}]" for m, lo, hi in zip(d.did, d.ci_lo, d.ci_hi)]
        d["90% CI"] = [f"[{_fmt(lo)}, {_fmt(hi)}]" for lo, hi in zip(d.ci90_lo, d.ci90_hi)]
        parts += ["\n## RQ1 -- label shift beyond plain rewording (variety vs matched standard-English control)\n",
                  _md_table(d, ["judge", "variety", "family", "queries", "items", "DiD [95% CI]", "p", "p_bh",
                                "p_tost", "90% CI", "mde", "equivalent"])]
    null = tables.get("rq1_null")
    if null is not None and not null.empty:
        parts += ["\n## RQ1 -- null perturbation (noise floor)\n",
                  _md_table(null, ["judge", "queries", "items", "mean_delta", "ci_lo", "ci_hi", "churn", "churn_ci_lo",
                                   "churn_ci_hi"])]
    parts += ["\n## RQ2 -- system orderings on the SAE-run pool\n",
              _md_table(tables.get("rq2_rank_correlation"), ["judge", "view", "systems", "tau_vs_nist", "tau_ap_vs_nist",
                                                             "tau_vs_judge_sae"]),
              "\nSignificance decisions (paired permutation + BH) vs NIST labels:\n\n",
              _md_table(tables.get("rq2_significance"), ["judge", "view", "pairs", "agreement", "missed", "spurious",
                                                         "reversed", "agreement_vs_judge_sae"]),
              "\nPreviously unjudged pool documents:\n\n",
              _md_table(tables.get("rq2_unjudged"), ["judge", "view", "unjudged_docs", "relevant_rate_view",
                                                     "relevant_rate_sae", "mean_shift", "p_bh"])]
    gaps = tables.get("rq2_gaps")
    if gaps is not None and not gaps.empty:
        mean_gap = gaps.groupby(["view", "judge", "condition"], as_index=False)["gap"].mean()
        parts += ["\n## RQ2 -- measured dialect gap in nDCG@10 (mean over systems)\n",
                  _md_table(mean_gap, ["view", "judge", "condition", "gap"])]
    ppi_df = tables.get("rq3_ppi")
    if ppi_df is not None and not ppi_df.empty:
        parts += ["\n## RQ3 -- prediction-powered inference (coverage of the full-NIST value)\n",
                  _md_table(ppi_df, ["target", "judge", "view", "condition", "n_labeled", "method", "coverage",
                                     "nominal", "width", "mean_abs_bias"])]
    for key, title in (("nugget_shift", "Nugget judges -- assignment shift (answers fixed)"),
                       ("nugget_gaps", "Nugget judges -- measured gap (variant-query answers)")):
        if tables.get(key) is not None and not tables[key].empty:
            parts += [f"\n## {title}\n", _md_table(tables[key], [c for c in tables[key].columns if c != "p_bh"])]
    parts.append("\nFull tables: " + ", ".join(f"`{f}`" for f in summary.get("outputs", [])) + "\n")
    return "".join(parts)
