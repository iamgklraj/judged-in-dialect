#!/usr/bin/env python
"""Secondary and exploratory RQ1 analyses of analysis plan amendment 1, from a saved RQ1 run.

    python scripts/rq1_secondary.py results/full-rq1-v2/<timestamp> [--human-labels CSV] [--manifest JSON]

Amendment 1 is docs/preregistration-amendment-2026-10-16.md. This script does its section 2,
"RQ1, agreement with NIST (secondary)", and three exploratory analyses of its section 4. It
makes no model calls: every label is read from the run.

Inputs come from the run directory: judgments.jsonl, pairs.jsonl, variants.jsonl and config.yaml.
The ensemble judges are not in judgments.jsonl, because the pipeline combines them in memory. They
are rebuilt from the config's ``ensemble`` section with the pipeline's own code.

Items. A cell is one judge and one view. Its items are the RQ1 pairs of the queries that the view
rewrote (and kept), with a parsed label under both the view and the original query ("sae"). They
are therefore identical items for the view and the original. The original-query rows use every
pair with a parsed label; they are not a contrast, so their difference columns are empty.

Human labels apply the confirmatory exclusion rule (amendment A2) to the variety and control views.
A query enters only if the author labelled its variety rewrite and the matched control
(``ctrl:<variety>``) both as same need. The meaning check does not cover the single-feature
ablations or the null perturbation, so those are not restricted. The labels come from
--human-labels, else from the run config's ``human_labels`` (the confirmatory rerun).
--no-human-labels analyses every kept rewrite.

Writes results/rq1-secondary/<UTC timestamp>/:
  rq1_secondary.csv     judge x view: items; qwk and qwk_original; qwk_diff = qwk - qwk_original,
                        with a paired 95% query-cluster bootstrap CI; kappa (unweighted, four
                        levels); kappa_binary (grade >= 2); signed_bias = mean(judge - NIST);
                        kendall_tau_b (labels against NIST grades)
  transitions.csv       judge x view: the 4x4 counts from the original-query label to the view
                        label, in long format
  shift_by_grade.csv    judge x view x NIST grade: items, queries, mean label shift with a 95%
                        query-cluster bootstrap CI (exploratory)
  dl20_replication.csv  judge x view, TREC DL 2020 queries only: the mean shift, and the
                        difference in differences where the view has a matched control
                        (exploratory)
  summary.md

Reading these CSVs with pandas: the null perturbation's view is named "null", which pd.read_csv
turns into NaN by default. Read them with pd.read_csv(path, keep_default_na=False, na_values=[""]).

The bootstrap resamples queries with replacement, 10,000 times (--n-boot), with the run's seed.
The draws are those of researchkit's stats.bootstrap_ci for the same seed and queries, vectorized.
"""

import argparse
import dataclasses
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy import stats as st

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(PROJECT / "vendor"))

from researchkit import RunDir, read_jsonl  # noqa: E402

from p01_dialect_llm_judges import analysis, data, dialects, metrics, pipeline  # noqa: E402

ORIGINAL = "sae"          # the pipeline's name for the original-query view
LEVELS = (0, 1, 2, 3)     # TREC DL passage grades, and the judges' labels
NAN = float("nan")
COLUMNS = ["judge", "view", "kind", "items", "qwk", "qwk_original", "qwk_diff", "qwk_diff_ci_lo", "qwk_diff_ci_hi",
           "kappa", "kappa_binary", "signed_bias", "kendall_tau_b"]
TRANSITION_COLUMNS = ["judge", "view", "kind", "original_label", "view_label", "count"]
GRADE_COLUMNS = ["judge", "view", "kind", "grade", "items", "queries", "mean_delta", "ci_lo", "ci_hi"]
DL20_COLUMNS = ["judge", "view", "kind", "queries", "items", "mean_shift", "ci_lo", "ci_hi", "p", "p_method",
                "control", "did_queries", "did_items", "did", "did_ci_lo", "did_ci_hi", "did_p", "did_p_method"]

_K = len(LEVELS)
_W = np.subtract.outer(np.arange(_K), np.arange(_K)) ** 2 / (_K - 1) ** 2     # quadratic disagreement weights


# ---------------------------------------------------------------- the saved run

def _ensemble_name(spec: dict) -> str:
    return spec.get("name") or f"ensemble-{spec.get('method', 'median')}"


