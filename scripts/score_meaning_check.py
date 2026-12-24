"""Scoring of the human meaning check of analysis plan amendment 1 (A2).

    python3 scripts/score_meaning_check.py \\
        --labels data/processed/trec-dl-2019-2020/meaning_check/human_labels.csv \\
        --key data/processed/trec-dl-2019-2020/meaning_check/meaning_check_key.json \\
        --volunteer data/processed/trec-dl-2019-2020/meaning_check/volunteer_labels.csv \\
        --volunteer-key data/processed/trec-dl-2019-2020/meaning_check/volunteer_key.json \\
        --audit data/processed/trec-dl-2019-2020/audit/audit.csv \\
        --audit-key data/processed/trec-dl-2019-2020/audit/audit_key.json \\
        --filter llm=<LLM-filter run>/variants.jsonl --filter lexical=<lexical-filter run>/variants.jsonl

Inputs (``scripts/make_meaning_sheet.py`` writes the sheets, their keys and the labels files):

* ``--labels``: the author's labels, ``human_labels.csv`` (``--load`` of the filled sheet);
* ``--key``: the key of every sheet loaded into those labels, in the order of the ``--load`` sheets
  (repeatable). When a later key gives a (qid, view) another text, e.g. a control chosen again
  after round 1, the later text is the item in every table and the earlier one is reported as
  superseded;
* ``--volunteer`` and ``--volunteer-key`` (optional): ``volunteer_labels.csv`` and ``volunteer_key.json``;
* ``--audit`` and ``--audit-key`` (optional): the 50-item audit of ``scripts/make_audit.py``.
  An LLM (Claude) labelled it, not a human (``audit/LABELLER.md``);
* ``--filter NAME=PATH`` (optional, repeatable): a run's ``variants.jsonl``. Its ``kept`` field is that
  run's meaning-filter decision on each variety rewrite. Controls are never filtered.

Labels: yes = same need, no = changed, unsure; blank = unlabelled. Items are matched on (qid, view,
text), with the text compared ignoring case and whitespace.

Writes ``results/meaning-check/<UTC>/`` (a researchkit ``RunDir``, whose ``config.yaml`` lists the
inputs with their SHA-256):

* ``counts.csv``: items per kind (variety rewrite or control) and variety, by the author's label;
* ``changed_share.csv``: per kind and variety, the share of labelled items that the author labelled
  changed, with an exact Clopper-Pearson CI;
* ``kappa.csv``: Cohen's kappa between the author and the volunteer on the items both labelled, with
  a percentile bootstrap CI over items (``--n-boot`` resamples, ``--seed``). It is computed two ways:
  with unsure as a category of its own, and with every item that either rater marked unsure
  dropped. The same is given for the author against the LLM audit, and against each filter
  (unsure dropped; kept = same need);
* ``confusion_volunteer.csv``, ``confusion_audit.csv``, ``confusion_filter_<NAME>.csv``: the author's
  label (rows) against the volunteer's label, the audit's label or the filter's decision (columns);
* ``confirmatory.csv``: per variety, the (query, variety) pairs whose rewrite and control the
  author both labelled same need, plus the reasons for excluding the others. ``rq1_did`` analyses
  these queries when the run reads these labels (``human_labels:``). The count equals its
  ``queries_eligible`` minus ``queries_excluded_human``, taken before it drops items that lack a
  judge label;
* ``summary.md``.

No model is called.
"""

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import stats as st

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(PROJECT / "vendor"))

from researchkit import RunDir, read_jsonl, stats  # noqa: E402

from p01_dialect_llm_judges import data  # noqa: E402
from p01_dialect_llm_judges.analysis import CONFIRMATORY_VARIETIES  # noqa: E402

LABELS = ("yes", "no", "unsure", "")                   # same need, changed, unsure, unlabelled
NAMES = {"yes": "same_need", "no": "changed", "unsure": "unsure", "": "unlabelled"}
CODES = {"yes": 0, "no": 1, "unsure": 2}
KINDS = ("variety", "control")
DECISIONS = ("kept", "dropped")
METHODS = ("unsure_as_category", "unsure_dropped")
NAN = float("nan")


def _norm(text) -> str:
    return " ".join(str(text or "").lower().split())


def _fail(errors: list, what: str) -> None:
    if errors:
        raise SystemExit(f"{what}:\n  " + "\n  ".join(errors[:50]))


# ---------------------------------------------------------------- statistics

