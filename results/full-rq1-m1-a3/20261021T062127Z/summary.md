# Run summary: full-rq1-m1-a3
- run dir: `results/full-rq1-m1-a3/20261021T062127Z`
- elapsed: 3771.24 s
- collection: {"name": "trec-dl-2019-2020-judged", "queries": 97, "qrels": 20646}
- plan: {"pairs": 970, "pool_sae_docs": 0, "pool_variant_docs": {}, "judgments_per_judge": 10680}

## Variants
| view | kind | queries | changed | kept | dropped_by_filter | missing |
|---|---|---|---|---|---|---|
| sae | reference | 97 | 0 | 97 | 0 | 0 |
| aave | variety | 97 | 73 | 97 | 0 | 0 |
| indian | variety | 97 | 90 | 97 | 0 | 0 |
| singapore | variety | 97 | 90 | 97 | 0 | 0 |
| nigerian | variety | 97 | 64 | 97 | 0 | 0 |
| appalachian | variety | 97 | 57 | 97 | 0 | 0 |
| chicano | variety | 97 | 16 | 97 | 0 | 0 |
| ctrl:aave | control | 97 | 73 | 73 | 0 | 24 |
| ctrl:indian | control | 97 | 90 | 90 | 0 | 7 |
| ctrl:singapore | control | 97 | 89 | 89 | 0 | 8 |
| ctrl:nigerian | control | 97 | 64 | 64 | 0 | 33 |
| ctrl:appalachian | control | 97 | 57 | 57 | 0 | 40 |
| ctrl:chicano | control | 97 | 16 | 16 | 0 | 81 |

## Judges
| judge | prompts | cached | failed | retried | mean_latency_s | tokens_in | tokens_out | wall_s |
|---|---|---|---|---|---|---|---|---|
| phi4-14b | 5980 | 4318 | 0 | 5980 | 9.040 | 5560766 | 438080 | 3760.273 |
| qwen2.5-14b | 5980 | 5980 | 0 | 0 | nan | 2600160 | 41871 | 0.491 |

## RQ1 -- agreement with NIST labels (need-fixed pairs)
| judge | view | pairs | unparsed | kappa | kappa_binary | qwk | fnr | fpr |
|---|---|---|---|---|---|---|---|---|
| phi4-14b | sae | 970 | 0 | 0.329 | 0.505 | 0.620 | 0.132 | 0.368 |
| phi4-14b | aave | 970 | 0 | 0.314 | 0.513 | 0.620 | 0.124 | 0.368 |
| phi4-14b | indian | 970 | 0 | 0.324 | 0.503 | 0.619 | 0.124 | 0.379 |
| phi4-14b | singapore | 970 | 0 | 0.304 | 0.482 | 0.597 | 0.142 | 0.381 |
| phi4-14b | nigerian | 970 | 0 | 0.311 | 0.487 | 0.610 | 0.142 | 0.377 |
| phi4-14b | appalachian | 970 | 0 | 0.324 | 0.500 | 0.621 | 0.146 | 0.359 |
| phi4-14b | chicano | 970 | 0 | 0.336 | 0.507 | 0.622 | 0.128 | 0.370 |
| phi4-14b | ctrl:aave | 730 | 0 | 0.331 | 0.513 | 0.600 | 0.179 | 0.311 |
| phi4-14b | ctrl:indian | 900 | 0 | 0.334 | 0.498 | 0.606 | 0.186 | 0.318 |
| phi4-14b | ctrl:singapore | 890 | 0 | 0.322 | 0.506 | 0.607 | 0.174 | 0.323 |
| phi4-14b | ctrl:nigerian | 640 | 0 | 0.319 | 0.494 | 0.601 | 0.176 | 0.333 |
| phi4-14b | ctrl:appalachian | 570 | 0 | 0.345 | 0.506 | 0.622 | 0.162 | 0.337 |
| phi4-14b | ctrl:chicano | 160 | 0 | 0.300 | 0.555 | 0.630 | 0.106 | 0.347 |
| qwen2.5-14b | sae | 970 | 0 | 0.307 | 0.484 | 0.594 | 0.171 | 0.348 |
| qwen2.5-14b | aave | 970 | 0 | 0.283 | 0.486 | 0.584 | 0.179 | 0.338 |
| qwen2.5-14b | indian | 970 | 0 | 0.297 | 0.505 | 0.587 | 0.175 | 0.323 |
| qwen2.5-14b | singapore | 970 | 0 | 0.273 | 0.468 | 0.579 | 0.195 | 0.340 |
| qwen2.5-14b | nigerian | 970 | 0 | 0.295 | 0.466 | 0.590 | 0.201 | 0.335 |
| qwen2.5-14b | appalachian | 970 | 0 | 0.273 | 0.464 | 0.565 | 0.209 | 0.329 |
| qwen2.5-14b | chicano | 970 | 0 | 0.311 | 0.484 | 0.593 | 0.173 | 0.346 |
| qwen2.5-14b | ctrl:aave | 730 | 0 | 0.304 | 0.490 | 0.578 | 0.210 | 0.302 |
| qwen2.5-14b | ctrl:indian | 900 | 0 | 0.305 | 0.482 | 0.584 | 0.216 | 0.304 |
| qwen2.5-14b | ctrl:singapore | 890 | 0 | 0.279 | 0.464 | 0.569 | 0.217 | 0.321 |
| qwen2.5-14b | ctrl:nigerian | 640 | 0 | 0.285 | 0.476 | 0.582 | 0.200 | 0.327 |
| qwen2.5-14b | ctrl:appalachian | 570 | 0 | 0.331 | 0.478 | 0.604 | 0.188 | 0.337 |
| qwen2.5-14b | ctrl:chicano | 160 | 0 | 0.255 | 0.542 | 0.617 | 0.106 | 0.360 |

