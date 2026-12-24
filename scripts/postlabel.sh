#!/usr/bin/env bash
# Post-labelling automation for p01: runs docs/submission/post-label-runbook.md steps 0-10 in order.
#
#   bash scripts/postlabel.sh [--resume] [--with-filters] [--with-repro]
#
# Blind by design: every command's output goes to results/postlabel-<ts>.log, never to the screen.
# The screen shows only step names and PASS/FAIL of the checks. Do not tail the log's end.
# Every run folder is recorded in results/postlabel-manifest-<ts>.env (VAR=path lines), which
# scripts/fill_results.py reads to write paper/results_values.tex.
#
# --resume        reuse human_labels.csv and the run folders of the newest manifest; steps whose
#                 variable is already in it are skipped (step 3 refuses to rerun without it)
# --with-filters  step 4's LLM-filter and lexical-filter reruns and the FILTERS meaning-score (GPU queue)
# --with-repro    step 10's make repro (needs the Ollama server up)
set -euo pipefail
cd "$(dirname "$0")/.."

RESUME=0; FILTERS_ON=0; REPRO_ON=0
for a in "$@"; do
  case "$a" in
    --resume) RESUME=1 ;;
    --with-filters) FILTERS_ON=1 ;;
    --with-repro) REPRO_ON=1 ;;
    -h|--help) sed -n 2,14p "$0"; exit 0 ;;
    *) echo "unknown option: $a" >&2; exit 2 ;;
  esac
done