def clopper_pearson(k: int, n: int, alpha: float = 0.05) -> "tuple[float, float]":
    """Exact (Clopper-Pearson) two-sided 1 - alpha CI for a binomial proportion k / n."""
    if n <= 0:
        return NAN, NAN
    lo = 0.0 if k == 0 else float(st.beta.ppf(alpha / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(st.beta.ppf(1 - alpha / 2, k + 1, n - k))
    return lo, hi


def kappa(a, b) -> float:
    """Cohen's kappa (researchkit.stats.cohen_kappa). It is NaN when both raters put every item
    in one and the same category: kappa is then 0/0, where researchkit returns 1."""
    a, b = np.asarray(a), np.asarray(b)
    if len(a) == 0 or len(np.unique(np.concatenate([a, b]))) < 2:
        return NAN
    return float(stats.cohen_kappa(a, b))


def kappa_ci(a, b, n_boot: int = 10_000, alpha: float = 0.05, seed: int = 0) -> "tuple[float, float, int]":
    """Percentile bootstrap CI for kappa over items, plus the number of resamples where kappa is
    undefined. The resamples are those of researchkit.stats.bootstrap_ci (same generator and draws),
    which this matches whenever every resample is defined. An undefined resample (both raters
    using a single category) is left out here instead of counting as kappa = 1."""
    a, b = np.asarray(a), np.asarray(b)
    if len(a) < 2:
        return NAN, NAN, 0
    idx = np.random.default_rng(seed).integers(0, len(a), size=(n_boot, len(a)))
    boots = np.array([kappa(a[i], b[i]) for i in idx])
    ok = np.isfinite(boots)
    if not ok.any():
        return NAN, NAN, int(n_boot)
    lo, hi = np.quantile(boots[ok], [alpha / 2, 1 - alpha / 2])
    return float(lo), float(hi), int((~ok).sum())


def kappa_rows(comparison: str, pairs: list, methods=METHODS, n_boot: int = 10_000, alpha: float = 0.05,
               seed: int = 0) -> list:
    """Kappa rows for the (author label, other label) ``pairs``, over the items both labelled."""
    rows = []
    for method in methods:
        both = [(x, y) for x, y in pairs if x and y and (method == "unsure_as_category" or "unsure" not in (x, y))]
        a = np.array([CODES[x] for x, _ in both], dtype=int)
        b = np.array([CODES[y] for _, y in both], dtype=int)
        lo, hi, undefined = kappa_ci(a, b, n_boot, alpha, seed)
        rows.append({"comparison": comparison, "method": method, "items": len(both),
                     "agreement": float(np.mean(a == b)) if both else NAN, "kappa": kappa(a, b),
                     "ci_lo": lo, "ci_hi": hi, "n_boot": n_boot, "boot_undefined": undefined, "seed": seed})
    return rows


# ---------------------------------------------------------------- inputs

def load_keys(paths) -> "tuple[dict, dict]":
    """Every item of the sheet keys as {(qid, view, normalized text): item}, plus the current item of
    each (qid, view), {(qid, view): its key}, which is the item in the last key file that has it."""
    items, current, errors = {}, {}, []
    for path in map(Path, paths):
        for k in json.loads(path.read_text(encoding="utf-8")):
            if k.get("kind") not in KINDS:
                errors.append(f"{path.name} item {k.get('item')}: kind {k.get('kind')!r} (variety or control)")
                continue
            qid, view = str(k["qid"]).strip(), str(k["view"]).strip()
            key = (qid, view, _norm(k["text"]))
            items[key] = {"key": key, "qid": qid, "view": view, "kind": k["kind"], "variety": view.split(":", 1)[-1],
                          "text": k["text"], "item": k.get("item"), "sheet": path.name}
            current[(qid, view)] = key
    _fail(errors, "bad sheet key")
    return items, current


def read_labels(path, items: dict, current: dict, rater: str) -> dict:
    """{item key: label} from a human-labels CSV (``make_meaning_sheet.py --load``). Each row must be
    an item of the keys, from ``rater`` when the file names a rater. A row without text refers to
    the current item of its (qid, view)."""
    try:
        rows = data.read_human_labels(path)
    except ValueError as e:
        raise SystemExit(f"cannot score {path}: {e}")
    out, errors = {}, []
    for i, r in enumerate(rows, 1):
        where = f"{Path(path).name} row {i}"
        who = (r.get("rater") or "").strip()
        if who and who != rater:
            errors.append(f"{where}: rater {who!r}, expected {rater!r} (wrong file?)")
            continue
        text = (r.get("text") or "").strip()
        key = (r["qid"], r["view"], _norm(text)) if text else current.get((r["qid"], r["view"]))
        if key not in items:
            errors.append(f"{where}: ({r['qid']}, {r['view']}, {text!r}) is in no key; pass every sheet's --key")
            continue
        kind = (r.get("kind") or "").strip()
        if kind and kind != items[key]["kind"]:
            errors.append(f"{where}: kind {kind!r}, but the key says {items[key]['kind']!r}")
        elif key in out and out[key] != r["same_need"]:
            errors.append(f"{where}: a second, different label for ({r['qid']}, {r['view']})")
        else:
            out[key] = r["same_need"]
    _fail(errors, f"cannot score {path}")
    return out


def read_audit(csv_path, key_path) -> list:
    """[{qid, view, text, label}] of the LLM audit (audit.csv and audit_key.json, scripts/make_audit.py)."""
    key = {int(k["item"]): k for k in json.loads(Path(key_path).read_text(encoding="utf-8"))}
    rows, errors = [], []
    with Path(csv_path).open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            item = str(r.get("item") or "").strip()
            k = key.get(int(item)) if item.isdigit() else None
            if k is None:
                errors.append(f"audit item {item!r} is not in {Path(key_path).name}")
                continue
            try:
                label = data.normalize_same_need(r.get("same_need"))
            except ValueError as e:
                errors.append(f"audit item {item}: {e}")
                continue
            rows.append({"qid": str(k["qid"]).strip(), "view": str(k["view"]).strip(),
                         "text": r.get("rewritten_query") or "", "label": label})
    _fail(errors, f"cannot read the audit {csv_path}")
    return rows


def read_filter(path) -> dict:
    """{(qid, view): (normalized text, 'kept' | 'dropped', reason)} for the variety rewrites of a
    run's variants.jsonl (rows of ``dialects.VariantRecord``)."""
    out = {}
    for r in read_jsonl(path):
        if r.get("kind", "variety") != "variety" or "kept" not in r or r.get("filter_reason") == "no variant":
            continue
        out[(str(r["qid"]).strip(), str(r["view"]).strip())] = (
            _norm(r.get("text")), "kept" if r["kept"] else "dropped", r.get("filter_reason") or "")
    if not out:
        raise SystemExit(f"{path}: no variety rewrite with a 'kept' field (is it a run's variants.jsonl?)")
    return out


def _sha256(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ---------------------------------------------------------------- tables

def _varieties(items) -> list:
    present = {it["variety"] for it in items}
    return [v for v in CONFIRMATORY_VARIETIES if v in present] + sorted(present - set(CONFIRMATORY_VARIETIES))


def counts_table(cur: list, author: dict) -> list:
    """Items per kind and variety, plus rows for 'all', by the author's label."""
    rows = []
    for kind in KINDS + ("all",):
        for variety in (_varieties(cur) if kind != "all" else []) + ["all"]:
            labs = [author.get(it["key"], "") for it in cur
                    if kind in ("all", it["kind"]) and variety in ("all", it["variety"])]
            if labs or variety == "all":
                c = Counter(labs)
                rows.append({"kind": kind, "variety": variety, "items": len(labs), "labelled": len(labs) - c[""],
                             **{NAMES[x]: c[x] for x in LABELS}})
    return rows


def changed_share(cur: list, author: dict, alpha: float = 0.05) -> list:
    """Per kind and variety: of the items the author labelled, the share labelled changed (exact CI)."""
    rows = []
    for kind in KINDS:
        for variety in _varieties(cur) + ["all"]:
            labs = [author.get(it["key"], "") for it in cur if it["kind"] == kind and variety in ("all", it["variety"])]
            if not labs:
                continue
            n, k = sum(1 for x in labs if x), labs.count("no")
            lo, hi = clopper_pearson(k, n, alpha)
            rows.append({"kind": kind, "variety": variety, "labelled": n, "changed": k,
                         "share_changed": k / n if n else NAN, "ci_lo": lo, "ci_hi": hi})
    return rows


def confusion(pairs: list, columns) -> list:
    """The author's label (rows) against the other side (columns), from (author, other) pairs."""
    c = Counter(pairs)
    return [{"author": NAMES[a], **{NAMES.get(b, b): c[(a, b)] for b in columns}} for a in LABELS]


def confirmatory_table(cur: list, author: dict) -> list:
    """Per variety: the queries whose rewrite (view v) and control (view ctrl:v) are both on the
    sheets ('pairs'), the pairs that the author labelled same need for both ('confirmatory_pairs'),
    and the labels behind the excluded pairs. A pair can be excluded for both of its items."""
    lab = {(it["kind"], it["variety"], it["qid"]): author.get(it["key"], "") for it in cur}
    rows = []
    for v in _varieties(cur):
        rewrites = {q for kind, var, q in lab if kind == "variety" and var == v}
        pairs = [q for q in sorted(rewrites) if ("control", v, q) in lab]
        r = Counter(lab[("variety", v, q)] for q in pairs)
        c = Counter(lab[("control", v, q)] for q in pairs)
        ok = sum(lab[("variety", v, q)] == "yes" and lab[("control", v, q)] == "yes" for q in pairs)
        rows.append({"variety": v, "family": "confirmatory" if v in CONFIRMATORY_VARIETIES else "descriptive",
                     "rewrites": len(rewrites), "pairs": len(pairs), "rewrite_same_need": r["yes"],
                     "control_same_need": c["yes"], "confirmatory_pairs": ok, "excluded": len(pairs) - ok,
                     **{f"rewrite_{NAMES[x]}": r[x] for x in LABELS[1:]},
                     **{f"control_{NAMES[x]}": c[x] for x in LABELS[1:]}})
    if rows:
        rows.append({"variety": "all", "family": "",
                     **{k: sum(r[k] for r in rows) for k in rows[0] if k not in ("variety", "family")}})
    return rows


# ---------------------------------------------------------------- output

def _write_csv(path: Path, rows: list, fields: list) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def _fmt(x) -> str:
    if isinstance(x, float):
        return "n/a" if x != x else f"{x:.3f}"
    return str(x)


def _ci(lo, hi) -> str:
    return "n/a" if lo != lo else f"[{lo:.3f}, {hi:.3f}]"


def _md(rows: list, cols: list) -> list:
    return (["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
            + ["| " + " | ".join(_fmt(r.get(c, "")) for c in cols) + " |" for r in rows] + [""])


def _tally(counter: Counter, order) -> str:
    return ", ".join(f"{counter[w]} {w}" for w in order if counter[w])


KAPPA_FIELDS = ["comparison", "method", "items", "agreement", "kappa", "ci_lo", "ci_hi", "n_boot", "boot_undefined",
                "seed"]


def score(labels, keys, volunteer=None, volunteer_key=None, audit=None, audit_key=None, filters=None,
          results="results", n_boot: int = 10_000, seed: int = 0, alpha: float = 0.05, log=print) -> Path:
    """Score the meaning check into ``<results>/meaning-check/<UTC>/`` and return that folder.
    ``filters``: {name: path of a run's variants.jsonl}."""
    filters = {str(n): Path(p) for n, p in (filters or {}).items()}
    keys = [Path(k) for k in keys]
    items, current = load_keys(keys)
    author = read_labels(labels, items, current, "author")
    cur = [items[k] for k in sorted(set(current.values()))]
    superseded = [items[k] for k in sorted(items) if current[k[:2]] != k]
    boot = {"n_boot": n_boot, "alpha": alpha, "seed": seed}
    kappas, confusions, notes = [], {}, {}

    vol_pairs = []
    if volunteer:
        vitems, vcurrent = load_keys([volunteer_key])
        vlab = read_labels(volunteer, vitems, vcurrent, "volunteer")
        alien = [k for k in vitems if k not in items]
        if alien:
            raise SystemExit(f"{len(alien)} item(s) of {volunteer_key} are on none of the author's sheets (--key), "
                             f"e.g. {alien[0]}")
        vol_pairs = [(author.get(k, ""), vlab.get(k, "")) for k in sorted(vitems)]
        kappas += kappa_rows("volunteer", vol_pairs, **boot)
        confusions["volunteer"] = confusion(vol_pairs, LABELS)
        n_vol, n_both = sum(1 for _, y in vol_pairs if y), sum(1 for x, y in vol_pairs if x and y)
        notes["volunteer"] = (f"The volunteer's {len(vol_pairs)} items: the volunteer labelled {n_vol}, "
                              f"both raters {n_both}.")
    if audit:
        pairs, where = [], Counter()
        for r in read_audit(audit, audit_key):
            key = (r["qid"], r["view"], _norm(r["text"]))
            if key in items:
                pairs.append((author.get(key, ""), r["label"]))
                where["on the sheets"] += 1
            elif (r["qid"], r["view"]) in current:
                where["on the sheets with another text"] += 1
            else:
                where["not on the sheets"] += 1
        kappas += kappa_rows("audit", pairs, **boot)
        confusions["audit"] = confusion(pairs, LABELS)
        notes["audit"] = (f"Labels by an LLM (Claude), not a human. Of the {sum(where.values())} audit items, "
                          + _tally(where, ("on the sheets", "on the sheets with another text", "not on the sheets"))
                          + ".")
    for name, path in filters.items():
        dec = read_filter(path)
        pairs, where, reasons = [], Counter(), Counter()
        for it in cur:
            if it["kind"] != "variety":
                continue
            f = dec.get((it["qid"], it["view"]))
            if f is None:
                where["absent from the run"] += 1
            elif f[0] != it["key"][2]:
                where["with another text in the run"] += 1
            else:
                pairs.append((author.get(it["key"], ""), f[1]))
                reasons[f[2]] += 1
                where["matched"] += 1
        kappas += kappa_rows(f"filter:{name}", [(x, "yes" if d == "kept" else "no") for x, d in pairs],
                             methods=("unsure_dropped",), **boot)
        confusions[f"filter_{name}"] = confusion(pairs, DECISIONS)
        unfiltered = " This run applied no filter." if pairs and set(reasons) == {"no filter"} else ""
        notes[f"filter_{name}"] = (f"`{path}`. Of the variety rewrites on the sheets, "
                                   + _tally(where, ("matched", "with another text in the run", "absent from the run"))
                                   + "." + unfiltered)

    counts, shares = counts_table(cur, author), changed_share(cur, author, alpha)
    confirm = confirmatory_table(cur, author)

    inputs = [labels, *keys, volunteer, volunteer_key, audit, audit_key, *filters.values()]
    config = {"labels": str(labels), "keys": [str(k) for k in keys],
              "volunteer": str(volunteer) if volunteer else None,
              "volunteer_key": str(volunteer_key) if volunteer_key else None,
              "audit": str(audit) if audit else None, "audit_key": str(audit_key) if audit_key else None,
              "filters": {n: str(p) for n, p in filters.items()}, "n_boot": n_boot, "seed": seed, "alpha": alpha,
              "sha256": {str(p): _sha256(p) for p in inputs if p}}
    run = RunDir(results, "meaning-check", config)
    _write_csv(run.file("counts.csv"), counts, list(counts[0]))
    _write_csv(run.file("changed_share.csv"), shares,
               ["kind", "variety", "labelled", "changed", "share_changed", "ci_lo", "ci_hi"])
    _write_csv(run.file("kappa.csv"), kappas, KAPPA_FIELDS)
    for name, rows in confusions.items():
        _write_csv(run.file(f"confusion_{name}.csv"), rows, list(rows[0]))
    _write_csv(run.file("confirmatory.csv"), confirm, list(confirm[0]) if confirm else ["variety"])

    # summary.md
    tot = {(r["kind"], r["variety"]): r for r in counts}
    share = {(r["kind"], r["variety"]): r for r in shares}
    pct = int(round(100 * (1 - alpha)))
    lines = ["# Meaning check scores (analysis plan amendment 1, A2)", "",
             f"- Author: {tot[('all', 'all')]['labelled']} of {tot[('all', 'all')]['items']} items labelled "
             f"(variety rewrites {tot[('variety', 'all')]['labelled']} of {tot[('variety', 'all')]['items']}, "
             f"controls {tot[('control', 'all')]['labelled']} of {tot[('control', 'all')]['items']}). "
             "yes = same need, no = changed. An unlabelled item is excluded like an unsure one."]
    if superseded:
        c = Counter(NAMES[author.get(it["key"], "")] for it in superseded)
        lines.append(f"- Superseded by a later sheet's text: {len(superseded)} item(s) ("
                     + ", ".join(f"{n} {lab}" for lab, n in sorted(c.items())) + "). They are left out of the "
                     "counts, shares, filter matrices and confirmatory pairs. The volunteer comparison uses the "
                     "texts the volunteer saw.")
    lines += ["- Inputs and their SHA-256: `config.yaml`. No model was called.", "",
              "## The author's labels", "",
              f"Share changed: of the labelled items, with an exact (Clopper-Pearson) {pct}% CI.", ""]
    table = [{**r, "share changed": _fmt(share[(r["kind"], r["variety"])]["share_changed"])
              if (r["kind"], r["variety"]) in share else "",
              f"{pct}% CI": _ci(share[(r["kind"], r["variety"])]["ci_lo"], share[(r["kind"], r["variety"])]["ci_hi"])
              if (r["kind"], r["variety"]) in share else ""} for r in counts]
    lines += _md(table, ["kind", "variety", "items", "same_need", "changed", "unsure", "unlabelled", "share changed",
                         f"{pct}% CI"])
    if kappas:
        lines += [f"## Cohen's kappa ({pct}% percentile bootstrap CI over items; {n_boot} resamples, seed {seed})", ""]
        lines += _md([{**r, "CI": _ci(r["ci_lo"], r["ci_hi"])} for r in kappas],
                     ["comparison", "method", "items", "agreement", "kappa", "CI", "boot_undefined"])
        titles = {"volunteer": "volunteer", "audit": "LLM audit"}
        for name, rows in confusions.items():
            what = titles.get(name, f"filter `{name[len('filter_'):]}`")
            lines += [f"### The author (rows) against the {what} (columns)", "", notes[name], ""]
            lines += _md(rows, list(rows[0]))
    lines += ["## Confirmatory pairs (rewrite and control both labelled same need)", ""]
    lines += _md(confirm, ["variety", "family", "rewrites", "pairs", "confirmatory_pairs", "excluded"])
    family = [r for r in confirm if r["family"] == "confirmatory"]
    if confirm:
        lines.append(f"Confirmatory family ({', '.join(r['variety'] for r in family) or 'none'}): "
                     f"{sum(r['confirmatory_pairs'] for r in family)} pairs; all varieties: "
                     f"{confirm[-1]['confirmatory_pairs']}. `rq1_did` analyses these queries when `human_labels:` "
                     "points to these labels. The reasons for each exclusion are in `confirmatory.csv`.")
    text = "\n".join(lines).rstrip() + "\n"
    run.file("summary.md").write_text(text, encoding="utf-8")
    log(text)
    log(f"-> {run.path}")
    return run.path


def _filter_arg(text: str) -> "tuple[str, Path]":
    name, sep, path = text.partition("=")
    if not sep or not path or not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
        raise argparse.ArgumentTypeError(f"expected NAME=PATH, NAME of letters, digits, '_', '.' or '-'; got {text!r}")
    return name, Path(path)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--labels", type=Path, required=True, help="the author's labels (human_labels.csv)")
    ap.add_argument("--key", type=Path, action="append", required=True,
                    help="key of each sheet in --labels (meaning_check_key.json; repeatable, in --load order)")
    ap.add_argument("--volunteer", type=Path, help="the volunteer's labels (volunteer_labels.csv)")
    ap.add_argument("--volunteer-key", type=Path, help="volunteer_key.json")
    ap.add_argument("--audit", type=Path, help="the LLM audit's audit.csv")
    ap.add_argument("--audit-key", type=Path, help="the LLM audit's audit_key.json")
    ap.add_argument("--filter", type=_filter_arg, action="append", default=[], metavar="NAME=PATH",
                    help="a run's variants.jsonl with its filter's kept decisions (repeatable)")
    ap.add_argument("--n-boot", type=int, default=10_000, help="bootstrap resamples for kappa (default 10000)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--alpha", type=float, default=0.05, help="1 - confidence level (default 0.05)")
    ap.add_argument("--results", default="results", help="root of the run folder (default results)")
    args = ap.parse_args(argv)
    if bool(args.volunteer) != bool(args.volunteer_key):
        ap.error("--volunteer and --volunteer-key go together")
    if bool(args.audit) != bool(args.audit_key):
        ap.error("--audit and --audit-key go together")
    names = [n for n, _ in args.filter]
    if len(set(names)) != len(names):
        ap.error(f"each --filter needs its own NAME, got {names}")
    paths = [args.labels, *args.key, args.volunteer, args.volunteer_key, args.audit, args.audit_key,
             *(p for _, p in args.filter)]
    missing = [str(p) for p in paths if p and not p.is_file()]
    if missing:
        ap.error("no such file: " + ", ".join(missing))
    score(args.labels, args.key, args.volunteer, args.volunteer_key, args.audit, args.audit_key, dict(args.filter),
          results=args.results, n_boot=args.n_boot, seed=args.seed, alpha=args.alpha)
    return 0


if __name__ == "__main__":
    sys.exit(main())
