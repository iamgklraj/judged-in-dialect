#!/usr/bin/env python
"""Amendment 3's pre-specified sensitivity analysis: do the amended and the as-registered runs reach
the same conclusions?

    python scripts/a3_sensitivity.py \\
        --pair results/full-rq1-v2-a3-human/<ts> results/full-rq1-v2-human/<ts> \\
        --pair results/rq1-mitigation/<ts, amended runs> results/rq1-mitigation/<ts, as-registered runs> \\
        --pair results/full-rq2-a3/<ts> results/full-rq2/<ts> \\
        [--tex paper/tables/tab_a3_sensitivity.tex] [--results-dir results] [--allow-config-diff KEY ...]

Amendment 3 is docs/preregistration-amendment-3-2026-10-19.md. Its section 3 makes the runs with the
cut-off rule (judge.cutoff_rule=true, ``make full-a3``) confirmatory, and the same analyses on the
as-registered runs a pre-specified sensitivity analysis: "For each contrast, report whether the
conclusions agree: the BH decision and the TOST classification are the same (amendment 2 section 2's
definition)". This script makes that comparison from the saved tables. It calls no model and
recomputes no statistic: it compares the decisions that the analyses wrote.

Each --pair is AMENDED REGISTERED, two directories of the same kind:
  * two pipeline runs of one registered config, the amended one with judge.cutoff_rule=true and the
    other without it (configs/full_rq1_v2.yaml with the same human_labels, configs/full_rq2.yaml);
  * two scripts/rq1_mitigation.py outputs, one on the amended runs, one on the as-registered runs,
    with the same human labels and settings;
  * two scripts/rq2_human_gaps.py outputs (the confirmatory RQ2 gaps, on the human-validated rewrites),
    one of the amended RQ2 run and one of the as-registered RQ2 run, with the same human labels.
The script stops unless the two configs are identical apart from the run name and the cut-off rule
(mitigation and rq2_human_gaps outputs: apart from their source runs), the amended side has the rule on
for every judge, and the as-registered side has it off. --allow-config-diff accepts a named difference, e.g. a key added
to a config after the as-registered run; it is recorded in the output.

Tables compared, whichever both directories have. A contrast is one row. Its conclusions agree when
every decision it has is the same in both runs:
  rq1_did.csv            RQ1 difference in differences (pipeline runs; confirmatory in the five-judge
                         v2 design): judge x variety. BH decision: p_bh <= fdr_q, in the 'confirmatory'
                         family only. TOST classification: 'equivalent' (TOST p < alpha and MDE <=
                         margin, amendment 1 notes). Rows outside the family (Chicano English, the
                         four-judge median) are listed but not classified.
  rq1_shift.csv          RQ1 raw label shift (pipeline runs; the plan's measure): judge x view. BH
                         decision: p_shift_bh <= fdr_q; TOST classification: p_equivalent < alpha.
  prompt_robustness.csv  amendment 2, P2 (rq1_mitigation outputs): judge x variety. BH decision:
                         bh_significant_p2 (BH across 2 judges x 5 varieties); TOST: equivalent_p2;
                         classification: agree (P2's conclusions agree with UMBRELA's).
  mitigation_effects.csv amendment 2, M1 and M2 (rq1_mitigation outputs): mitigation x judge x variety.
                         BH decision: rejects (p_bh <= fdr_q, 20 contrasts). No TOST of its own; the
                         classification 'conclusion' (no reduction / reduces / removes [at a cost in
                         agreement]) includes DiD^M's TOST.
  rq2_gaps.csv           RQ2 measured gaps (pipeline runs, and scripts/rq2_human_gaps.py outputs, which
                         are the confirmatory ones): view x system x judge x condition. BH decision:
                         p_bh <= fdr_q (BH within judge x condition). No TOST.
RQ2 orderings (Kendall's tau, tau_AP) and RQ3 coverage have no BH decision or TOST classification, so
amendment 2's agreement is not defined for them. Report their amended and as-registered values side
by side instead. The design columns of each contrast must be equal in both runs: its family, and for
rq1_did the queries eligible and excluded by the human labels, so both runs used the same labels.

For two pipeline runs with judgments.jsonl, the script also counts what the rule did, per judge and
view (amendment 3 section 3, "Reported"):
  - first replies the rule rejected, which took the retry;
  - retries the rule rejected that the as-registered run had accepted;
  - recovered labels, and labels still missing;
  - labels the rule changed;
  - missing labels in each run, with plan.md G1's flag for a judge whose amended labels are more
    than 2% missing.
Items the rule did not touch must keep their labels; any other change is counted as unexpected.
--count AMENDED REGISTERED adds a pair of pipeline runs to this accounting only (no agreement rows), e.g.
the M1, M2, P2 and RQ2 noise-floor runs, whose own tables are not the pre-specified analyses.

Writes results/a3-sensitivity/<UTC timestamp>/:
  a3_sensitivity.csv      one row per contrast: the pair, analysis, table, family, whether it is
                          classified, the contrast, both estimates and their difference, both item
                          counts, both adjusted p, both BH decisions (same_bh), both TOST
                          classifications (same_tost), both pre-specified classifications
                          (same_class), and agree (empty for a row outside every family)
  a3_summary.csv          per pair and analysis: classified contrasts, how many have the same BH
                          decision, TOST classification and classification, how many agree, and the
                          contrasts that differ
  cutoff_accounting.csv   pipeline pairs with judgments.jsonl: the counts above, per judge and view,
                          and per judge over all views (view "(all)")
  tab_a3_sensitivity.tex  the LaTeX table (also written to --tex), with "% run:" lines that name this
                          output and every input directory, and the exact summary in comments
  summary.md
Only the output folder is printed.
"""