def load_run(run: Path) -> dict:
    """The run's config, RQ1 pairs [(qid, docid, grade)], Views, and labels {judge: {(qid, docid,
    view): label or None}}. The ensembles of the config are rebuilt with pipeline._ensembles, as
    the pipeline built them. An ensemble already present in judgments.jsonl is kept as is."""
    run = Path(run)
    cfg = yaml.safe_load((run / "config.yaml").read_text(encoding="utf-8")) or {}
    pairs = [(str(r["qid"]), str(r["docid"]), int(r["grade"])) for r in read_jsonl(run / "pairs.jsonl")]
    fields = {f.name for f in dataclasses.fields(dialects.VariantRecord)}
    views = dialects.Views([dialects.VariantRecord(**{k: v for k, v in r.items() if k in fields})
                            for r in read_jsonl(run / "variants.jsonl")])
    labels = {}
    for r in read_jsonl(run / "judgments.jsonl"):
        labels.setdefault(r["judge"], {})[(str(r["qid"]), str(r["docid"]), r["view"])] = r["label"]
    individual = [j for j in labels if not j.startswith("ensemble")]
    spec = cfg.get("ensemble")
    specs = spec if isinstance(spec, list) else [spec] if spec else []
    rebuilt = [e for e in specs if _ensemble_name(e) not in labels]
    pipeline._ensembles(rebuilt, labels, individual)
    made = [e for e in specs if _ensemble_name(e) in labels]          # the first one made is primary
    ensembles = [{"name": _ensemble_name(e), "method": e.get("method", "median"),
                  "judges": list(e.get("judges") or individual), "primary": i == 0,
                  "rebuilt": e in rebuilt} for i, e in enumerate(made)]
    return {"cfg": cfg, "pairs": pairs, "views": views, "labels": labels, "individual": individual,
            "ensembles": ensembles}


def _variety_of(views, view: str) -> "str | None":
    """The variety whose meaning check covers ``view``: the variety itself or its matched control."""
    if views.kind.get(view) == "variety":
        return view
    if view.startswith("ctrl:"):
        return view.split(":", 1)[1]
    return None


def analysed_queries(views, view: str, human: "dict | None" = None) -> set:
    """Queries whose pairs enter the cells of ``view``. For the original view, every query; for
    any other view, the queries it rewrote and kept. With ``human`` ({(qid, view): same need?}),
    a variety or control view also drops each query whose variety rewrite and matched control
    the author did not both label same need (amendment A2, the confirmatory exclusion rule)."""
    if views.kind.get(view) == "reference":
        return {q for q, v in views.text if v == view}
    queries = {q for q, v in views.changed if v == view}
    variety = _variety_of(views, view)
    if human is None or variety is None:
        return queries
    return {q for q in queries if human.get((q, variety)) is True and human.get((q, f"ctrl:{variety}")) is True}


def cell_items(lab: dict, pairs: list, queries: set, view: str) -> list:
    """[(qid, label under ``view``, label under the original, NIST grade)] for the pairs of
    ``queries`` whose labels under both are parsed: identical items for the view and the original."""
    out = []
    for q, d, g in pairs:
        if q not in queries:
            continue
        a, b = lab.get((q, d, view)), lab.get((q, d, ORIGINAL))
        if a is None or b is None:
            continue
        if not {a, b, g} <= set(LEVELS):
            raise ValueError(f"labels and grades must be in {LEVELS}: {(q, d, view)} has {a}, {b}, grade {g}")
        out.append((q, int(a), int(b), int(g)))
    return out


# ---------------------------------------------------------------- statistics

def qwk_from_counts(counts) -> np.ndarray:
    """Quadratic-weighted kappa from 4x4 confusion counts (any leading shape). It gives the value
    of metrics.quadratic_weighted_kappa on the items behind the counts: 1.0 when the expected
    weighted disagreement is 0, and NaN for no items."""
    c = np.asarray(counts, dtype=float)
    n = c.sum(axis=(-2, -1))
    observed = (c * _W).sum(axis=(-2, -1))
    with np.errstate(divide="ignore", invalid="ignore"):
        expected = np.einsum("...i,ij,...j->...", c.sum(axis=-1), _W, c.sum(axis=-2)) / n
        out = np.where(expected == 0, 1.0, 1.0 - observed / expected)
    return np.where(n == 0, NAN, out)