PY=.venv/bin/python
DATA=data/processed/trec-dl-2019-2020
MC=$DATA/meaning_check
HL=$MC/human_labels.csv
latest() { ls -d "results/$1"/*/ | sort | tail -1 | sed 's#/$##'; }   # newest run folder of results/<name>/
has_run() { compgen -G "results/$1/*/" > /dev/null; }

TS=$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p results
LOG=results/postlabel-$TS.log
MANIFEST=results/postlabel-manifest-$TS.env
PREV=""
if [ "$RESUME" = 1 ]; then
  PREV=$(ls results/postlabel-manifest-*.env 2>/dev/null | sort | tail -1 || true)
  if [ -n "$PREV" ]; then
    # shellcheck disable=SC1090
    source "$PREV"
    grep -E '^[A-Z0-9_]+=' "$PREV" > "$MANIFEST" || true
  fi
fi
touch "$MANIFEST"
echo "log (do not read its end): $LOG"
echo "manifest: $MANIFEST ${PREV:+(resumed from $PREV)}"

step() { echo "== $*"; echo "== $* ($(date -u +%FT%TZ))" >> "$LOG"; }
run() { "$@" >> "$LOG" 2>&1 || { echo "FAIL: command failed: $1 $2 (see the log)"; exit 1; }; }
record() {  # record VAR path: set it and write it to the manifest (replacing an earlier line)
  local var=$1 path=$2
  [ -d "$path" ] || { echo "FAIL: $var: no folder $path"; exit 1; }
  printf -v "$var" '%s' "$path"
  grep -v "^$var=" "$MANIFEST" > "$MANIFEST.tmp" || true
  echo "$var=$path" >> "$MANIFEST.tmp"; mv "$MANIFEST.tmp" "$MANIFEST"
}
done_var() { [ "$RESUME" = 1 ] && [ -n "${!1:-}" ] && [ -d "${!1}" ]; }
check() { if "$@" >> "$LOG" 2>&1; then echo "PASS: $CHECK_NAME"; else echo "FAIL: $CHECK_NAME"; exit 1; fi; }

# Checks print nothing from the result tables: only counts of bad rows, and only to the log.
cache_check() {  # judge_stats.csv cached == prompts; parse_paths.csv has no error status
  CHECK_NAME="cache-only, no parse error: $1" check "$PY" - "$1" <<'EOF'
import csv, sys
from pathlib import Path
run = Path(sys.argv[1]); bad = 0
with open(run / "judge_stats.csv", newline="") as f:
    rows = list(csv.DictReader(f))
bad += sum(1 for r in rows if float(r["cached"]) != float(r["prompts"])) + (0 if rows else 1)
pp = run / "parse_paths.csv"
if pp.is_file():
    with open(pp, newline="") as f:
        bad += sum(1 for r in csv.DictReader(f) if r.get("status") == "error")
print(f"{run}: bad rows {bad}")
sys.exit(1 if bad else 0)
EOF
}
reproduces_check() {  # every 'reproduces ...:' line of summary.md ends in yes
  CHECK_NAME="summary.md reproduces ... yes: $1" check "$PY" - "$1/summary.md" <<'EOF'
import sys
lines = [l for l in open(sys.argv[1], encoding="utf-8") if "reproduces" in l and ":" in l]
import re
ok = bool(lines) and all(re.search(r": yes(:|\.?$)", l.rstrip()) for l in lines)
print(f"{sys.argv[1]}: {len(lines)} reproduces line(s), all yes: {ok}")
sys.exit(0 if ok else 1)
EOF
}

# ---------------------------------------------------------------- 0. preflight
step "0. preflight"
label_counts() {  # prints "rows blank invalid"; never label values
  "$PY" - "$1" <<'EOF'
import csv, sys
with open(sys.argv[1], newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
v = [(r.get("same_need") or "").strip().lower() for r in rows]
print(len(rows), sum(1 for x in v if not x), sum(1 for x in v if x and x not in ("yes", "no", "unsure")))
EOF
}
read -r N BLANK BAD < <(label_counts "$MC/meaning_check.csv")
echo "meaning_check.csv: rows $N, blank $BLANK, invalid $BAD"
[ "$BLANK" = 0 ] && [ "$BAD" = 0 ] && [ "$N" -gt 0 ] || { echo "FAIL: labelling not finished"; exit 1; }
echo "PASS: every row has same_need in yes/no/unsure"
VOL=0
if [ -f "$MC/volunteer_100.csv" ]; then
  read -r VN VBLANK VBAD < <(label_counts "$MC/volunteer_100.csv")
  echo "volunteer_100.csv: rows $VN, blank $VBLANK, invalid $VBAD"
  if [ "$VBLANK" = 0 ] && [ "$VBAD" = 0 ] && [ "$VN" -gt 0 ]; then VOL=1; echo "volunteer steps: on"
  else echo "volunteer steps: off (not fully labelled)"; fi
fi
if [ -e "$HL" ] && [ "$RESUME" = 0 ]; then
  echo "FAIL: $HL already exists; pass --resume to reuse it"; exit 1
fi
for r in full-rq1-v2-a3 full-rq1-m1-a3 full-rq1-m2-a3 full-rq1-p2-a3 full-rq2-a3 full-rq2-null-a3; do
  has_run "$r" || { echo "FAIL: no results/$r run (make full-a3 not finished?)"; exit 1; }
done
echo "PASS: the six -a3 run folders exist (confirm completion from the GPU queue log's start/end lines)"

# ---------------------------------------------------------------- 1. load labels + timestamp
step "1. load labels"
if [ -e "$HL" ]; then
  echo "reusing $HL (--resume)"
else
  run "$PY" scripts/make_meaning_sheet.py "$DATA" --load "$MC/meaning_check.csv" --key "$MC/meaning_check_key.json" --out "$HL"
  STAMP=("$HL")
  if [ "$VOL" = 1 ]; then
    run "$PY" scripts/make_meaning_sheet.py "$DATA" --load "$MC/volunteer_100.csv" --key "$MC/volunteer_key.json" --out "$MC/volunteer_labels.csv"
    STAMP+=("$MC/volunteer_labels.csv")
  fi
  run bash ../../shared/ops/timestamp.sh stamp "${STAMP[@]}"
  echo "PASS: labels loaded and stamped (run timestamp.sh upgrade on the .ots files in a few hours)"
fi

# ---------------------------------------------------------------- 2. meaning score
step "2. meaning score"
if ! done_var MC_RUN; then run make meaning-score; record MC_RUN "$(latest meaning-check)"; fi

# ---------------------------------------------------------------- 3. confirmatory RQ1
step "3. confirmatory RQ1 (full-rq1-v2-a3-human)"
if ! done_var V2A3; then
  if has_run full-rq1-v2-a3-human; then
    [ "$RESUME" = 1 ] || { echo "FAIL: a full-rq1-v2-a3-human run exists; pass --resume to reuse it"; exit 1; }
    echo "reusing the existing full-rq1-v2-a3-human run"
  else
    run make full-v2-a3 ARGS="human_labels=$HL name=full-rq1-v2-a3-human"
  fi
  record V2A3 "$(latest full-rq1-v2-a3-human)"
fi
cache_check "$V2A3"

# ---------------------------------------------------------------- 4. sensitivity runs
step "4. as-registered RQ1 (full-rq1-v2-human)"
if ! done_var V2REG; then
  if has_run full-rq1-v2-human; then
    [ "$RESUME" = 1 ] || { echo "FAIL: a full-rq1-v2-human run exists; pass --resume to reuse it"; exit 1; }
  else
    run make full-v2 ARGS="human_labels=$HL name=full-rq1-v2-human"
  fi
  record V2REG "$(latest full-rq1-v2-human)"
fi
cache_check "$V2REG"
done_var V2A3ALL || record V2A3ALL "$(latest full-rq1-v2-a3)"
if [ "$FILTERS_ON" = 1 ]; then
  step "4. filter reruns (GPU queue job)"
  if ! done_var FILT_LLM; then
    run make full-v2-a3 ARGS="name=full-rq1-v2-a3-llmfilter filter.kind=llm filter.spec=ollama:mistral-nemo:12b filter.max_tokens=8 filter.seed=0"
    record FILT_LLM "$(latest full-rq1-v2-a3-llmfilter)"
  fi
  if ! done_var FILT_LEX; then
    run make full-v2-a3 ARGS="name=full-rq1-v2-a3-lexical filter.kind=lexical filter.min_overlap=0.6"
    record FILT_LEX "$(latest full-rq1-v2-a3-lexical)"
  fi
  run make meaning-score FILTERS="--filter llm=$FILT_LLM/variants.jsonl --filter lexical=$FILT_LEX/variants.jsonl"
  record MC_RUN "$(latest meaning-check)"
else
  echo "skipped: LLM/lexical filter reruns (GPU). Later, in the GPU queue: bash scripts/postlabel.sh --resume --with-filters"
fi

# ---------------------------------------------------------------- 5. secondary RQ1
step "5. rq1-secondary"
if ! done_var SEC; then run make rq1-secondary RUN="$V2A3"; record SEC "$(latest rq1-secondary)"; fi

# ---------------------------------------------------------------- 6. mitigation
step "6. rq1-mitigation"
M1A3=$(latest full-rq1-m1-a3); M2A3=$(latest full-rq1-m2-a3); P2A3=$(latest full-rq1-p2-a3)
if ! done_var MITA3; then
  run make rq1-mitigation STANDARD="$V2A3" M1="$M1A3" M2="$M2A3" P2="$P2A3"
  record MITA3 "$(latest rq1-mitigation)"
fi
reproduces_check "$MITA3"
if ! done_var MITREG; then
  run make rq1-mitigation STANDARD="$V2REG" M1=results/full-rq1-m1/20261018T003538Z \
      M2=results/full-rq1-m2/20261018T103959Z P2=results/full-rq1-p2/20261018T180435Z
  record MITREG "$(latest rq1-mitigation)"
fi
reproduces_check "$MITREG"
echo "note: read the 'input checks' line of both rq1-mitigation summary.md files yourself"

# ---------------------------------------------------------------- 7. tables
step "7. paper tables"
run make paper-tables RUN="$V2A3" SECONDARY="$SEC"

# ---------------------------------------------------------------- 8. RQ2 / RQ3
step "8. RQ2 runs"
done_var RQ2A3 || record RQ2A3 "$(latest full-rq2-a3)"
done_var NULLA3 || record NULLA3 "$(latest full-rq2-null-a3)"
if ! done_var RQ2REG; then run make full-rq2; record RQ2REG "$(latest full-rq2)"; fi
cache_check "$RQ2REG"
if ! done_var NULLREG; then run make full-rq2-null; record NULLREG "$(latest full-rq2-null)"; fi
cache_check "$NULLREG"
step "8a. rq2_human_gaps"
if ! done_var GAPA3; then run "$PY" scripts/rq2_human_gaps.py "$RQ2A3" --human-labels "$HL"; record GAPA3 "$(latest rq2-human-gaps)"; fi
reproduces_check "$GAPA3"
if ! done_var GAPREG; then run "$PY" scripts/rq2_human_gaps.py "$RQ2REG" --human-labels "$HL"; record GAPREG "$(latest rq2-human-gaps)"; fi
reproduces_check "$GAPREG"
step "8b. rq2_judge_selection"
if ! done_var SEL; then
  run "$PY" scripts/rq2_judge_selection.py --rq1 "$V2A3" --rq2 "$NULLA3" --human-labels "$HL"
  record SEL "$(latest rq2-judge-selection)"
fi

# ---------------------------------------------------------------- 9. a3 sensitivity
step "9. a3_sensitivity"
if ! done_var A3S; then
  run "$PY" scripts/a3_sensitivity.py \
    --pair "$V2A3" "$V2REG" --pair "$MITA3" "$MITREG" --pair "$GAPA3" "$GAPREG" \
    --count "$RQ2A3" "$RQ2REG" --count "$NULLA3" "$NULLREG" \
    --count "$M1A3" results/full-rq1-m1/20261018T003538Z \
    --count "$M2A3" results/full-rq1-m2/20261018T103959Z \
    --count "$P2A3" results/full-rq1-p2/20261018T180435Z \
    --tex paper/tables/tab_a3_sensitivity.tex
  record A3S "$(latest a3-sensitivity)"
fi
CHECK_NAME="cutoff_accounting.csv unexpected_changes all 0" check "$PY" - "$A3S/cutoff_accounting.csv" <<'EOF'
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1], newline="")))
bad = sum(1 for r in rows if r["unexpected_changes"] not in ("0", "0.0", ""))
print("rows with unexpected_changes != 0:", bad); sys.exit(1 if bad else 0)
EOF

