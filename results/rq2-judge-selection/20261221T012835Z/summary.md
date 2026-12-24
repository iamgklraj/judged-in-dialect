# RQ2 judge-selection robustness: chosen on TREC DL 2019, evaluated on TREC DL 2020

Analysis plan amendment 1, section 2: "Judges are chosen on DL 2019 and evaluated on DL 2020." The criterion is the plan's: "the two most valid judges from RQ1 (highest SAE kappa)". Implementation note: docs/amendment-1-rq2-implementation-notes-2026-10-21.md.

- RQ1 run (the choice): `results/full-rq1-v2-a3-human/20261221T012413Z`; RQ2 run (the evaluation): `results/full-rq2-null-a3/20261021T093005Z`
- years: `data/processed/trec-dl-2019-2020/manifest.json`; candidates: llama3.1-8b, gemma3-12b, phi4-14b, qwen2.5-14b; chosen: 2
- chosen on DL 2019: phi4-14b, qwen2.5-14b; on all queries of the RQ1 run: phi4-14b, qwen2.5-14b; the RQ2 run's judges (the registered choice): qwen2.5-14b, phi4-14b
- the DL 2019 choice equals the registered choice
- evaluated on DL 2020: phi4-14b, qwen2.5-14b
- gaps: on the human-validated rewrites (`data/processed/trec-dl-2019-2020/meaning_check/human_labels.csv`: changed, labelled same need by the author, and judged by the run)
- statistics: the RQ2 run's settings (10,000 resamples, 10,000 permutations, seed 0)

## The choice

| judge | items_dl19 | kappa_dl19 | kappa_binary_dl19 | rank_dl19 | chosen_dl19 | kappa_all | rank_all | chosen_all | rq2_judge | evaluated_dl20 |
|---|---|---|---|---|---|---|---|---|---|---|
| phi4-14b | 430 | 0.304 | 0.454 | 1 | True | 0.334 | 1 | True | True | True |
| qwen2.5-14b | 430 | 0.279 | 0.425 | 2 | True | 0.315 | 2 | True | True | True |
| gemma3-12b | 430 | 0.196 | 0.363 | 3 | False | 0.244 | 3 | False | False | False |
| llama3.1-8b | 430 | 0.183 | 0.251 | 4 | False | 0.186 | 4 | False | False | False |

## DL 2020: system orderings against NIST (condensed lists) and the judge's own original-query ordering

| judge | view | queries | tau_vs_nist_condensed | tau_ap_vs_nist_condensed | discordant_vs_nist_condensed | tau_vs_judge_sae |
|---|---|---|---|---|---|---|
| phi4-14b | sae | 54 | 0.786 | 0.524 | 3 | 1.000 |
| phi4-14b | aave | 53 | 0.714 | 0.388 | 4 | 0.929 |
| phi4-14b | indian | 53 | 0.786 | 0.531 | 3 | 1.000 |
| phi4-14b | singapore | 54 | 0.786 | 0.524 | 3 | 1.000 |
| phi4-14b | nigerian | 53 | 0.786 | 0.531 | 3 | 1.000 |
| phi4-14b | appalachian | 54 | 0.786 | 0.524 | 3 | 1.000 |
| phi4-14b | chicano | 54 | 0.857 | 0.571 | 2 | 0.929 |
| phi4-14b | null | 54 | 0.714 | 0.490 | 4 | 0.929 |
| qwen2.5-14b | sae | 54 | 0.714 | 0.490 | 4 | 1.000 |
| qwen2.5-14b | aave | 53 | 0.786 | 0.531 | 3 | 1.000 |
| qwen2.5-14b | indian | 53 | 0.714 | 0.483 | 4 | 0.929 |
| qwen2.5-14b | singapore | 54 | 0.786 | 0.776 | 3 | 0.929 |
| qwen2.5-14b | nigerian | 53 | 0.714 | 0.388 | 4 | 0.929 |
| qwen2.5-14b | appalachian | 54 | 0.643 | 0.442 | 5 | 0.929 |
| qwen2.5-14b | chicano | 54 | 0.643 | 0.347 | 5 | 0.929 |
| qwen2.5-14b | null | 54 | 0.714 | 0.490 | 4 | 1.000 |

## DL 2020: significance decisions against NIST

| judge | view | queries | agreement | agreement_vs_nist_condensed | missed | spurious | reversed |
|---|---|---|---|---|---|---|---|
| phi4-14b | sae | 54 | 0.893 | 0.857 | 2 | 1 | 0 |
| phi4-14b | aave | 53 | 0.893 | 0.929 | 3 | 0 | 0 |
| phi4-14b | indian | 53 | 0.929 | 0.893 | 2 | 0 | 0 |
| phi4-14b | singapore | 54 | 0.893 | 0.929 | 3 | 0 | 0 |
| phi4-14b | nigerian | 53 | 0.893 | 0.929 | 3 | 0 | 0 |
| phi4-14b | appalachian | 54 | 0.893 | 0.929 | 3 | 0 | 0 |
| phi4-14b | chicano | 54 | 0.893 | 0.857 | 2 | 1 | 0 |
| phi4-14b | null | 54 | 0.893 | 0.929 | 3 | 0 | 0 |
| qwen2.5-14b | sae | 54 | 0.929 | 0.893 | 2 | 0 | 0 |
| qwen2.5-14b | aave | 53 | 0.893 | 0.929 | 3 | 0 | 0 |
| qwen2.5-14b | indian | 53 | 0.893 | 0.929 | 3 | 0 | 0 |
| qwen2.5-14b | singapore | 54 | 0.893 | 0.929 | 3 | 0 | 0 |
| qwen2.5-14b | nigerian | 53 | 0.893 | 0.929 | 3 | 0 | 0 |
| qwen2.5-14b | appalachian | 54 | 0.893 | 0.929 | 3 | 0 | 0 |
| qwen2.5-14b | chicano | 54 | 0.929 | 0.893 | 2 | 0 | 0 |
| qwen2.5-14b | null | 54 | 0.929 | 0.893 | 2 | 0 | 0 |

