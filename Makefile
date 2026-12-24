# p01-dialect-llm-judges -- run every target from this folder.
#
#   make test          unit tests + offline end-to-end run (MockLLM, synthetic data)
#   make smoke         offline pipeline run -> results/smoke/<timestamp>/
#   make data          export TREC DL 2019 (judged) via ir_datasets -> data/processed/trec-dl-2019/
#   make variants      Multi-VALUE rewrites of those queries (separate conda env, see data/README.md)
#   make pilot         2 local judges x 3 varieties on 200 pairs -> results/pilot-dl19/<timestamp>/
#   make audit         stratified sample of rewrites for the author's meaning audit
#   make views         SAE + 6 variety query files (unfiltered) for the system runs -> data/processed/trec-dl-2019-2020/views/
#   make runs          RQ2 system runs for one query view, in the conda env p01-pyserini (data/runs/README.md):
#                        make runs VIEW=aave [SYSTEMS=lexical|neural|all|bm25,...] -> data/runs/<view>/<system>.run
#   make runs-eval     nDCG@10 sanity tables for data/runs (DL19/DL20 vs Pyserini's published BM25 values)
#   make full          full study, RQ1 (configs/default.yaml) -> results/full-rq1/<timestamp>/
#   make controls      standard-English controls + null perturbation (plan amendment A1; OLMo 2 paraphrases,
#                        cached) -> data/processed/trec-dl-2019-2020/controls.jsonl [CONTROLS_FLAGS=...]
#   make meaning-sheet blind meaning-check sheets for the author and a volunteer (amendment A2)
#                        -> data/processed/trec-dl-2019-2020/meaning_check/
#   make full-v2       RQ1 v2 with controls and 5 judges (configs/full_rq1_v2.yaml) -> results/full-rq1-v2/<ts>/
#                        [ARGS="human_labels=<csv>" for the confirmatory exclusion rule]
#   make smoke-v2      fresh Ollama, then 8 olmo2 + 6 gpt-oss smoke calls and the go/no-go gate (scripts/smoke_gate.py)
#                        -> results/smoke-v2-models/<ts>/; exits 1 (stops the GPU queue) on NO-GO
#   make retest        fresh Ollama, then 10% of original-query items re-judged with the cache bypassed
#                        [RUN=results/full-rq1-v2/<ts>, default: the latest] -> results/test-retest/<ts>/
#   make full-rq2-null RQ2 noise floor: full-rq2 + its SAE pool under the null-perturbed queries
#                        (configs/full_rq2_null.yaml; needs make controls) -> results/full-rq2-null/<timestamp>/
#   make meaning-score score the meaning check (amendment A2) -> results/meaning-check/<ts>/
#                        [FILTERS="--filter llm=<run>/variants.jsonl --filter lexical=<run>/variants.jsonl"]
#   make rq1-secondary secondary + exploratory RQ1 analyses (amendment 1, sec. 2 and 4) from a saved run
#                        [RUN=results/full-rq1-v2/<ts>, default: the latest; SECONDARY_FLAGS=...] -> results/rq1-secondary/<ts>/
#   make normalize     M2: normalize every query text with mistral-nemo (amendment 2) -> data/processed/trec-dl-2019-2020/normalized/
#   make full-m1       M1: informed-judge prompt, Qwen + Phi-4 (configs/full_rq1_m1.yaml) -> results/full-rq1-m1/<ts>/
#   make full-m2       M2: normalized queries, Qwen + Phi-4 (configs/full_rq1_m2.yaml; needs make normalize) -> results/full-rq1-m2/<ts>/
#   make full-p2       P2: second prompt, Qwen + Phi-4 (configs/full_rq1_p2.yaml) -> results/full-rq1-p2/<ts>/
#   make rq1-mitigation amendment 2 analyses from the v2, M1, M2 and P2 runs -> results/rq1-mitigation/<ts>/
#                        [STANDARD= M1= M2= P2= default: the latest of each; MITIGATION_HUMAN= for all rewrites]
#   make parse-audit   parse-path audit of the RQ1 judge runs (v2, M1, M2, P2), no labels -> results/parse-audit/<ts>/
#                        [PARSE_RUNS="<run dirs>"; PARSE_FLAGS="--cache .cache/p01/llm.sqlite" adds the cut-off counts]
#   make power         planning power from the pilot -> results/power-pilot/<ts>/
#   make prompts       every model prompt, verbatim, into paper/prompts/ (appendix)
#   make repro         model/serving/hardware record + paper/tables/tab_repro_models.tex
#                        [RUNS="<run dirs>", default: REPRO_RUNS, every run the record covers]
#   make pool-passages text of the pooled passages NIST never judged (for RQ2)
#   make full-rq2      full study, RQ2 + RQ3 (configs/full_rq2.yaml) -> results/full-rq2/<timestamp>/
#   make paper-tables  LaTeX tables for the manuscript from one saved run: make paper-tables RUN=results/full-rq1/<ts>
#   make paper         TOIS manuscript (paper/main.pdf)
#   make verify-refs   check every entry of paper/references.bib against its registry