import argparse
import copy
import importlib.util
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Callable, Optional

import numpy as np
import pandas as pd
import yaml

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(PROJECT / "vendor"))

from researchkit import RunDir, read_jsonl  # noqa: E402

from p01_dialect_llm_judges import pipeline  # noqa: E402


def _script(name: str):
    """A sibling script as a module (under a private name, so nothing else on sys.path is shadowed)."""
    spec = importlib.util.spec_from_file_location(f"_a3_sensitivity_{name}", PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pt = _script("paper_tables")      # display names of judges and varieties
NAN = float("nan")
CUTOFF = "cutoff_rule"
PARSED = {"ok", "fraction", "bare", "fallback"}      # judge.parse_label statuses that carry a label
SHOW_DIFFER = 6                                      # contrasts named per table row; the CSV has all


# ---------------------------------------------------------------- cells

def read_table(path: Path) -> pd.DataFrame:
    """A saved CSV read back exactly: only empty cells are missing (pandas would turn the view name
    "null" into NaN), and floats round-trip."""
    return pd.read_csv(path, keep_default_na=False, na_values=[""], float_precision="round_trip")


def missing(x) -> bool:
    if x is None:
        return True
    if isinstance(x, str):
        return x.strip() == ""
    try:
        return bool(x != x)
    except (TypeError, ValueError):
        return False


def as_bool(x) -> Optional[bool]:
    """A boolean cell as True, False or None (empty, NaN, None, or text that is not a boolean)."""
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if missing(x):
        return None
    if isinstance(x, str):
        return {"true": True, "false": False}.get(x.strip().lower())
    if isinstance(x, (int, float, np.integer, np.floating)):
        return bool(x)
    return None


def as_float(x) -> float:
    try:
        return NAN if missing(x) else float(x)
    except (TypeError, ValueError):
        return NAN


def as_text(x) -> Optional[str]:
    if missing(x):
        return None
    b = as_bool(x)
    return str(b) if b is not None else str(x).strip()


def same(a, b) -> Optional[bool]:
    """Whether two decisions are the same; None when neither run has the decision."""
    if a is None and b is None:
        return None
    return a == b


# ---------------------------------------------------------------- the tables and their decisions

def _has_p(column: str):
    """A row is a contrast with a BH decision when its adjusted p exists (the table's BH families)."""
    def classified(row) -> bool:
        p = as_float(row.get(column))
        return p == p
    return classified


def _did_tost(row, ev: dict) -> Optional[bool]:
    if "equivalent" in row.index and as_bool(row["equivalent"]) is not None:
        return as_bool(row["equivalent"])
    p, mde = as_float(row.get("p_tost")), as_float(row.get("mde"))
    if p != p or mde != mde:
        return None
    return bool(p < ev["alpha"] and mde <= ev["margin"])


def _shift_tost(row, ev: dict) -> Optional[bool]:
    p = as_float(row.get("p_equivalent"))
    return None if p != p else bool(p < ev["alpha"])


def _p2_tost(row, ev: dict) -> Optional[bool]:
    return as_bool(row.get("equivalent_p2"))


SHIFT_KIND = {"variety": "raw shift, varieties", "ablation": "raw shift, single features",
              "control": "raw shift, controls"}
GAP_CONDITION = {"qrels": "gaps, NIST labels", "qrels_condensed": "gaps, NIST condensed",
                 "judge_naive": "gaps, judge, run's query", "judge_sae_need": "gaps, judge, original need",
                 "hybrid_naive": "gaps, hybrid, run's query", "hybrid_sae_need": "gaps, hybrid, original need"}


def _did_group(row, ctx: dict) -> str:
    if row["family"] != "confirmatory":
        return f"DiD, {row['family']} rows"
    return "confirmatory DiD" if ctx["label"] == "RQ1" else "DiD, the run's own BH family"


@dataclass(frozen=True)
class Table:
    file: str
    keys: tuple
    estimate: str
    n: str
    p_bh: Optional[str]                  # adjusted p: the BH decision is p_bh <= fdr_q
    bh_column: Optional[str]             # the analysis's own boolean BH decision, used when present
    tost: Optional[Callable]             # (row, ev) -> True / False / None; None: no TOST in the table
    cls: Optional[str]                   # a pre-specified classification column, or None
    classified: Callable                 # row -> is it a contrast with pre-specified conclusions?
    group: Callable                      # (row, ctx) -> analysis label
    design: tuple = ()                   # columns that must be equal in both runs


TABLES = (
    Table("rq1_did.csv", ("judge", "variety"), "did", "items", "p_bh", None, _did_tost, None,
          lambda r: r["family"] == "confirmatory", _did_group,
          ("family", "queries_eligible", "queries_excluded_human")),
    Table("rq1_shift.csv", ("judge", "view"), "mean_shift", "n", "p_shift_bh", None, _shift_tost, None,
          _has_p("p_shift_bh"), lambda r, ctx: SHIFT_KIND.get(r["kind"], f"raw shift, {r['kind']}"), ("kind",)),
    Table("prompt_robustness.csv", ("judge", "variety"), "did_p2", "queries", "p_bh_p2", "bh_significant_p2",
          _p2_tost, "agree", lambda r: r["family"] == "secondary", lambda r, ctx: "P2: second prompt", ("family",)),
    Table("mitigation_effects.csv", ("mitigation", "judge", "variety"), "effect", "queries", "p_bh", "rejects",
          None, "conclusion", lambda r: r["family"] == "secondary", lambda r, ctx: "M1, M2: mitigation effects",
          ("family",)),
    Table("rq2_gaps.csv", ("view", "system", "judge", "condition"), "gap", "queries", "p_bh", None, None, None,
          _has_p("p_bh"), lambda r, ctx: GAP_CONDITION.get(r["condition"], f"gaps, {r['condition']}"), ("queries",)),
)


def bh_decision(spec: Table, row, ev: dict) -> Optional[bool]:
    if spec.bh_column and spec.bh_column in row.index:
        b = as_bool(row[spec.bh_column])
        if b is not None:
            return b
    if spec.p_bh and spec.p_bh in row.index:
        p = as_float(row[spec.p_bh])
        return None if p != p else bool(p <= ev["fdr_q"])
    return None


def _key_text(row, keys: tuple) -> str:
    return "; ".join(f"{k}={row[k]}" for k in keys)


def compare_table(spec: Table, amended: pd.DataFrame, registered: pd.DataFrame, ev: dict, ctx: dict) -> list:
    """One row per contrast of ``spec``'s table in both runs. Stops when the runs differ in their
    contrasts or in a design column."""
    frames = {}
    for side, df in (("amended", amended), ("as-registered", registered)):
        need = [c for c in spec.keys + (spec.estimate,) + spec.design if c not in df.columns]
        if need:
            raise SystemExit(f"{spec.file} ({side} run): no column(s) {need}")
        df = df.copy()
        for k in spec.keys:
            df[k] = df[k].astype(str)
        df["_key"] = [_key_text(r, spec.keys) for _, r in df.iterrows()]
        dup = df["_key"][df["_key"].duplicated()]
        if len(dup):
            raise SystemExit(f"{spec.file} ({side} run): repeated contrast(s) {sorted(set(dup))[:3]}")
        frames[side] = df.set_index("_key", drop=False)
    a, r = frames["amended"], frames["as-registered"]
    only_a, only_r = sorted(set(a.index) - set(r.index)), sorted(set(r.index) - set(a.index))
    if only_a or only_r:
        raise SystemExit(f"{spec.file}: the two runs have different contrasts; only amended: {only_a[:3]}, "
                         f"only as-registered: {only_r[:3]}")
    rows = []
    for key in a.index:
        ra, rr = a.loc[key], r.loc[key]
        for col in spec.design:
            va, vr = ra[col], rr[col]
            if not ((missing(va) and missing(vr)) or as_text(va) == as_text(vr)):
                raise SystemExit(f"{spec.file}, {key}: {col} is {va!r} in the amended run and {vr!r} in the "
                                 "as-registered run. The runs do not share the design (for rq1_did: the same "
                                 "human labels).")
        classified = bool(spec.classified(ra))
        bh_a, bh_r = bh_decision(spec, ra, ev), bh_decision(spec, rr, ev)
        tost_a, tost_r = (spec.tost(ra, ev), spec.tost(rr, ev)) if spec.tost else (None, None)
        cls_a, cls_r = (as_text(ra.get(spec.cls)), as_text(rr.get(spec.cls))) if spec.cls else (None, None)
        same_bh = same(bh_a, bh_r)
        same_tost = same(tost_a, tost_r) if spec.tost else None
        same_cls = same(cls_a, cls_r) if spec.cls else None
        decided = [x for x in (same_bh, same_tost, same_cls) if x is not None]
        est_a, est_r = as_float(ra[spec.estimate]), as_float(rr[spec.estimate])
        rows.append({
            "pair": ctx["pair"], "analysis": ": ".join(x for x in (ctx["label"], spec.group(ra, ctx)) if x),
            "table": spec.file,
            "family": as_text(ra.get("family")) or as_text(ra.get("kind")) or as_text(ra.get("condition")) or "",
            "classified": classified, "contrast": key,
            **{f"key_{k}": ra[k] for k in spec.keys},
            "estimate_amended": est_a, "estimate_registered": est_r, "estimate_difference": est_a - est_r,
            "n_amended": as_float(ra.get(spec.n)), "n_registered": as_float(rr.get(spec.n)),
            "p_bh_amended": as_float(ra.get(spec.p_bh)) if spec.p_bh else NAN,
            "p_bh_registered": as_float(rr.get(spec.p_bh)) if spec.p_bh else NAN,
            "bh_amended": bh_a, "bh_registered": bh_r, "same_bh": same_bh,
            "tost_amended": tost_a, "tost_registered": tost_r, "same_tost": same_tost,
            "class_amended": cls_a, "class_registered": cls_r, "same_class": same_cls,
            "agree": (all(decided) if decided else None) if classified else None,
            "amended_run": str(ctx["amended"]), "registered_run": str(ctx["registered"])})
    return rows


DETAIL_COLUMNS = ["pair", "analysis", "table", "family", "classified", "contrast", "estimate_amended",
                  "estimate_registered", "estimate_difference", "n_amended", "n_registered", "p_bh_amended",
                  "p_bh_registered", "bh_amended", "bh_registered", "same_bh", "tost_amended", "tost_registered",
                  "same_tost", "class_amended", "class_registered", "same_class", "agree", "amended_run",
                  "registered_run"]
SUMMARY_COLUMNS = ["pair", "analysis", "table", "contrasts", "bh_compared", "same_bh", "tost_compared", "same_tost",
                   "class_compared", "same_class", "agree", "differ"]


def summarize(detail: pd.DataFrame) -> pd.DataFrame:
    """Per pair and analysis, over the classified contrasts: how many decisions were compared and how
    many are the same, how many contrasts agree, and the contrasts that do not."""
    rows = []
    if detail.empty:
        return pd.DataFrame(columns=SUMMARY_COLUMNS)
    for (pair, analysis), g in detail[detail["classified"]].groupby(["pair", "analysis"], sort=False):
        row = {"pair": pair, "analysis": analysis, "table": g["table"].iloc[0], "contrasts": len(g)}
        for col in ("bh", "tost", "class"):
            vals = [as_bool(v) for v in g[f"same_{col}"] if as_bool(v) is not None]
            row[f"{col}_compared"], row[f"same_{col}"] = len(vals), sum(vals)
        row["agree"] = sum(as_bool(v) is True for v in g["agree"])        # numpy or Python booleans
        row["differ"] = " | ".join(g.loc[[as_bool(v) is False for v in g["agree"]], "contrast"])
        rows.append(row)
    return pd.DataFrame(rows, columns=SUMMARY_COLUMNS)


# ---------------------------------------------------------------- the pairs and their checks

def load_dir(path: Path) -> dict:
    path = Path(path)
    if not path.is_dir():
        raise SystemExit(f"{path}: no such run directory")
    cfg_path = path / "config.yaml"
    if not cfg_path.is_file():
        raise SystemExit(f"{path}: no config.yaml, so not a saved run")
    cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
    if cfg.get("analysis") == "rq2_human_gaps":
        kind = "rq2-human"
    elif isinstance(cfg.get("runs"), dict):
        kind = "mitigation"
    else:
        kind = "pipeline" if ("judges" in cfg or "judge" in cfg) else "other"
    tables = {t.file: read_table(path / t.file) for t in TABLES if (path / t.file).is_file()}
    return {"path": path, "cfg": cfg, "kind": kind, "tables": tables}


def cutoff_states(cfg: dict) -> set:
    """The cut-off rule's setting for every judge of a pipeline config (the judge section, unless a
    judge entry overrides it)."""
    default = as_bool((cfg.get("judge") or {}).get(CUTOFF)) or False
    states = set()
    for j in cfg.get("judges") or []:
        if isinstance(j, dict) and CUTOFF in j:
            states.add(as_bool(j[CUTOFF]) or False)
        else:
            states.add(default)
    return states or {default}


def _strip(cfg: dict, drop: tuple) -> dict:
    c = copy.deepcopy(cfg)
    for k in drop:
        c.pop(k, None)
    (c.get("judge") or {}).pop(CUTOFF, None)
    for j in c.get("judges") or []:
        if isinstance(j, dict):
            j.pop(CUTOFF, None)
    return c


def diff_paths(a, b, prefix: str = "") -> list:
    """Dotted paths where two parsed configs differ."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b), key=str):
            p = f"{prefix}.{k}" if prefix else str(k)
            out += [p] if (k in a) != (k in b) else diff_paths(a[k], b[k], p)
        return out
    return [] if a == b else [prefix or "(root)"]


def _resolve(p: str) -> Optional[Path]:
    for cand in (Path(p), PROJECT / p):
        if (cand / "config.yaml").is_file():
            return cand
    return None


def check_pair(a: dict, r: dict, allowed: set) -> list:
    """Stop unless the two directories are an amended run and its as-registered counterpart; return
    notes on what was checked."""
    if a["kind"] != r["kind"]:
        raise SystemExit(f"{a['path']} is a {a['kind']} output but {r['path']} is a {r['kind']} output")
    notes = []
    if a["kind"] == "pipeline":
        sa, sr = cutoff_states(a["cfg"]), cutoff_states(r["cfg"])
        if sa != {True}:
            raise SystemExit(f"{a['path']}: the amended run must have judge.cutoff_rule=true for every judge")
        if sr != {False}:
            raise SystemExit(f"{r['path']}: the as-registered run must not use the cut-off rule")
        diffs = diff_paths(_strip(a["cfg"], ("name",)), _strip(r["cfg"], ("name",)))
        notes.append("cut-off rule on for every judge of the amended run and off in the as-registered run "
                     "(config.yaml)")
    elif a["kind"] in ("mitigation", "rq2-human"):
        source = "runs" if a["kind"] == "mitigation" else "source_run"
        diffs = diff_paths({k: v for k, v in a["cfg"].items() if k != source},
                           {k: v for k, v in r["cfg"].items() if k != source})
        for side, d, want in (("amended", a, True), ("as-registered", r, False)):
            sources = d["cfg"]["runs"] if a["kind"] == "mitigation" else {"RQ2": d["cfg"]["source_run"]}
            for cond, src in sorted(sources.items()):
                run = _resolve(str(src))
                if run is None:
                    notes.append(f"{side} {cond} run `{src}` not found: its cut-off setting was not checked")
                    continue
                cfg = yaml.safe_load((run / "config.yaml").read_text(encoding="utf-8")) or {}
                if cutoff_states(cfg) != {want}:
                    raise SystemExit(f"{d['path']}: its {cond} run {src} "
                                     f"{'lacks' if want else 'uses'} the cut-off rule")
        notes.append("the source runs' cut-off settings were checked where their config.yaml was found")
    else:
        raise SystemExit(f"{a['path']}: not a pipeline run, a scripts/rq1_mitigation.py output or a "
                         "scripts/rq2_human_gaps.py output")
    unexpected = [d for d in diffs if d not in allowed and d.split(".")[0] not in allowed]
    if unexpected:
        raise SystemExit(f"{a['path']} and {r['path']}: the configs differ in {unexpected[:8]}. Run the "
                         "as-registered side with the same settings (e.g. the same human_labels), or name a "
                         "known difference with --allow-config-diff.")
    if diffs:
        notes.append("config differences accepted with --allow-config-diff: " + ", ".join(diffs))
    else:
        notes.append("configs identical apart from the run name and the cut-off rule" if a["kind"] == "pipeline"
                     else "configs identical apart from the source run(s)")
    return notes


def evaluation(d: dict) -> dict:
    cfg = d["cfg"]
    if d["kind"] in ("mitigation", "rq2-human"):
        src = {k: cfg.get(k) for k in ("fdr_q", "alpha", "equivalence_margin") if cfg.get(k) is not None}
    else:
        src = cfg.get("evaluation") or {}
    ev = {**pipeline.EVAL_DEFAULTS, **src}
    return {"fdr_q": float(ev["fdr_q"]), "alpha": float(ev["alpha"]), "margin": float(ev["equivalence_margin"])}


RUN_LABELS = (("full-rq1-v2", "RQ1"), ("full-rq1-m1", "M1 run"), ("full-rq1-m2", "M2 run"), ("full-rq1-p2", "P2 run"),
              ("full-rq2-null", "RQ2 noise-floor run"), ("full-rq2", "RQ2"))


def run_label(d: dict) -> str:
    """The prefix of a pair's analysis labels; none for rq1_mitigation outputs, whose labels name M1, M2, P2."""
    if d["kind"] == "mitigation":
        return ""
    if d["kind"] == "rq2-human":
        return "RQ2, human-validated"
    name = str(d["cfg"].get("name") or d["path"].parent.name)
    return next((label for prefix, label in RUN_LABELS if name.startswith(prefix)), name)


# ---------------------------------------------------------------- what the rule did (judgments.jsonl)

ACCOUNT_COLUMNS = ["pair", "judge", "view", "items", "first_rejected", "retry_rejected", "recovered", "still_missing",
                   "label_changed", "unexpected_changes", "missing_registered", "missing_amended",
                   "missing_share_amended", "g1_flag"]


def _judgments(path: Path) -> dict:
    out = {}
    for r in read_jsonl(path):
        out[(r["judge"], str(r["qid"]), str(r["docid"]), r["view"])] = (r.get("label"), r.get("status"),
                                                                        int(r.get("attempts") or 1))
    return out


def cutoff_accounting(a_path: Path, r_path: Path, pair: int) -> pd.DataFrame:
    """Per judge and view, what the cut-off rule did, from both runs' judgments.jsonl. Items the rule
    did not touch must keep their labels: their requests are the same and come from the cache."""
    a, r = _judgments(a_path / "judgments.jsonl"), _judgments(r_path / "judgments.jsonl")
    if set(a) != set(r):
        raise SystemExit(f"{a_path} and {r_path}: judgments.jsonl covers different items "
                         f"({len(set(a) - set(r))} only amended, {len(set(r) - set(a))} only as-registered)")
    cells = {}
    for key in sorted(a):
        (la, sa, ta), (lr, sr, tr) = a[key], r[key]
        first = ta > tr
        retry = ta == tr and lr is not None and la is None and sa == "cut_off"
        c = cells.setdefault((key[0], key[3]), dict.fromkeys(ACCOUNT_COLUMNS[3:-2], 0))
        c["items"] += 1
        c["first_rejected"] += first
        c["retry_rejected"] += retry
        c["recovered"] += first and la is not None
        c["still_missing"] += (first or retry) and la is None
        c["label_changed"] += (first or retry) and la is not None and la != lr
        c["unexpected_changes"] += not (first or retry) and (la != lr or (sa in PARSED) != (sr in PARSED))
        c["missing_registered"] += lr is None
        c["missing_amended"] += la is None
    rows = [{"pair": pair, "judge": j, "view": v, **c} for (j, v), c in cells.items()]
    df = pd.DataFrame(rows, columns=ACCOUNT_COLUMNS[:-2])
    total = df.groupby("judge", as_index=False, sort=False)[ACCOUNT_COLUMNS[3:-2]].sum()
    total.insert(0, "pair", pair)
    total.insert(2, "view", "(all)")
    df = pd.concat([df, total], ignore_index=True)
    df["missing_share_amended"] = df["missing_amended"] / df["items"]
    df["g1_flag"] = [bool(s > 0.02) if v == "(all)" else None for v, s in zip(df["view"], df["missing_share_amended"])]
    return df[ACCOUNT_COLUMNS]


# ---------------------------------------------------------------- the LaTeX table

def tex_escape(s: str) -> str:
    rep = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{",
           "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(rep.get(ch, ch) for ch in str(s))


def judge_name(j: str) -> str:
    return {**pt.JUDGE_LABEL, pt.PRIMARY: "Median", pt.MEDIAN4: "Median of 4", "nist": "NIST"}.get(j, j)


def view_name(v: str) -> str:
    if v in pt.VARIETY_LABEL:
        return pt.VARIETY_LABEL[v]
    if v.startswith("ctrl:"):
        return "control " + pt.VARIETY_LABEL.get(v[5:], v[5:])
    if v.startswith("feat:"):
        return r"\texttt{" + tex_escape(v[5:]) + "}"
    return tex_escape(v)


def contrast_label(contrast: str) -> str:
    """'judge=qwen2.5-14b; variety=aave' -> 'Qwen 2.5 14B, AAE' (LaTeX)."""
    keys = dict(part.split("=", 1) for part in contrast.split("; "))
    parts = []
    if "mitigation" in keys:
        parts.append(tex_escape(keys["mitigation"]))
    if "judge" in keys:
        parts.append(tex_escape(judge_name(keys["judge"])))
    for k in ("variety", "view"):
        if k in keys:
            parts.append(view_name(keys[k]))
    if "system" in keys:
        parts.append(r"\texttt{" + tex_escape(keys["system"]) + "}")
    if "condition" in keys and "judge" not in keys:
        parts.append(tex_escape(keys["condition"]))
    return ", ".join(parts)


def _count(same_n, compared, contrasts) -> str:
    """'--' when the analysis has no such decision; 'k' when every contrast was compared, else 'k/m'."""
    if not compared:
        return "--"
    return f"{int(same_n)}" if int(compared) == int(contrasts) else f"{int(same_n)}/{int(compared)}"


def latex_table(summary: pd.DataFrame, out_dir: Path, inputs: list) -> str:
    lines = [f"% run: {out_dir} (a3_sensitivity.csv, a3_summary.csv)"]
    for side_dir, files in inputs:
        lines.append(f"% run: {side_dir} ({', '.join(files)})")
    lines += [f"% generated by scripts/a3_sensitivity.py on {date.today().isoformat()}", "% exact values:"]
    lines += [f"%   {row}" for row in summary.to_csv(index=False).strip().splitlines()]
    caption = ("Amendment 3's pre-specified sensitivity analysis: whether the conclusions of the amended runs, "
               "in which a reply cut off at the output cap keeps its label only if the label comes from a "
               "final-score marker or opens the reply, agree with those of the as-registered runs. Per analysis: "
               "the contrasts with pre-specified decisions, and how many have the same Benjamini--Hochberg "
               "decision (BH), the same TOST equivalence classification (TOST), the same pre-specified "
               "classification (Class.; P2: agreement with UMBRELA's conclusions; M1, M2: no reduction, reduces "
               "or removes), and all of them the same (All); ``--'': the analysis has no such decision. Rows "
               "outside every BH family are not classified.")
    lines += ["\\begin{table}", f"\\caption{{{caption}}}", "\\label{tab:a3-sensitivity}", "\\centering", "\\small",
              "\\setlength{\\tabcolsep}{3pt}",
              "\\begin{tabular}{p{0.27\\linewidth}rrrrrp{0.25\\linewidth}}", "\\toprule",
              " & & \\multicolumn{4}{c}{Contrasts with the same} & \\\\", "\\cmidrule(lr){3-6}",
              "Analysis & Contrasts & BH & TOST & Class. & All & Conclusions differ \\\\",
              "\\midrule"]
    for r in summary.itertuples():
        differ = [c for c in str(r.differ).split(" | ") if c]
        shown = [contrast_label(c) for c in differ[:SHOW_DIFFER]]
        if len(differ) > SHOW_DIFFER:
            shown.append(f"and {len(differ) - SHOW_DIFFER} more")
        # ragged-right cells; \tabularnewline ends the row, since \raggedright redefines \\
        lines.append(f"\\raggedright {tex_escape(r.analysis)} & {int(r.contrasts)} & "
                     f"{_count(r.same_bh, r.bh_compared, r.contrasts)} & "
                     f"{_count(r.same_tost, r.tost_compared, r.contrasts)} & "
                     f"{_count(r.same_class, r.class_compared, r.contrasts)} & "
                     f"{int(r.agree)} & \\raggedright {'; '.join(shown) if shown else '--'} \\tabularnewline")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- summary.md

def _yn(x) -> str:
    return "--" if x is None or (isinstance(x, float) and x != x) else ("yes" if bool(x) else "no")


def summary_markdown(pairs: list, summary: pd.DataFrame, detail: pd.DataFrame, accounting: pd.DataFrame,
                     allowed: set) -> str:
    md = pipeline._md_table
    parts = ["# Amendment 3: agreement of conclusions, amended vs as-registered runs\n\n"
             "docs/preregistration-amendment-3-2026-10-19.md, section 3 (sensitivity, pre-specified). A contrast's "
             "conclusions agree when its BH decision, its TOST classification and its pre-specified "
             "classification, where the table has them, are the same in both runs.\n"]
    if any(p["simulated"] for p in pairs):
        parts.append("\n> **Simulated runs** (synthetic data and/or `mock` judges). These numbers only show that the "
                     "comparison works; they say nothing about real LLM judges.\n")
    parts.append("\n## Pairs\n\n")
    for p in pairs:
        parts.append(f"{p['pair']}. amended `{p['amended']}` ({p['label'] or 'rq1_mitigation output'}); "
                     f"as-registered `{p['registered']}`. "
                     f"Tables: {', '.join(p['files']) or 'none (cut-off accounting only)'}. "
                     f"Checks: {'; '.join(p['notes'])}. "
                     f"BH at {p['ev']['fdr_q']}, TOST at alpha {p['ev']['alpha']} within +-{p['ev']['margin']}.\n")
    if allowed:
        parts.append(f"\nAccepted config differences (--allow-config-diff): {', '.join(sorted(allowed))}.\n")
    parts += ["\n## Agreement per analysis\n\n",
              md(summary, ["pair", "analysis", "contrasts", "same_bh", "bh_compared", "same_tost", "tost_compared",
                           "same_class", "class_compared", "agree"])]
    off = detail[[as_bool(v) is False for v in detail["agree"]]].copy() if len(detail) else detail
    parts.append("\n## Contrasts whose conclusions differ\n\n")
    if len(off):
        for col in ("bh_amended", "bh_registered", "tost_amended", "tost_registered"):
            off[col] = [_yn(x) for x in off[col]]
        for col in ("class_amended", "class_registered"):
            off[col] = ["--" if x is None else x for x in off[col]]
        parts.append(md(off, ["pair", "analysis", "contrast", "estimate_amended", "estimate_registered", "bh_amended",
                              "bh_registered", "tost_amended", "tost_registered", "class_amended", "class_registered"]))
    else:
        parts.append("None.\n")
    parts.append("\n## What the cut-off rule did (per judge, all views)\n\n")
    if accounting is not None and len(accounting):
        tot = accounting[accounting["view"] == "(all)"].copy()
        tot["g1_flag"] = [_yn(x) for x in tot["g1_flag"]]
        parts.append(md(tot, ["pair", "judge", "items", "first_rejected", "retry_rejected", "recovered",
                              "still_missing", "label_changed", "unexpected_changes", "missing_registered",
                              "missing_amended", "missing_share_amended", "g1_flag"]))
        if tot["unexpected_changes"].astype(int).sum():
            parts.append("\n**Warning:** labels changed on items the rule did not touch. The runs are not a clean "
                         "amended / as-registered pair (a cache miss or another model build?).\n")
        parts.append("\nPer view: `cutoff_accounting.csv`. g1_flag: more than 2% of the judge's amended labels are "
                     "missing (plan.md G1); show its results with amendment 1 section 3's bounds.\n")
    else:
        parts.append("Not computed (no pipeline pair with judgments.jsonl).\n")
    parts.append("\nFiles: `a3_sensitivity.csv`, `a3_summary.csv`, `cutoff_accounting.csv` (if computed), "
                 "`tab_a3_sensitivity.tex`.\n")
    return "".join(parts)


# ---------------------------------------------------------------- command line

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pair", nargs=2, action="append", required=True, metavar=("AMENDED", "REGISTERED"),
                    type=Path, help="an amended run (or rq1_mitigation output) and its as-registered counterpart")
    ap.add_argument("--count", nargs=2, action="append", default=[], metavar=("AMENDED", "REGISTERED"), type=Path,
                    help="two pipeline runs for the cut-off accounting only, without agreement rows (repeatable)")
    ap.add_argument("--tex", type=Path, help="also write the LaTeX table here, e.g. paper/tables/tab_a3_sensitivity.tex")
    ap.add_argument("--allow-config-diff", action="append", default=[], metavar="KEY",
                    help="a dotted config key the two runs of a pair may differ in (repeatable)")
    ap.add_argument("--results-dir", default="results", help="outputs go to <results-dir>/a3-sensitivity/<UTC>/")
    args = ap.parse_args(argv)
    allowed = set(args.allow_config_diff)

    pairs, details, accounts, inputs = [], [], [], []
    for i, (a_path, r_path) in enumerate(args.pair, 1):
        a, r = load_dir(a_path), load_dir(r_path)
        notes = check_pair(a, r, allowed)
        ev_a, ev_r = evaluation(a), evaluation(r)
        if ev_a != ev_r:
            raise SystemExit(f"pair {i}: the runs use different BH or TOST settings ({ev_a} vs {ev_r})")
        files = [t.file for t in TABLES if t.file in a["tables"] and t.file in r["tables"]]
        if not files:
            raise SystemExit(f"pair {i}: {a_path} and {r_path} share no table this script compares "
                             f"({', '.join(t.file for t in TABLES)})")
        ctx = {"pair": i, "label": run_label(a), "amended": a_path, "registered": r_path}
        for spec in TABLES:
            if spec.file in files:
                details += compare_table(spec, a["tables"][spec.file], r["tables"][spec.file], ev_a, ctx)
        if a["kind"] == "pipeline" and (a_path / "judgments.jsonl").is_file() and (r_path / "judgments.jsonl").is_file():
            accounts.append(cutoff_accounting(a_path, r_path, i))
            notes.append("cut-off accounting from both judgments.jsonl")
        inputs += [(a_path, files), (r_path, files)]
        pairs.append({"pair": i, "amended": str(a_path), "registered": str(r_path), "label": ctx["label"],
                      "files": files, "notes": notes, "ev": ev_a,
                      "simulated": pipeline._is_simulated(a["cfg"]) if a["kind"] == "pipeline" else False})
    for i, (a_path, r_path) in enumerate(args.count, len(args.pair) + 1):
        a, r = load_dir(a_path), load_dir(r_path)
        if a["kind"] != "pipeline":
            raise SystemExit(f"--count {a_path}: the cut-off accounting needs two pipeline runs")
        notes = check_pair(a, r, allowed)
        if not ((a_path / "judgments.jsonl").is_file() and (r_path / "judgments.jsonl").is_file()):
            raise SystemExit(f"--count {a_path} {r_path}: both runs need judgments.jsonl")
        accounts.append(cutoff_accounting(a_path, r_path, i))
        pairs.append({"pair": i, "amended": str(a_path), "registered": str(r_path), "label": run_label(a),
                      "files": [], "notes": notes + ["cut-off accounting only (--count)"], "ev": evaluation(a),
                      "simulated": pipeline._is_simulated(a["cfg"])})

    detail = pd.DataFrame(details)
    if detail.empty:
        raise SystemExit("no contrast to compare: the shared tables have no rows")
    key_cols = sorted({c for c in detail.columns if c.startswith("key_")})
    detail = detail[DETAIL_COLUMNS[:6] + key_cols + DETAIL_COLUMNS[6:]]
    summary = summarize(detail)
    accounting = pd.concat(accounts, ignore_index=True) if accounts else None

    out = RunDir(args.results_dir, "a3-sensitivity", {
        "pairs": [{"amended": p["amended"], "registered": p["registered"], "tables": p["files"]} for p in pairs
                  if p["files"]],
        "count_pairs": [{"amended": str(a_), "registered": str(r_)} for a_, r_ in args.count],
        "allow_config_diff": sorted(allowed), "tex": str(args.tex) if args.tex else None,
        "amendment": "docs/preregistration-amendment-3-2026-10-19.md"})
    detail.to_csv(out.file("a3_sensitivity.csv"), index=False)
    summary.to_csv(out.file("a3_summary.csv"), index=False)
    if accounting is not None:
        accounting.to_csv(out.file("cutoff_accounting.csv"), index=False)
    tex = latex_table(summary, out.path, inputs)
    out.file("tab_a3_sensitivity.tex").write_text(tex, encoding="utf-8")
    if args.tex:
        args.tex.parent.mkdir(parents=True, exist_ok=True)
        args.tex.write_text(tex, encoding="utf-8")
    out.file("summary.md").write_text(summary_markdown(pairs, summary, detail, accounting, allowed), encoding="utf-8")
    print(f"-> {out.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