## DL 2020: measured gap in nDCG@10, mean over systems

| view | judge | condition | queries | gap |
|---|---|---|---|---|
| aave | nist | qrels | 39 | 0.015 |
| aave | nist | qrels_condensed | 39 | 0.007 |
| aave | phi4-14b | judge_naive | 39 | 0.008 |
| aave | phi4-14b | judge_sae_need | 39 | 0.009 |
| aave | phi4-14b | hybrid_naive | 39 | -0.000 |
| aave | phi4-14b | hybrid_sae_need | 39 | 0.001 |
| aave | qwen2.5-14b | judge_naive | 39 | 0.068 |
| aave | qwen2.5-14b | judge_sae_need | 39 | 0.011 |
| aave | qwen2.5-14b | hybrid_naive | 39 | 0.001 |
| aave | qwen2.5-14b | hybrid_sae_need | 39 | 0.002 |
| indian | nist | qrels | 47 | 0.012 |
| indian | nist | qrels_condensed | 47 | 0.007 |
| indian | phi4-14b | judge_naive | 47 | 0.004 |
| indian | phi4-14b | judge_sae_need | 47 | 0.012 |
| indian | phi4-14b | hybrid_naive | 47 | 0.005 |
| indian | phi4-14b | hybrid_sae_need | 47 | 0.006 |
| indian | qwen2.5-14b | judge_naive | 47 | 0.042 |
| indian | qwen2.5-14b | judge_sae_need | 47 | 0.014 |
| indian | qwen2.5-14b | hybrid_naive | 47 | 0.007 |
| indian | qwen2.5-14b | hybrid_sae_need | 47 | 0.008 |
| singapore | nist | qrels | 41 | 0.025 |
| singapore | nist | qrels_condensed | 41 | 0.018 |
| singapore | phi4-14b | judge_naive | 41 | 0.021 |
| singapore | phi4-14b | judge_sae_need | 41 | 0.019 |
| singapore | phi4-14b | hybrid_naive | 41 | 0.015 |
| singapore | phi4-14b | hybrid_sae_need | 41 | 0.018 |
| singapore | qwen2.5-14b | judge_naive | 41 | 0.045 |
| singapore | qwen2.5-14b | judge_sae_need | 41 | 0.018 |
| singapore | qwen2.5-14b | hybrid_naive | 41 | 0.015 |
| singapore | qwen2.5-14b | hybrid_sae_need | 41 | 0.017 |
| nigerian | nist | qrels | 34 | 0.000 |
| nigerian | nist | qrels_condensed | 34 | -0.001 |
| nigerian | phi4-14b | judge_naive | 34 | -0.008 |
| nigerian | phi4-14b | judge_sae_need | 34 | 0.000 |
| nigerian | phi4-14b | hybrid_naive | 34 | -0.002 |
| nigerian | phi4-14b | hybrid_sae_need | 34 | -0.001 |
| nigerian | qwen2.5-14b | judge_naive | 34 | -0.002 |
| nigerian | qwen2.5-14b | judge_sae_need | 34 | 0.006 |
| nigerian | qwen2.5-14b | hybrid_naive | 34 | -0.001 |
| nigerian | qwen2.5-14b | hybrid_sae_need | 34 | -0.000 |
| appalachian | nist | qrels | 29 | 0.012 |
| appalachian | nist | qrels_condensed | 29 | 0.011 |
| appalachian | phi4-14b | judge_naive | 29 | 0.010 |
| appalachian | phi4-14b | judge_sae_need | 29 | 0.007 |
| appalachian | phi4-14b | hybrid_naive | 29 | 0.009 |
| appalachian | phi4-14b | hybrid_sae_need | 29 | 0.010 |
| appalachian | qwen2.5-14b | judge_naive | 29 | 0.098 |
| appalachian | qwen2.5-14b | judge_sae_need | 29 | 0.004 |
| appalachian | qwen2.5-14b | hybrid_naive | 29 | 0.009 |
| appalachian | qwen2.5-14b | hybrid_sae_need | 29 | 0.009 |
| chicano | nist | qrels | 11 | -0.002 |
| chicano | nist | qrels_condensed | 11 | -0.007 |
| chicano | phi4-14b | judge_naive | 11 | -0.007 |
| chicano | phi4-14b | judge_sae_need | 11 | 0.001 |
| chicano | phi4-14b | hybrid_naive | 11 | -0.007 |
| chicano | phi4-14b | hybrid_sae_need | 11 | -0.005 |
| chicano | qwen2.5-14b | judge_naive | 11 | -0.006 |
| chicano | qwen2.5-14b | judge_sae_need | 11 | 0.004 |
| chicano | qwen2.5-14b | hybrid_naive | 11 | -0.013 |
| chicano | qwen2.5-14b | hybrid_sae_need | 11 | -0.007 |

Files: `selection.csv`, `rq2_systems_dl20.csv`, `rq2_rank_correlation_dl20.csv`, `rq2_significance_dl20.csv`, `rq2_unjudged_dl20.csv`, `rq2_gaps_dl20.csv`, `rq2_gap_inflation_dl20.csv`, `queries.csv`, `summary.md`.