def cluster_bootstrap_ci(per_cluster, statistic, n_boot: int, alpha: float, seed: int) -> "tuple[float, float]":
    """Percentile CI of ``statistic`` under a bootstrap that resamples whole clusters (queries).

    ``per_cluster`` stacks additive per-query statistics, queries in sorted order. A resample is
    the sum over the drawn queries, and ``statistic`` maps the (n_boot, ...) stack of sums to
    n_boot values. The draws are those of researchkit's ``stats.bootstrap_ci(..., seed=seed,
    clusters=qids)``, which loops over resamples; this computes all of them at once. NaN for
    fewer than two queries, as in the pipeline's tables."""
    s = np.asarray(per_cluster, dtype=float)
    g = len(s)
    if g < 2:
        return NAN, NAN
    pick = np.random.default_rng(seed).integers(0, g, size=(n_boot, g))
    counts = np.bincount((np.arange(n_boot)[:, None] * g + pick).ravel(), minlength=n_boot * g).reshape(n_boot, g)
    boots = statistic(np.tensordot(counts.astype(float), s, axes=(1, 0)))
    lo, hi = np.quantile(boots, [alpha / 2, 1 - alpha / 2])
    return float(lo), float(hi)


def _positions(qids) -> "tuple[list, dict]":
    uq = sorted(set(qids))
    return uq, {q: i for i, q in enumerate(uq)}


def qwk_diff_ci(items: list, ev: dict) -> "tuple[float, float]":
    """Paired query-cluster bootstrap CI of QWK(view) - QWK(original) on ``items``: each
    resample redraws the queries once and recomputes both kappas on the same items."""
    uq, pos = _positions(it[0] for it in items)
    s = np.zeros((len(uq), 2, _K, _K))
    for q, a, b, g in items:
        s[pos[q], 0, a, g] += 1
        s[pos[q], 1, b, g] += 1
    return cluster_bootstrap_ci(s, lambda t: qwk_from_counts(t[:, 0]) - qwk_from_counts(t[:, 1]),
                                ev["n_boot"], ev["alpha"], ev["seed"])


def mean_ci(qids, values, ev: dict) -> "tuple[float, float]":
    """Query-cluster bootstrap CI of the item mean of ``values``."""
    uq, pos = _positions(qids)
    s = np.zeros((len(uq), 2))
    for q, v in zip(qids, values):
        s[pos[q]] += (float(v), 1.0)
    return cluster_bootstrap_ci(s, lambda t: t[:, 0] / t[:, 1], ev["n_boot"], ev["alpha"], ev["seed"])


def kendall_tau_b(x, y) -> float:
    """Kendall's tau-b; NaN when either side is constant (undefined)."""
    x, y = np.asarray(x), np.asarray(y)
    if len(x) < 2 or len(np.unique(x)) < 2 or len(np.unique(y)) < 2:
        return NAN
    return float(st.kendalltau(x, y, variant="b").statistic)


# ---------------------------------------------------------------- amendment 1, section 2 (secondary)

def _agreement_row(judge: str, view: str, kind: str, items: list, ev: dict) -> dict:
    row = dict.fromkeys(COLUMNS, NAN)
    row.update(judge=judge, view=view, kind=kind, items=len(items))
    if not items:
        return row
    _, a, b, g = (np.array(x) for x in zip(*items))
    t = int(ev["rel_threshold"])
    on_view, on_original = metrics.agreement(a, g, t), metrics.agreement(b, g, t)
    row.update(qwk=on_view["qwk"], qwk_original=on_original["qwk"], kappa=on_view["kappa"],
               kappa_binary=on_view["kappa_binary"], signed_bias=on_view["mean_error"],
               kendall_tau_b=kendall_tau_b(a, g))
    if kind != "reference":
        row["qwk_diff"] = row["qwk"] - row["qwk_original"]
        row["qwk_diff_ci_lo"], row["qwk_diff_ci_hi"] = qwk_diff_ci(items, ev)
    return row


def _transition_rows(judge: str, view: str, kind: str, items: list) -> list:
    counts = np.zeros((_K, _K), dtype=int)
    for _, a, b, _ in items:
        counts[b, a] += 1                                  # original-query label -> view label
    return [{"judge": judge, "view": view, "kind": kind, "original_label": LEVELS[i], "view_label": LEVELS[j],
             "count": int(counts[i, j])} for i in range(_K) for j in range(_K)]


