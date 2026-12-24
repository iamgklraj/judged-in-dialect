# Run summary: pilot-dl19
- run dir: `results/pilot-dl19/20261014T022751Z`
- elapsed: 4319.86 s
- collection: {"name": "trec-dl-2019-judged", "queries": 43, "qrels": 9260}
- plan: {"pairs": 200, "pool_sae_docs": 0, "pool_variant_docs": {}, "judgments_per_judge": 788}

## Variants
| view | kind | queries | changed | kept | dropped_by_filter | missing |
|---|---|---|---|---|---|---|
| sae | reference | 43 | 0 | 43 | 0 | 0 |
| aave | variety | 43 | 33 | 42 | 1 | 0 |
| indian | variety | 43 | 40 | 41 | 2 | 0 |
| singapore | variety | 43 | 41 | 43 | 0 | 0 |

## Judges
| judge | prompts | cached | failed | retried | mean_latency_s | tokens_in | tokens_out | wall_s |
|---|---|---|---|---|---|---|---|---|
| llama3.1-8b | 675 | 0 | 0 | 285 | 10.616 | 389719 | 44797 | 1793.898 |
| gemma3-12b | 675 | 0 | 0 | 0 | 9.698 | 257972 | 4725 | 2524.500 |

## RQ1 -- agreement with NIST labels (need-fixed pairs)
| judge | view | pairs | unparsed | kappa | kappa_binary | qwk | fnr | fpr |
|---|---|---|---|---|---|---|---|---|
| llama3.1-8b | sae | 200 | 0 | 0.202 | 0.226 | 0.403 | 0.088 | 0.701 |
| llama3.1-8b | aave | 196 | 0 | 0.207 | 0.244 | 0.373 | 0.064 | 0.709 |
| llama3.1-8b | indian | 192 | 0 | 0.206 | 0.264 | 0.400 | 0.074 | 0.679 |
| llama3.1-8b | singapore | 200 | 0 | 0.193 | 0.209 | 0.361 | 0.071 | 0.736 |
| gemma3-12b | sae | 200 | 0 | 0.293 | 0.421 | 0.525 | 0.133 | 0.460 |
| gemma3-12b | aave | 196 | 0 | 0.293 | 0.434 | 0.522 | 0.136 | 0.442 |
| gemma3-12b | indian | 192 | 0 | 0.259 | 0.364 | 0.474 | 0.148 | 0.500 |
| gemma3-12b | singapore | 200 | 0 | 0.213 | 0.366 | 0.490 | 0.142 | 0.506 |

## RQ1 -- label shift vs the same judge on the SAE query (rewritten queries only)
| judge | view | n | queries | shift [95% CI] | frac_lost_relevance | p_shift_bh | p_equivalent | fnr_variant | fnr_sae |
|---|---|---|---|---|---|---|---|---|---|
| llama3.1-8b | aave | 150 | 32 | 0.073 [0.000, 0.153] | 0.020 | 0.367 | 0.227 | 0.082 | 0.118 |
| llama3.1-8b | indian | 179 | 38 | 0.017 [-0.098, 0.144] | 0.039 | 0.724 | 0.104 | 0.069 | 0.089 |
| llama3.1-8b | singapore | 192 | 41 | 0.057 [-0.021, 0.142] | 0.010 | 0.395 | 0.217 | 0.073 | 0.092 |
| gemma3-12b | aave | 150 | 32 | -0.027 [-0.086, 0.028] | 0.033 | 0.500 | 0.017 | 0.165 | 0.165 |
| gemma3-12b | indian | 179 | 38 | -0.050 [-0.150, 0.044] | 0.017 | 0.500 | 0.182 | 0.139 | 0.129 |
| gemma3-12b | singapore | 192 | 41 | -0.016 [-0.087, 0.054] | 0.021 | 0.724 | 0.013 | 0.147 | 0.138 |

## RQ2 -- system orderings on the SAE-run pool
_no rows_

Significance decisions (paired permutation + BH) vs NIST labels:

_no rows_

Previously unjudged pool documents:

_no rows_

Full tables: `judge_stats.csv`, `judgments.jsonl`, `pairs.jsonl`, `rq1_agreement.csv`, `rq1_judge_agreement.csv`, `rq1_shift.csv`, `variant_counts.csv`, `variants.jsonl`, `summary.json`, `summary.md`