## RQ1 -- label shift vs the same judge on the SAE query (rewritten queries only)
| judge | view | n | queries | shift [95% CI] | frac_lost_relevance | p_shift_bh | p_equivalent | fnr_variant | fnr_sae |
|---|---|---|---|---|---|---|---|---|---|
| phi4-14b | aave | 730 | 73 | 0.018 [-0.018, 0.055] | 0.025 | 0.496 | 0.000 | 0.142 | 0.153 |
| phi4-14b | indian | 900 | 90 | 0.024 [-0.008, 0.057] | 0.020 | 0.362 | 0.000 | 0.121 | 0.129 |
| phi4-14b | singapore | 900 | 90 | 0.000 [-0.041, 0.040] | 0.034 | 1.000 | 0.000 | 0.150 | 0.140 |
| phi4-14b | nigerian | 640 | 64 | -0.005 [-0.053, 0.044] | 0.031 | 0.989 | 0.000 | 0.153 | 0.138 |
| phi4-14b | appalachian | 570 | 57 | -0.025 [-0.074, 0.021] | 0.040 | 0.496 | 0.001 | 0.155 | 0.132 |
| phi4-14b | chicano | 160 | 16 | 0.031 [0.000, 0.062] | 0.000 | 0.362 | 0.001 | 0.094 | 0.118 |
| phi4-14b | ctrl:aave | 730 | 73 | -0.064 [-0.127, -0.011] | 0.051 | 0.047 | 0.121 | 0.179 | 0.153 |
| phi4-14b | ctrl:indian | 900 | 90 | -0.098 [-0.164, -0.041] | 0.071 | 0.010 | 0.473 | 0.186 | 0.129 |
| phi4-14b | ctrl:singapore | 890 | 89 | -0.060 [-0.117, -0.010] | 0.054 | 0.047 | 0.069 | 0.174 | 0.142 |
| phi4-14b | ctrl:nigerian | 640 | 64 | -0.052 [-0.097, -0.009] | 0.045 | 0.047 | 0.018 | 0.176 | 0.138 |
| phi4-14b | ctrl:appalachian | 570 | 57 | -0.054 [-0.111, -0.005] | 0.049 | 0.065 | 0.050 | 0.162 | 0.132 |
| phi4-14b | ctrl:chicano | 160 | 16 | -0.050 [-0.131, 0.031] | 0.037 | 0.321 | 0.131 | 0.106 | 0.118 |
| qwen2.5-14b | aave | 730 | 73 | -0.059 [-0.107, -0.011] | 0.041 | 0.132 | 0.051 | 0.187 | 0.176 |
| qwen2.5-14b | indian | 900 | 90 | -0.046 [-0.093, 0.004] | 0.049 | 0.259 | 0.018 | 0.172 | 0.167 |
| qwen2.5-14b | singapore | 900 | 90 | -0.051 [-0.107, 0.007] | 0.059 | 0.259 | 0.046 | 0.193 | 0.167 |
| qwen2.5-14b | nigerian | 640 | 64 | -0.041 [-0.103, 0.022] | 0.062 | 0.389 | 0.034 | 0.191 | 0.147 |
| qwen2.5-14b | appalachian | 570 | 57 | -0.149 [-0.207, -0.095] | 0.070 | 0.001 | 0.949 | 0.228 | 0.165 |
| qwen2.5-14b | chicano | 160 | 16 | -0.025 [-0.069, 0.019] | 0.019 | 0.517 | 0.003 | 0.118 | 0.106 |
| qwen2.5-14b | ctrl:aave | 730 | 73 | -0.070 [-0.122, -0.025] | 0.044 | 0.012 | 0.123 | 0.210 | 0.176 |
| qwen2.5-14b | ctrl:indian | 900 | 90 | -0.083 [-0.148, -0.030] | 0.063 | 0.012 | 0.292 | 0.216 | 0.167 |
| qwen2.5-14b | ctrl:singapore | 890 | 89 | -0.073 [-0.122, -0.027] | 0.057 | 0.012 | 0.134 | 0.217 | 0.170 |
| qwen2.5-14b | ctrl:nigerian | 640 | 64 | -0.058 [-0.103, -0.014] | 0.056 | 0.038 | 0.035 | 0.200 | 0.147 |
| qwen2.5-14b | ctrl:appalachian | 570 | 57 | -0.051 [-0.098, -0.005] | 0.040 | 0.055 | 0.022 | 0.188 | 0.165 |
| qwen2.5-14b | ctrl:chicano | 160 | 16 | -0.050 [-0.106, 0.006] | 0.025 | 0.175 | 0.052 | 0.106 | 0.106 |

