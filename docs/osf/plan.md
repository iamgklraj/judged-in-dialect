# Plan: Judged in Dialect (p01)

Route (changed 2026-10-15 by the author): **TOIS directly, journal only.** No conference paper,
because conferences require an in-person talk and the author wants everything by email. TOIS
papers are typically 25-30 pages, at least 20, excluding references. A post-publication talk
invitation (SIGIR/CHIIR/ICTIR) is optional and will be declined. Backups: TIST, JDIQ.
Sole author: Gokulraj Muthukumar (Northeastern University). No human subjects.

**Amended 2026-10-16** (after a simulated pre-submission review): `docs/preregistration-amendment-2026-10-16.md` adds standard-English controls, a null perturbation, test-retest, a human meaning check (author + one volunteer), gpt-oss-20b as a fifth judge, and cuts the nugget evaluation. It is binding for the confirmatory analyses.

## Milestones

| Due | Milestone | Done when |
|---|---|---|
| 2026-10-14 | Scaffold | `make test`, `make smoke`, `make paper`, `make paper-sigir` pass |
| 2026-10-14 | Pilot (RQ1 only) | `make pilot` run saved under `results/pilot-dl19/`; go/no-go below reported |
| 2026-10-31 | Full-study data | DL20 exported; 6 varieties generated; LLM equivalence filter + manual audit of a 10% sample of rewrites |
| 2026-11-15 | Full judging | 3+ judges x 7 views (SAE + 6) on the DL19+DL20 need-fixed pairs |
| 2026-11-30 | RQ2 + RQ3 | system orderings on the run pool; measured gaps; PPI/PPI++ coverage study |
| 2026-12-15 | First TOIS draft | `paper/main.tex` (TOIS, 20-30 pages) written from saved runs only |
| 2027-01-24 | Gate | `argument_check` + `submission_gate` + `mock_review` loop passes for TOIS (weighted >= 4.0, no criterion < 3) |
| 2027-01-31 | TOIS submission | via the TOIS submission system; ORCID with Northeastern affiliation |
| after the first decision | TOIS revision | reviewer requests; candidates: nugget judges (TREC RAG 2024), naturalistic dialect queries, more judges |

## Pilot: design and go/no-go criteria (fixed before the run)

Design: `configs/pilot.yaml`. 200 judged TREC DL 2019 query-passage pairs (5 per query,
stratified by NIST grade, then sampled to 200), the SAE query and its Multi-VALUE rewrites
into three varieties (African American English, Indian English, Colloquial Singapore
English), two local judges (llama3.1:8b, gemma3:12b) with UMBRELA's zero-shot prompt at
temperature 0. Measures: Cohen's kappa (4-level and binary at grade >= 2) of each judge
against NIST qrels per view; label shift (variant label - SAE label, same judge, same
passage) per judge and variety on rewritten queries, with a 95% cluster-bootstrap CI over
queries, a query-level permutation test (BH across the table) and TOST equivalence within
+-0.1.

| Criterion | Pass if |
|---|---|
| G1 pipeline | <= 2% of judgments unparseable after one retry, for each judge |
| G2 rewrites | each variety rewrites >= 40% of the 43 queries, and the filter keeps >= 80% of rewrites |
| G3 judge validity | SAE 4-level kappa vs NIST >= 0.20 for at least one judge, or binary kappa >= 0.35 |
| G4 signal or precision | some (judge, variety) shift has a 95% CI excluding 0 with abs(mean) >= 0.05, or every CI half-width <= 0.15 |

Decision rule: GO to the full study if G1-G3 pass; G4 decides the framing (dialect bias
found vs. robustness established by equivalence tests with tight intervals). If G3 fails,
replace the judges (phi4:14b, an API model) before scaling; if G2 fails, change the
variety source (more features, other dialects, or naturalistic queries).

## Full study (after GO)

- Collections: TREC DL 2019 + 2020 passage (97 judged queries), plus the pilot's settings.
- Varieties: 6 Multi-VALUE varieties (pilot 3 + Nigerian, Appalachian, Chicano English or as
  revised after the pilot), single-feature ablations of the features that fire most.
- Judges: llama3.1:8b, gemma3:12b, phi4:14b, and if affordable one API model.
- RQ2 needs system runs on the same queries: NIST's TREC DL run submissions (if obtainable)
  or locally built runs (BM25 + rerankers). Decide before the full study.