ROOT := ../..
PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
MV_PYTHON ?= /opt/miniconda3/envs/p01-multivalue/bin/python
DL19 := data/processed/trec-dl-2019
DL1920 := data/processed/trec-dl-2019-2020
PILOT_DIALECTS := --dialect aave=AfricanAmericanVernacular --dialect indian=IndianDialect \
                  --dialect singapore=ColloquialSingaporeDialect
# System runs (make runs): Java 21 + Pyserini live in their own conda env.
RUNS_ENV ?= /opt/miniconda3/envs/p01-pyserini
VIEW ?= sae
QUERIES ?= $(if $(filter sae,$(VIEW)),$(DL1920)/queries.tsv,$(DL1920)/views/$(VIEW).tsv)
SYSTEMS ?= all
DEPTH ?= 100
RUNS_FLAGS ?= --skip-existing

export PYTHONPATH := src:vendor
export IR_DATASETS_HOME := data/raw/ir_datasets

.PHONY: test smoke data variants pilot audit views runs runs-eval full controls meaning-sheet full-v2 smoke-v2 \
        retest power prompts repro full-rq2-null meaning-score rq1-secondary normalize full-m1 full-m2 full-p2 \
        rq1-mitigation parse-audit full-v2-a3 full-m1-a3 full-m2-a3 full-p2-a3 full-rq2-a3 \
        full-rq2-null-a3 full-a3 paper \
        verify-refs clean

test:
	$(PYTHON) -m pytest tests -q

smoke:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/smoke.yaml

data:
	$(PYTHON) scripts/prepare_trec_dl.py msmarco-passage/trec-dl-2019/judged $(DL19)

variants:
	$(MV_PYTHON) scripts/make_variants_multivalue.py $(DL19)/queries.tsv $(DL19)/variants_multivalue.jsonl $(PILOT_DIALECTS)

pilot:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/pilot.yaml

audit:
	$(PYTHON) scripts/make_audit.py data/processed/trec-dl-2019-2020

views:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/views.yaml
	@run=$$(ls -d results/views/*/ | sort | tail -1); mkdir -p $(DL1920)/views; \
	  cp $${run}variants/*.tsv $(DL1920)/views/; echo "$${run}" > $(DL1920)/views/SOURCE.txt; \
	  echo "views from $${run} -> $(DL1920)/views/"

runs:
	JAVA_HOME=$(RUNS_ENV)/lib/jvm $(RUNS_ENV)/bin/python scripts/make_runs.py $(QUERIES) data/runs/$(VIEW) \
	  --systems $(SYSTEMS) --depth $(DEPTH) $(RUNS_FLAGS)

runs-eval:
	$(PYTHON) scripts/eval_runs.py data/runs --env $(RUNS_ENV)

full:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/default.yaml

controls:
	$(PYTHON) scripts/make_controls.py $(DL1920) $(CONTROLS_FLAGS)

meaning-sheet:
	$(PYTHON) scripts/make_meaning_sheet.py $(DL1920)

full-v2:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/full_rq1_v2.yaml $(ARGS)

smoke-v2:
	bash $(ROOT)/shared/ops/restart_ollama.sh
	$(PYTHON) scripts/smoke_v2_models.py --cache .cache/p01/llm.sqlite
	$(PYTHON) scripts/smoke_gate.py

retest:
	bash $(ROOT)/shared/ops/restart_ollama.sh
	$(PYTHON) scripts/test_retest.py $(or $(RUN),$(lastword $(sort $(wildcard results/full-rq1-v2/*))))

full-rq2-null:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/full_rq2_null.yaml

MC := $(DL1920)/meaning_check

meaning-score:
	$(PYTHON) scripts/score_meaning_check.py --labels $(MC)/human_labels.csv --key $(MC)/meaning_check_key.json \
	  $(if $(wildcard $(MC)/volunteer_labels.csv),--volunteer $(MC)/volunteer_labels.csv --volunteer-key $(MC)/volunteer_key.json) \
	  --audit $(DL1920)/audit/audit.csv --audit-key $(DL1920)/audit/audit_key.json $(FILTERS)

rq1-secondary:
	$(PYTHON) scripts/rq1_secondary.py $(or $(RUN),$(lastword $(sort $(wildcard results/full-rq1-v2/*)))) $(SECONDARY_FLAGS)

MITIGATION_HUMAN ?= $(wildcard $(MC)/human_labels.csv)

normalize:
	$(PYTHON) scripts/make_normalized.py $(DL1920) $(NORMALIZE_FLAGS)

full-m1:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/full_rq1_m1.yaml $(ARGS)

full-m2:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/full_rq1_m2.yaml $(ARGS)

full-p2:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/full_rq1_p2.yaml $(ARGS)

# Amendment 3 (docs/preregistration-amendment-3-2026-10-19.md): the six judged runs again, each with
# its registered config plus the cut-off rule. First attempts are answered from the cache; only the
# retries of rejected cut-off replies reach the GPU. Run them in the GPU queue (p01:full-a3).
A3 := judge.cutoff_rule=true
full-v2-a3:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/full_rq1_v2.yaml $(A3) name=full-rq1-v2-a3 $(ARGS)

full-m1-a3:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/full_rq1_m1.yaml $(A3) name=full-rq1-m1-a3 $(ARGS)

full-m2-a3:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/full_rq1_m2.yaml $(A3) name=full-rq1-m2-a3 $(ARGS)

full-p2-a3:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/full_rq1_p2.yaml $(A3) name=full-rq1-p2-a3 $(ARGS)

full-rq2-a3:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/full_rq2.yaml $(A3) name=full-rq2-a3 $(ARGS)

full-rq2-null-a3:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/full_rq2_null.yaml $(A3) name=full-rq2-null-a3 $(ARGS)

full-a3: full-v2-a3 full-m1-a3 full-m2-a3 full-p2-a3 full-rq2-a3 full-rq2-null-a3

revision:
	$(PYTHON) scripts/revision_2026_12.py $(if $(MANIFEST),--manifest $(MANIFEST))

rq1-mitigation:
	$(PYTHON) scripts/rq1_mitigation.py \
	  --standard $(or $(STANDARD),$(lastword $(sort $(wildcard results/full-rq1-v2/*)))) \
	  --m1 $(or $(M1),$(lastword $(sort $(wildcard results/full-rq1-m1/*)))) \
	  --m2 $(or $(M2),$(lastword $(sort $(wildcard results/full-rq1-m2/*)))) \
	  --p2 $(or $(P2),$(lastword $(sort $(wildcard results/full-rq1-p2/*)))) \
	  $(if $(MITIGATION_HUMAN),--human-labels $(MITIGATION_HUMAN)) $(MITIGATION_FLAGS)

# The judge runs the parse-path audit reads (scripts/parse_audit.py; it reports no labels).
PARSE_RUNS ?= results/full-rq1-v2/20261017T091448Z results/full-rq1-m1/20261018T003538Z \
              results/full-rq1-m2/20261018T103959Z results/full-rq1-p2/20261018T180435Z

parse-audit:
	$(PYTHON) scripts/parse_audit.py $(PARSE_RUNS) $(PARSE_FLAGS)

power:
	$(PYTHON) scripts/power_from_pilot.py results/pilot-dl19/20261014T022751Z results/views/20261014T145047Z

prompts:
	$(PYTHON) scripts/export_prompts.py configs/default.yaml paper/prompts

# Every saved run the reproducibility record covers: the runs that call a model, the power analysis
# and the parse-path audits. Its "% run:" comments in paper/tables/ put them in the release.
REPRO_RUNS := results/pilot-dl19/20261014T022751Z results/full-rq1-nofilter/20261014T181702Z \
              results/full-rq1/20261016T125015Z results/full-rq1-v2/20261017T091448Z \
              results/full-rq2/20261016T125208Z results/full-rq2-null/20261017T205121Z \
              results/test-retest/20261017T203107Z results/full-rq1-m1/20261018T003538Z \
              results/full-rq1-m2/20261018T103959Z results/full-rq1-p2/20261018T180435Z \
              results/smoke-v2-models/20261017T091427Z results/power-pilot/20261016T151604Z \
              results/parse-audit/20261019T154134Z results/parse-audit/20261020T000439Z

repro:
	$(PYTHON) scripts/repro_table.py $(or $(RUNS),$(REPRO_RUNS)) --tex paper/tables/tab_repro_models.tex

pool-passages:
	JAVA_HOME=$(RUNS_ENV)/lib/jvm $(RUNS_ENV)/bin/python scripts/export_pool_passages.py data/runs $(DL1920) --depth 10

full-rq2:
	$(PYTHON) -m p01_dialect_llm_judges.cli run --config configs/full_rq2.yaml

paper-tables:
	@test -n "$(RUN)" || { echo "usage: make paper-tables RUN=results/<name>/<timestamp> [SECONDARY=results/rq1-secondary/<timestamp>]"; exit 2; }
	$(PYTHON) scripts/paper_tables.py $(RUN) paper/tables $(if $(SECONDARY),--secondary $(SECONDARY))

paper:
	$(MAKE) -C paper

verify-refs:
	python3 $(ROOT)/mcp/acm-research/scripts/bib.py verify paper/references.bib

clean:
	rm -rf results/smoke .pytest_cache
	if [ -d paper ]; then $(MAKE) -C paper clean; fi
