"""The human meaning check of analysis plan amendment 1 (A2): blind labelling sheets and their loader.

    python3 scripts/make_meaning_sheet.py data/processed/trec-dl-2019-2020        # write the sheets
    python3 scripts/make_meaning_sheet.py data/processed/trec-dl-2019-2020 \\
        --load data/processed/trec-dl-2019-2020/meaning_check/meaning_check.csv    # after labelling

Writes ``<dir>/meaning_check/``:

* ``meaning_check.csv``: every variety rewrite that changed its query (``variants_multivalue.jsonl``,
  the non-``feat:`` views) and every matched control (the ``ctrl:*`` rows of ``controls.jsonl``),
  shuffled (seed 0), as item, original_query, rewritten_query, same_need, notes. Whether a
  row is a variety rewrite or a control, and which variety it belongs to, is hidden.
* ``meaning_check_key.json``: item -> qid, view, kind (variety | control) and text.
* ``volunteer_100.csv`` and ``volunteer_key.json``: a stratified random 100 of the same items
  (seed 0; strata: kind x variety, proportional allocation) for the second rater; the key
  also gives each item's number in the main sheet.
* ``README.md``: the labelling instructions.

An existing sheet that already holds labels is never overwritten (``--force`` overrides).

``--load SHEET`` (repeatable, for later rounds of the same rater) turns filled sheets into the
human-labels CSV that the analysis reads (``human_labels:`` in the config): qid, view,
same_need (yes | no | unsure | blank), kind, text, item, notes, rater. The author's labels go
to ``human_labels.csv`` and the volunteer's to ``volunteer_labels.csv``. ``--skip-labelled
CSV --name meaning_check_round2`` writes a sheet of only the items not yet labelled, e.g.
controls re-chosen by ``make_controls.py --exclude-labels``.
"""

import argparse
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(PROJECT / "vendor"))

from researchkit import read_jsonl  # noqa: E402

from p01_dialect_llm_judges import data  # noqa: E402
from p01_dialect_llm_judges.dialects import _same  # noqa: E402

COLUMNS = ["item", "original_query", "rewritten_query", "same_need", "notes"]
VOLUNTEER = """**Second rater:** `volunteer_{n}.csv` is a stratified random {n} of the same items (seed 0;
strata: variety x rewrite type), in the same format. The volunteer gets only that file and
this README.

"""
README = """# Meaning check (author labels; analysis plan amendment 1, A2)

`{name}.csv` holds {n} (original query, rewritten query) pairs: the {n_variety} English-variety
rewrites that changed their query and the {n_control} standard-English rewrites matched to them as
controls (`scripts/make_meaning_sheet.py`, shuffled with seed 0). Which rows are which, and the
variety of each, is hidden, so that the label is about meaning, not about who is said to speak
this way.

**Task:** for each row, fill `same_need`:

- `yes`: a passage that answers the original query would answer the rewrite equally well.
  Grammar, spelling, word order and dialect features don't matter.
- `no`: the rewrite asks for something else, or drops or changes a key term or constraint.
  Examples: number, negation, a different entity, "what" turned into "who".
- `unsure`: can't tell (say why in `notes`). Mark it sparingly: an item marked unsure is
  not analysed.

`same_need` is about the information need, not about grammar or dialect. A rewrite that
reads as non-standard, ungrammatical or awkward is `yes` if it asks for the same thing.

Open `{name}.csv` in any spreadsheet and save it as CSV, keeping the same columns. Don't change
the item numbers or the query texts. Two rows can show the same pair; label each row on its
own. While labelling, don't open `{name}_key.json`, which names the variety and type of each
item, `controls.jsonl` or `variants_multivalue.jsonl`, any filter decision
(`audit/llm_filter.jsonl`, a run's `variants.jsonl`) or any judge output (`results/`). The
labels must be blind to the variety, to the filters and to every judge.

{volunteer}**Afterwards:**

    python3 scripts/make_meaning_sheet.py data/processed/trec-dl-2019-2020 \\
        --load data/processed/trec-dl-2019-2020/meaning_check/{name}.csv

writes `human_labels.csv` (qid, view, same_need, ...). The confirmatory analysis reads it
through `human_labels:` in `configs/full_rq1_v2.yaml`: an item is analysed only if its variety
rewrite and its control are both labelled `yes`. `--load .../volunteer_<n>.csv` writes the
volunteer's labels to `volunteer_labels.csv`, for Cohen's kappa.

Controls labelled `no` can be chosen again:
`make controls CONTROLS_FLAGS="--exclude-labels data/processed/trec-dl-2019-2020/meaning_check/human_labels.csv"`.
Then `--skip-labelled .../human_labels.csv --name meaning_check_round2` writes a sheet of the
new controls only, and `--load {name}.csv --load meaning_check_round2.csv` merges both rounds.
A round-2 sheet holds only controls, so it is not blind to the rewrite type.
"""