# ---------------------------------------------------------------- 10. data quality
step "10. parse audit"
if ! done_var PARSE; then
  run make parse-audit PARSE_RUNS="$V2A3ALL $M1A3 $M2A3 $P2A3 $RQ2A3 $NULLA3" PARSE_FLAGS="--cache .cache/p01/llm.sqlite"
  record PARSE "$(latest parse-audit)"
fi
if [ "$REPRO_ON" = 1 ]; then
  step "10. make repro (Ollama must be up)"
  REPRO_DEFAULT=$("$PY" -c 'import re; t=open("Makefile").read(); print(" ".join(re.search(r"^REPRO_RUNS :=((?:.*\\\n)*.*)", t, re.M).group(1).replace("\\", " ").split()))')
  run make repro RUNS="$REPRO_DEFAULT results/parse-audit/20261020T001428Z $V2A3ALL $M1A3 $M2A3 $P2A3 $RQ2A3 $NULLA3 $V2A3 $V2REG $RQ2REG $NULLREG $PARSE $MC_RUN $SEC $MITA3 $MITREG $GAPA3 $GAPREG $SEL $A3S ${FILT_LLM:-} ${FILT_LEX:-}"
  echo "PASS: make repro"
else
  echo "skipped: make repro (reads the Ollama server). Later, between GPU jobs: bash scripts/postlabel.sh --resume --with-repro"
fi

# ---------------------------------------------------------------- values for the paper
step "fill_results"
run "$PY" scripts/fill_results.py --manifest "$MANIFEST"
echo "PASS: wrote paper/results_values.tex and paper/results_skeleton.tex (values not shown)"
echo "done. manifest: $MANIFEST"