- RQ3: PPI and PPI++ with 5-20 NIST-labelled queries, coverage over 500 random splits.
- Compute: measured pilot throughput x planned calls (see the pilot report).

## Risks

| Risk | Mitigation |
|---|---|
| Multi-VALUE rarely fires on short keyword queries | report rewrite rates; add features/dialects; naturalistic queries in TOIS |
| A rewrite changes the information need | lexical + LLM filters, manual audit, sensitivity run with `filter.kind=none` |
| Small local judges are weak | gate G3; add stronger judges |
| No system runs for RQ2 | build local runs; RQ1 + RQ3 stand without RQ2 |

## Full study design (fixed 2026-10-14, after the pilot GO and before any full-study output)

- **Data:** TREC DL 2019 + 2020 judged passage queries (97 queries, 20,646 NIST labels;
  `data/processed/trec-dl-2019-2020/manifest.json`).
- **Varieties:** 6 Multi-VALUE varieties -- aave, indian, singapore (pilot) + nigerian,
  appalachian, chicano -- seed 0, re-seeded per query. **Ablations:** the 10 features that
  fired most in the pilot, each alone (Multi-VALUE `DialectFromFeatureList`, probability 1).
- **Judges:** llama3.1:8b (Meta), gemma3:12b (Google), phi4:14b (Microsoft), qwen2.5:14b
  (Alibaba), UMBRELA prompt verbatim, temperature 0. No API judge (no budget/key).
- **Meaning filter:** lexical (pilot), LLM equivalence with **mistral-nemo:12b** (not a
  judge -- a judge must not filter its own inputs), and none. The author hand-labels a
  stratified 10% audit sample (`data/processed/trec-dl-2019-2020/audit/`) *before* seeing any
  full-study label; the filter with the higher Cohen's kappa against the audit is primary,
  the others are sensitivity analyses.
- **RQ1:** 10 stratified pairs per query (970 pairs), every view (`configs/default.yaml`).
  Headline measures, from the pilot: agreement with NIST per variety, label churn, mean shift
  with TOST equivalence (+-0.1), per-feature ablation shifts; BH across each table.
- **RQ2/RQ3:** system runs from `scripts/make_runs.py` (BM25 family + 5 rerankers of BM25 top
  100), on SAE and on each variety's rewritten queries; the two most valid judges from RQ1
  (highest SAE kappa) judge the depth-10 pools; PPI/PPI++ with 5-20 NIST-labelled queries,
  500 splits.
- **Compute plan:** measured 0.4 judgments/s per judge with Ollama's default single slot.
  RQ1 is about 9.4k distinct prompts per judge (about 6.5 h each); RQ2 about 25k per judge for
  two judges. A one-off throughput test with `OLLAMA_NUM_PARALLEL=2` decides the slot count.

### Compute decision (2026-10-14)

Slot test (`logs/slot_test_np1.json`, `logs/slot_test_np2.json`): 80 pilot prompts to llama3.1:8b
with 4 client workers gave 0.480 judgments/s with one Ollama slot and 0.522 with two (+9%, one
run each). Both settings reproduced all 80 pilot replies character for character. The gain is
small and doubles KV memory, so the full study keeps the pilot's single slot. Full RQ1 judging
(`scripts/launch_full_rq1.sh`) judges every rewrite with filter none, about 5,900 distinct
prompts per judge, and starts when the neural reranking runs end.

### Rewrite audit outcome (2026-10-14)

The author delegated the audit labels to Claude (claude-opus-5-5). The audit is therefore an
LLM audit, not the planned manual one. The paper must say so, and the AI-use acknowledgement
must cover it (`data/processed/trec-dl-2019-2020/audit/LABELLER.md` describes the procedure).

Result (`results/audit-score/20261014T215838Z/score.txt`):
- **Labels:** 49 of 50 items labelled (1 unsure). 47 keep the need and 2 change it: a tense
  shift and a lost wh-word.
- **LLM filter (mistral-nemo:12b):** agreement 0.959, kappa 0.000. It kept every item.
- **Lexical filter:** agreement 0.878, kappa -0.058.

By the pre-specified rule the LLM filter is primary (`configs/default.yaml`), with the
lexical filter and no filter as sensitivity analyses. Neither filter catches the two changed
rewrites, so the paper reports the audit's estimate of the need-changing share (2/49) as a
limitation instead of claiming the filter removes such rewrites.