def _grade_rows(judge: str, view: str, kind: str, items: list, ev: dict) -> list:
    rows = []
    for grade in LEVELS:
        sub = [(q, a - b) for q, a, b, g in items if g == grade]
        row = {"judge": judge, "view": view, "kind": kind, "grade": grade, "items": len(sub),
               "queries": len({q for q, _ in sub}), "mean_delta": NAN, "ci_lo": NAN, "ci_hi": NAN}
        if sub:
            qs, delta = zip(*sub)
            row["mean_delta"] = float(np.mean(delta))
            row["ci_lo"], row["ci_hi"] = mean_ci(qs, delta, ev)
        rows.append(row)
    return rows


def secondary_tables(labels: dict, pairs: list, views, ev: dict, human: "dict | None" = None):
    """(rq1_secondary, transitions, shift_by_grade): every judge x view, on identical items.
    Transitions and shifts leave out the original view, where nothing can move."""
    populations = {view: analysed_queries(views, view, human) for view in views.names}
    rows, transitions, by_grade = [], [], []
    for judge, lab in labels.items():
        for view in views.names:
            kind = views.kind[view]
            items = cell_items(lab, pairs, populations[view], view)
            rows.append(_agreement_row(judge, view, kind, items, ev))
            if kind != "reference":
                transitions += _transition_rows(judge, view, kind, items)
                by_grade += _grade_rows(judge, view, kind, items, ev)
    return (pd.DataFrame(rows, columns=COLUMNS), pd.DataFrame(transitions, columns=TRANSITION_COLUMNS),
            pd.DataFrame(by_grade, columns=GRADE_COLUMNS))


# ---------------------------------------------------------------- TREC DL 2020 alone (exploratory)

_YEAR = re.compile(r"trec-dl-(\d{4})")


def _source_folder(manifest: Path, src: str) -> Path:
    p = Path(src)
    for folder in (p, manifest.parent.parent / p.name, manifest.parent / p):
        if (folder / "queries.tsv").is_file():
            return folder
    raise FileNotFoundError(f"{manifest}: source {src} has no queries.tsv")


def _year_label(text: str) -> "str | None":
    hit = _YEAR.search(text)
    return f"DL{hit.group(1)[2:]}" if hit else None


def query_collections(manifest) -> dict:
    """{qid: 'DL19' | 'DL20' | ...} from a data folder's manifest.json. A merged folder lists its
    ``sources``, each with its own queries.tsv and a manifest naming the TREC DL dataset (e.g.
    msmarco-passage/trec-dl-2020/judged). A single-year folder names its dataset itself. The
    qids alone cannot tell the years apart: their ranges interleave."""
    manifest = Path(manifest)
    m = json.loads(manifest.read_text(encoding="utf-8"))
    if m.get("sources"):
        folders = [_source_folder(manifest, s) for s in m["sources"]]
    else:
        folders = [manifest.parent]
    out = {}
    for folder in folders:
        sub = folder / "manifest.json"
        dataset = json.loads(sub.read_text(encoding="utf-8")).get("dataset", "") if sub.is_file() else ""
        label = _year_label(dataset) or _year_label(folder.name)
        if label is None:
            raise ValueError(f"{folder}: cannot tell which TREC DL year it holds (dataset {dataset!r})")
        for q in data.read_tsv_map(folder / "queries.tsv"):
            if out.get(q, label) != label:
                raise ValueError(f"query {q} is in two TREC DL years ({out[q]} and {label})")
            out[q] = label
    return out


def default_manifest(cfg: dict) -> "Path | None":
    """manifest.json next to the run's ``data.queries``, if there is one."""
    queries = (cfg.get("data") or {}).get("queries")
    path = Path(queries).parent / "manifest.json" if queries else None
    return path if path is not None and path.is_file() else None