## RQ1 -- label shift beyond plain rewording (variety vs matched standard-English control)
| judge | variety | family | queries | items | DiD [95% CI] | p | p_bh | p_tost | 90% CI | mde | equivalent |
|---|---|---|---|---|---|---|---|---|---|---|---|
| phi4-14b | aave | confirmatory | 73 | 730 | 0.082 [0.026, 0.149] | 0.005 | 0.017 | 0.288 | [0.029, 0.135] | 0.089 | False |
| phi4-14b | indian | confirmatory | 90 | 900 | 0.122 [0.059, 0.197] | 0.000 | 0.004 | 0.733 | [0.063, 0.181] | 0.100 | False |
| phi4-14b | singapore | confirmatory | 89 | 890 | 0.064 [0.012, 0.118] | 0.020 | 0.051 | 0.096 | [0.019, 0.109] | 0.077 | False |
| phi4-14b | nigerian | confirmatory | 64 | 640 | 0.047 [-0.014, 0.106] | 0.144 | 0.289 | 0.045 | [-0.005, 0.098] | 0.086 | True |
| phi4-14b | appalachian | confirmatory | 57 | 570 | 0.030 [-0.035, 0.100] | 0.434 | 0.594 | 0.026 | [-0.029, 0.089] | 0.099 | True |
| phi4-14b | chicano | descriptive | 16 | 160 | 0.081 [0.006, 0.156] | 0.086 | nan | 0.323 | [0.011, 0.151] | 0.112 | False |
| qwen2.5-14b | aave | confirmatory | 73 | 730 | 0.011 [-0.048, 0.071] | 0.764 | 0.764 | 0.003 | [-0.041, 0.063] | 0.087 | True |
| qwen2.5-14b | indian | confirmatory | 90 | 900 | 0.038 [-0.027, 0.113] | 0.325 | 0.541 | 0.044 | [-0.022, 0.098] | 0.101 | False |
| qwen2.5-14b | singapore | confirmatory | 89 | 890 | 0.025 [-0.037, 0.089] | 0.475 | 0.594 | 0.011 | [-0.029, 0.078] | 0.090 | True |
| qwen2.5-14b | nigerian | confirmatory | 64 | 640 | 0.017 [-0.044, 0.084] | 0.651 | 0.723 | 0.008 | [-0.039, 0.073] | 0.094 | True |
| qwen2.5-14b | appalachian | confirmatory | 57 | 570 | -0.098 [-0.156, -0.039] | 0.002 | 0.012 | 0.477 | [-0.149, -0.047] | 0.086 | False |
| qwen2.5-14b | chicano | descriptive | 16 | 160 | 0.025 [-0.038, 0.081] | 0.586 | nan | 0.020 | [-0.034, 0.084] | 0.094 | True |

## RQ2 -- system orderings on the SAE-run pool
_no rows_

Significance decisions (paired permutation + BH) vs NIST labels:

_no rows_

Previously unjudged pool documents:

_no rows_

Full tables: `judge_stats.csv`, `judgments.jsonl`, `pairs.jsonl`, `parse_paths.csv`, `rq1_agreement.csv`, `rq1_did.csv`, `rq1_did_bounds.csv`, `rq1_judge_agreement.csv`, `rq1_shift.csv`, `variant_counts.csv`, `variants.jsonl`, `summary.json`, `summary.md`