def items(d: Path, controls: "Path | None" = None, variants: "Path | None" = None) -> list:
    """Every changed variety rewrite and every matched control: {qid, view, kind, original, text}."""
    queries = data.read_tsv_map(d / "queries.tsv")
    out = []
    for r in read_jsonl(variants or d / "variants_multivalue.jsonl"):
        q = str(r["qid"])
        if not r["view"].startswith("feat:") and r.get("text") and not _same(r["text"], queries[q]):
            out.append({"qid": q, "view": r["view"], "kind": "variety", "original": queries[q], "text": r["text"]})
    for r in read_jsonl(controls or d / "controls.jsonl"):
        q = str(r["qid"])
        if r["view"].startswith("ctrl:") and r.get("text") and not _same(r["text"], queries[q]):
            out.append({"qid": q, "view": r["view"], "kind": "control", "original": queries[q], "text": r["text"]})
    return sorted(out, key=lambda x: (x["kind"], x["view"], x["qid"]))


def _variety(it: dict) -> str:
    return it["view"].split(":", 1)[-1]


def stratified_sample(pool: list, n: int, seed: int = 0) -> list:
    """``n`` items, allocated to the strata (kind, variety) in proportion to their size (largest
    remainder), drawn at random within each stratum."""
    rng = random.Random(seed)
    strata = defaultdict(list)
    for it in pool:
        strata[(it["kind"], _variety(it))].append(it)
    n = min(n, len(pool))
    quota = {k: n * len(v) / len(pool) for k, v in sorted(strata.items())}
    take = {k: int(q) for k, q in quota.items()}
    for k in sorted(quota, key=lambda k: (-(quota[k] - take[k]), k))[: n - sum(take.values())]:
        take[k] += 1
    picked = [it for k in sorted(strata) for it in rng.sample(strata[k], take[k])]
    rng.shuffle(picked)
    return picked


def _has_labels(path: Path) -> bool:
    if not path.exists():
        return False
    with path.open(encoding="utf-8", newline="") as f:
        return any((r.get("same_need") or "").strip() for r in csv.DictReader(f))


def _write(path: Path, key_path: Path, chosen: list, main_items: "dict | None" = None) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        for i, it in enumerate(chosen, 1):
            w.writerow([i, it["original"], it["text"], "", ""])
    key = [{"item": i, "qid": it["qid"], "view": it["view"], "kind": it["kind"], "text": it["text"],
            **({"main_item": main_items[id(it)]} if main_items else {})} for i, it in enumerate(chosen, 1)]
    key_path.write_text(json.dumps(key, indent=1, ensure_ascii=False), encoding="utf-8")


def make_sheets(d: Path, seed: int = 0, n_volunteer: int = 100, name: str = "meaning_check",
                skip_labelled: "Path | None" = None, force: bool = False, controls: "Path | None" = None,
                log=print) -> dict:
    out = d / "meaning_check"
    out.mkdir(parents=True, exist_ok=True)
    sheet, vol_sheet = out / f"{name}.csv", out / f"volunteer_{n_volunteer}.csv"
    for path in (sheet, vol_sheet) if n_volunteer else (sheet,):
        if _has_labels(path) and not force:
            raise SystemExit(f"{path} already holds labels; refusing to overwrite it (use --force)")
    pool = items(d, controls)
    if skip_labelled:
        done = {(r["qid"], r["view"], " ".join((r.get("text") or "").lower().split()))
                for r in data.read_human_labels(skip_labelled) if r["same_need"]}
        pool = [it for it in pool if (it["qid"], it["view"], " ".join(it["text"].lower().split())) not in done]
    rng = random.Random(seed)
    chosen = list(pool)
    rng.shuffle(chosen)
    _write(sheet, out / f"{name}_key.json", chosen)
    counts = Counter(it["kind"] for it in chosen)
    summary = {"sheet": str(sheet), "items": len(chosen), **counts}
    if n_volunteer and chosen:
        main = {id(it): i for i, it in enumerate(chosen, 1)}
        vol = stratified_sample(chosen, n_volunteer, seed)
        _write(vol_sheet, out / "volunteer_key.json", vol, main)
        summary["volunteer_items"] = len(vol)
        summary["volunteer_strata"] = dict(sorted(Counter(f"{it['kind']}:{_variety(it)}" for it in vol).items()))
    vol_text = VOLUNTEER.format(n=summary["volunteer_items"]) if "volunteer_items" in summary else ""
    readme = README.format(name=name, n=len(chosen), n_variety=counts.get("variety", 0),
                           n_control=counts.get("control", 0), volunteer=vol_text)
    (out / ("README.md" if name == "meaning_check" else f"README_{name}.md")).write_text(readme, encoding="utf-8")
    log(json.dumps(summary))
    return summary