def dl20_replication(labels: dict, pairs: list, views, ev: dict, dl20: set,
                     human: "dict | None" = None) -> pd.DataFrame:
    """judge x non-original view on the TREC DL 2020 queries only. The mean shift (view label -
    original label) is taken on identical items, with a 95% query-cluster bootstrap CI and a
    two-sided query-level sign-flip p (exact for at most exact_max_queries queries). For a
    variety with a matched control, analysis.rq1_did gives the difference in differences on the
    same queries."""
    sub = [p for p in pairs if p[0] in dl20]
    did = analysis.rq1_did(labels, sub, views, ev, human)
    did = did.set_index(["judge", "variety"]) if len(did) else None
    targets = [(v, analysed_queries(views, v, human) & dl20) for v in views.names if views.kind[v] != "reference"]
    rows = []
    for judge, lab in labels.items():
        for view, queries in targets:
            items = cell_items(lab, sub, queries, view)
            row = {**dict.fromkeys(DL20_COLUMNS, NAN), "judge": judge, "view": view, "kind": views.kind[view],
                   "queries": len({it[0] for it in items}), "items": len(items), "p_method": "", "control": "",
                   "did_p_method": ""}
            if items:
                qs = [it[0] for it in items]
                delta = np.array([it[1] - it[2] for it in items], dtype=float)
                row["mean_shift"] = float(delta.mean())
                row["ci_lo"], row["ci_hi"] = mean_ci(qs, delta, ev)
                _, mv = analysis._by_query(qs, [it[1] for it in items])
                _, mo = analysis._by_query(qs, [it[2] for it in items])
                row["p"], row["p_method"] = analysis._sign_flip(mv, mo, ev)
            if did is not None and (judge, view) in did.index:
                r = did.loc[(judge, view)]
                row.update(control=r["control"], did_queries=int(r["queries"]), did_items=int(r["items"]),
                           did=r["did"], did_ci_lo=r["ci_lo"], did_ci_hi=r["ci_hi"], did_p=r["p"],
                           did_p_method=r["p_method"])
            rows.append(row)
    return pd.DataFrame(rows, columns=DL20_COLUMNS).astype({"did_queries": "Int64", "did_items": "Int64"})


# ---------------------------------------------------------------- summary.md

_fmt, _md_table = pipeline._fmt, pipeline._md_table


def _ci(point, lo, hi) -> str:
    return "--" if point != point else f"{_fmt(point)} [{_fmt(lo)}, {_fmt(hi)}]"


