#!/bin/bash
# Full RQ1 judging, first pass: every rewrite judged (filter none), 4 judges, cached.
# The primary filter is chosen afterwards from the author's audit (docs/plan.md) and applied
# as a cached re-run, so no label is seen before that choice.
#
#   nohup bash scripts/launch_full_rq1.sh [WAIT_PID] > logs/launch_full_rq1.log 2>&1 &
#
# WAIT_PID: optional process to wait for first (e.g. the neural reranking job), so the GPU
# is free. caffeinate keeps the Mac awake for exactly as long as the run lasts.
set -u
cd "$(dirname "$0")/.." || exit 2
export PYTHONPATH=src:vendor IR_DATASETS_HOME=data/raw/ir_datasets
PY=.venv/bin/python
if [ -n "${1:-}" ]; then
  echo "$(date '+%F %T') waiting for pid $1"
  while kill -0 "$1" 2>/dev/null; do sleep 60; done
fi
echo "$(date '+%F %T') starting full RQ1 (filter none)"
$PY -m p01_dialect_llm_judges.cli run --config configs/default.yaml name=full-rq1-nofilter filter.kind=none \
  > logs/full_rq1_nofilter.log 2>&1 &
pid=$!
caffeinate -is -w "$pid" &
wait "$pid"
rc=$?
echo "$(date '+%F %T') full RQ1 finished, exit $rc"
exit $rc