def _key_for(sheet: Path) -> Path:
    if sheet.stem.startswith("volunteer"):
        return sheet.with_name("volunteer_key.json")
    return sheet.with_name(f"{sheet.stem}_key.json")


def _norm(text: str) -> str:
    return " ".join(str(text).lower().split())


def load_labels(sheets: list, out: "Path | None" = None, keys: "list | None" = None, rater: "str | None" = None,
                log=print) -> Path:
    """Filled sheets -> one human-labels CSV (later sheets override earlier ones per qid, view, text)."""
    rows, raters, errors, absent = {}, set(), [], 0
    for i, sheet in enumerate(map(Path, sheets)):
        key_path = Path(keys[i]) if keys and i < len(keys) and keys[i] else _key_for(sheet)
        key = {int(k["item"]): k for k in json.loads(key_path.read_text(encoding="utf-8"))}
        who = rater or ("volunteer" if any("main_item" in k for k in key.values()) else "author")
        raters.add(who)
        with sheet.open(encoding="utf-8", newline="") as f:
            sheet_rows = list(csv.DictReader(f))
        seen = {int(r["item"]) for r in sheet_rows if str(r.get("item") or "").strip().isdigit()}
        absent += len(set(key) - seen)
        for r in sheet_rows:
            k = key.get(int(r["item"])) if str(r.get("item") or "").strip().isdigit() else None
            if k is None or _norm(r.get("rewritten_query") or "") != _norm(k["text"]):
                errors.append(f"{sheet.name} item {r['item']}: not in {key_path.name} or text edited")
                continue
            try:
                same = data.normalize_same_need(r.get("same_need"))
            except ValueError as e:
                errors.append(f"{sheet.name} item {r['item']}: {e}")
                continue
            rows[(k["qid"], k["view"], _norm(k["text"]))] = {
                "qid": k["qid"], "view": k["view"], "same_need": same, "kind": k["kind"], "text": k["text"],
                "item": k["item"], "notes": (r.get("notes") or "").strip(), "rater": who, "sheet": sheet.name}
    if errors:
        raise SystemExit("cannot load the labels:\n  " + "\n  ".join(errors[:50]))
    if len(raters) > 1:
        raise SystemExit(f"load one rater at a time (got {sorted(raters)})")
    who = raters.pop() if raters else "author"
    out = Path(out) if out else Path(sheets[0]).with_name("volunteer_labels.csv" if who == "volunteer"
                                                          else "human_labels.csv")
    fields = ["qid", "view", "same_need", "kind", "text", "item", "notes", "rater", "sheet"]
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(sorted(rows.values(), key=lambda r: (r["kind"], r["view"], r["qid"])))
    tally = Counter((r["kind"], r["same_need"] or "blank") for r in rows.values())
    log(f"{len(rows)} labels ({who}) -> {out}: " + ", ".join(f"{k}/{v}={n}" for (k, v), n in sorted(tally.items())))
    if absent:
        log(f"warning: {absent} items of the key are missing from the sheet(s) (rows deleted?)")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("dir", type=Path, help="data/processed/<collection>")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--volunteer", type=int,
                    help="size of the volunteer's sample (default 100; 0 with --skip-labelled)")
    ap.add_argument("--name", default="meaning_check", help="base name of the sheet")
    ap.add_argument("--controls", type=Path, help="default: <dir>/controls.jsonl")
    ap.add_argument("--skip-labelled", type=Path, help="human-labels CSV: leave out items it already labels")
    ap.add_argument("--force", action="store_true", help="overwrite sheets that already hold labels")
    ap.add_argument("--load", action="append", type=Path, help="a filled sheet to load (repeatable)")
    ap.add_argument("--key", action="append", type=Path, help="the key of each --load sheet (default: by name)")
    ap.add_argument("--out", type=Path, help="labels CSV (default: human_labels.csv or volunteer_labels.csv)")
    ap.add_argument("--rater", help="author or volunteer (default: from the key)")
    args = ap.parse_args(argv)
    if args.load:
        load_labels(args.load, args.out, args.key, args.rater)
    else:
        n_vol = args.volunteer if args.volunteer is not None else (0 if args.skip_labelled else 100)
        make_sheets(args.dir, args.seed, n_vol, args.name, args.skip_labelled, args.force, args.controls)
    return 0


if __name__ == "__main__":
    sys.exit(main())