def summary_markdown(info: dict, secondary: pd.DataFrame, by_grade: pd.DataFrame,
                     dl20: "pd.DataFrame | None") -> str:
    parts = ["# RQ1: secondary and exploratory analyses (analysis plan amendment 1)\n"]
    if info["simulated"]:
        parts.append("\n> **Simulated run** (synthetic data and/or `mock` judges). These numbers only show that the "
                     "analysis works; they say nothing about real LLM judges.\n")
    ens = "; ".join(f"`{e['name']}` = {e['method']} of {', '.join(e['judges'])}"
                    f" ({'primary' if e['primary'] else 'sensitivity'}"
                    f"{', rebuilt from the config' if e['rebuilt'] else ''})" for e in info["ensembles"])
    parts.append(f"\n- source run: `{info['run']}` ({info['name']}); {info['pairs']} RQ1 pairs over {info['queries']} "
                 f"queries\n- judges: {', '.join(info['judges'])}\n- ensembles: {ens or 'none'}\n")
    h = info.get("human")
    if h:
        parts.append(f"- exclusion rule (amendment A2, confirmatory): human labels `{h['path']}` (from {h['source']}): "
                     f"{h['labels']} labels, {h['same_need']} same need, {h['stale_ignored']} ignored as stale. A "
                     "variety or control query is analysed only if its variety rewrite and its matched control are "
                     "both labelled same need. The single-feature ablations and the null perturbation have no human "
                     "labels and are not restricted.\n")
    else:
        parts.append(f"- exclusion rule: none, so every kept rewrite is analysed (the run's filter: "
                     f"`{info['filter']}`). This is the all-rewrites sensitivity analysis of A2, or a filter's when "
                     "the run applied one.\n")
    parts.append(f"- items: in each judge x view cell, the RQ1 pairs of the queries the view rewrote, with a parsed "
                 f"label under both the view and the original query (`{ORIGINAL}`). They are identical items for "
                 "the view and the original. The original-query rows use every pair with a parsed label.\n"
                 f"- uncertainty: a query-cluster bootstrap with {info['n_boot']:,} resamples, seed {info['seed']}, "
                 f"and percentile {1 - info['alpha']:.0%} CIs. p is a two-sided query-level sign-flip test "
                 f"({info['n_perm']:,} flips; exact for at most {info['exact_max_queries']} queries) and is not "
                 "adjusted for multiplicity.\n")
    counts = info["view_queries"]
    parts += ["\nQueries analysed per view (rewritten and kept -> analysed):\n\n",
              _md_table(pd.DataFrame([{"view": v, "kind": k, "rewritten": r, "analysed": a} for v, k, r, a in counts]),
                        ["view", "kind", "rewritten", "analysed"])]

    s = secondary[secondary.kind != "ablation"].copy()
    s["qwk_diff [95% CI]"] = [_ci(m, lo, hi) for m, lo, hi in zip(s.qwk_diff, s.qwk_diff_ci_lo, s.qwk_diff_ci_hi)]
    parts += ["\n## Agreement with NIST (secondary, amendment section 2)\n\n",
              "Quadratic-weighted kappa per judge and view against NIST, on identical items; qwk_diff = qwk - "
              "qwk_original, with a paired bootstrap CI. The single-feature ablations are in `rq1_secondary.csv`. "
              "The 4x4 transition counts (original-query label -> view label) are in `transitions.csv`.\n\n",
              _md_table(s, ["judge", "view", "items", "qwk", "qwk_original", "qwk_diff [95% CI]", "kappa",
                            "kappa_binary", "signed_bias", "kendall_tau_b"])]

    g = by_grade[by_grade.kind == "variety"]
    if len(g):
        cell = g.assign(v=[f"{_fmt(m)} ({n})" for m, n in zip(g.mean_delta, g["items"])])
        wide = cell.pivot_table(index=["judge", "view"], columns="grade", values="v", aggfunc="first", sort=False)
        wide.columns = [f"grade {c}" for c in wide.columns]
        parts += ["\n## Exploratory (amendment section 4)\n\n### Label shift by NIST grade\n\n"
                  "Mean label shift (view - original) on identical items by NIST grade, with the number of items. "
                  "Variety views here; every view, with bootstrap CIs, is in `shift_by_grade.csv`.\n\n",
                  _md_table(wide.reset_index(), ["judge", "view"] + list(wide.columns))]
    parts.append("\n### TREC DL 2020 alone\n\n")
    if dl20 is None:
        parts.append(f"Not computed: {info['dl20_note']}\n")
    else:
        d = dl20[dl20.kind == "variety"].copy()
        d["shift [95% CI]"] = [_ci(m, lo, hi) for m, lo, hi in zip(d.mean_shift, d.ci_lo, d.ci_hi)]
        d["DiD [95% CI]"] = [_ci(m, lo, hi) for m, lo, hi in zip(d.did, d.did_ci_lo, d.did_ci_hi)]
        d["did_queries"] = ["--" if pd.isna(n) else int(n) for n in d.did_queries]
        parts += [f"{info['dl20_note']} Shown are the variety views: the mean shift on identical items and, where "
                  "the variety has a matched control, the difference in differences of `rq1_did` (both restricted "
                  "to these queries). Every view is in `dl20_replication.csv`.\n\n",
                  _md_table(d, ["judge", "view", "queries", "items", "shift [95% CI]", "p", "did_queries",
                                "DiD [95% CI]", "did_p"])]
    parts.append("\nFiles: " + ", ".join(f"`{f}`" for f in info["files"]) + ". The null perturbation's view is "
                 'named `null`, which pandas reads as NaN by default: use `pd.read_csv(path, keep_default_na=False, '
                 'na_values=[""])`.\n')
    return "".join(parts)


# ---------------------------------------------------------------- command line

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", type=Path, help="saved RQ1 run (judgments.jsonl, pairs.jsonl, variants.jsonl, config.yaml)")
    human_arg = ap.add_mutually_exclusive_group()
    human_arg.add_argument("--human-labels", type=Path,
                           help="human-labels CSV (scripts/make_meaning_sheet.py --load), which applies the "
                                "confirmatory exclusion rule; default: the run config's human_labels, if any")
    human_arg.add_argument("--no-human-labels", action="store_true",
                           help="ignore the run config's human_labels and analyse every kept rewrite")
    ap.add_argument("--manifest", type=Path,
                    help="manifest.json of the merged TREC DL 2019+2020 data, for the DL 2020 split; default: the "
                         "one next to the run config's data.queries")
    ap.add_argument("--n-boot", type=int, default=10_000, help="bootstrap resamples (default 10,000)")
    ap.add_argument("--n-perm", type=int, default=10_000, help="random sign flips for p (default 10,000)")
    ap.add_argument("--results-dir", default="results", help="outputs go to <results-dir>/rq1-secondary/<UTC>/")
    args = ap.parse_args(argv)

    run = load_run(args.run)
    cfg, pairs, views, labels = run["cfg"], run["pairs"], run["views"], run["labels"]
    if not pairs or ORIGINAL not in views.kind or not labels:
        raise SystemExit(f"{args.run}: needs RQ1 pairs, the original-query view '{ORIGINAL}' and judge labels")
    seed = int(cfg.get("seed", 0))
    ev = {**pipeline.EVAL_DEFAULTS, **(cfg.get("evaluation") or {}), "seed": seed, "n_boot": args.n_boot,
          "n_perm": args.n_perm}

    human_path, human_source = None, None
    if args.human_labels:
        human_path, human_source = args.human_labels, "--human-labels"
    elif cfg.get("human_labels") and not args.no_human_labels:
        human_path, human_source = Path(cfg["human_labels"]), "the run's config"
    loaded = {}
    human = pipeline._human_labels(str(human_path), views, loaded) if human_path else None

    manifest = args.manifest or default_manifest(cfg)
    run_queries = sorted({q for q, _, _ in pairs})
    dl20, dl20_note = None, ""
    if manifest is None:
        dl20_note = "no data manifest (pass --manifest) to tell TREC DL 2019 from 2020 queries."
    else:
        years = query_collections(manifest)
        dl20 = {q for q in run_queries if years.get(q) == "DL20"}
        unknown = sum(q not in years for q in run_queries)
        dl20_note = (f"TREC DL 2020: {len(dl20)} of the run's {len(run_queries)} queries (`{manifest}`"
                     f"{f'; {unknown} queries not in it' if unknown else ''}).")
        if not dl20:
            dl20, dl20_note = None, f"the run has no TREC DL 2020 query in `{manifest}`."

    out = RunDir(args.results_dir, "rq1-secondary", {
        "source_run": str(args.run), "human_labels": str(human_path) if human_path else None,
        "human_labels_source": human_source, "manifest": str(manifest) if manifest else None,
        "n_boot": args.n_boot, "n_perm": args.n_perm, "seed": seed, "alpha": ev["alpha"],
        "rel_threshold": ev["rel_threshold"], "exact_max_queries": int(ev.get("exact_max_queries", 20)),
        "original_view": ORIGINAL})
    secondary, transitions, by_grade = secondary_tables(labels, pairs, views, ev, human)
    files = ["rq1_secondary.csv", "transitions.csv", "shift_by_grade.csv"]
    secondary.to_csv(out.file("rq1_secondary.csv"), index=False)
    transitions.to_csv(out.file("transitions.csv"), index=False)
    by_grade.to_csv(out.file("shift_by_grade.csv"), index=False)
    replication = None
    if dl20:
        replication = dl20_replication(labels, pairs, views, ev, dl20, human)
        replication.to_csv(out.file("dl20_replication.csv"), index=False)
        files.append("dl20_replication.csv")
    files.append("summary.md")

    info = {"run": str(args.run), "name": cfg.get("name"), "simulated": pipeline._is_simulated(cfg),
            "pairs": len(pairs), "queries": len(run_queries), "judges": list(labels), "ensembles": run["ensembles"],
            "filter": json.dumps(cfg.get("filter") or {"kind": "none"}), "n_boot": args.n_boot, "n_perm": args.n_perm,
            "seed": seed, "alpha": ev["alpha"], "exact_max_queries": int(ev.get("exact_max_queries", 20)),
            "dl20_note": dl20_note, "files": files,
            "human": {**loaded["human_labels"], "source": human_source} if human_path else None,
            "view_queries": [(v, views.kind[v], len({q for q, x in views.changed if x == v})
                              if views.kind[v] != "reference" else "--",
                              len(analysed_queries(views, v, human))) for v in views.names]}
    out.file("summary.md").write_text(summary_markdown(info, secondary, by_grade, replication), encoding="utf-8")
    print(f"-> {out.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
