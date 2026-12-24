# Run summary: full-rq1-m2-a3
- run dir: `results/full-rq1-m2-a3/20261021T072420Z`
- elapsed: 1533.86 s
- collection: {"name": "trec-dl-2019-2020-judged-normalized", "queries": 97, "qrels": 20646}
- plan: {"pairs": 970, "pool_sae_docs": 0, "pool_variant_docs": {}, "judgments_per_judge": 10680}

## Variants
| view | kind | queries | changed | kept | dropped_by_filter | missing |
|---|---|---|---|---|---|---|
| sae | reference | 97 | 0 | 97 | 0 | 0 |
| aave | variety | 97 | 55 | 97 | 0 | 0 |
| indian | variety | 97 | 64 | 97 | 0 | 0 |
| singapore | variety | 97 | 64 | 97 | 0 | 0 |
| nigerian | variety | 97 | 43 | 97 | 0 | 0 |
| appalachian | variety | 97 | 39 | 97 | 0 | 0 |
| chicano | variety | 97 | 10 | 97 | 0 | 0 |
| ctrl:aave | control | 97 | 65 | 73 | 0 | 24 |
| ctrl:indian | control | 97 | 80 | 90 | 0 | 7 |
| ctrl:singapore | control | 97 | 81 | 89 | 0 | 8 |
| ctrl:nigerian | control | 97 | 57 | 64 | 0 | 33 |
| ctrl:appalachian | control | 97 | 50 | 57 | 0 | 40 |
| ctrl:chicano | control | 97 | 14 | 16 | 0 | 81 |

## Judges
| judge | prompts | cached | failed | retried | mean_latency_s | tokens_in | tokens_out | wall_s |
|---|---|---|---|---|---|---|---|---|
| phi4-14b | 4380 | 3698 | 0 | 4380 | 8.919 | 3666676 | 316440 | 1525.283 |
| qwen2.5-14b | 4380 | 4380 | 0 | 0 | nan | 1700666 | 30759 | 0.338 |

## RQ1 -- agreement with NIST labels (need-fixed pairs)
| judge | view | pairs | unparsed | kappa | kappa_binary | qwk | fnr | fpr |
|---|---|---|---|---|---|---|---|---|
| phi4-14b | sae | 970 | 0 | 0.345 | 0.505 | 0.609 | 0.171 | 0.327 |
| phi4-14b | aave | 970 | 0 | 0.311 | 0.488 | 0.587 | 0.177 | 0.338 |
| phi4-14b | indian | 970 | 0 | 0.330 | 0.532 | 0.611 | 0.154 | 0.318 |
| phi4-14b | singapore | 970 | 0 | 0.325 | 0.492 | 0.584 | 0.171 | 0.340 |
| phi4-14b | nigerian | 970 | 0 | 0.335 | 0.507 | 0.602 | 0.175 | 0.320 |
| phi4-14b | appalachian | 970 | 0 | 0.322 | 0.489 | 0.589 | 0.181 | 0.333 |
| phi4-14b | chicano | 970 | 0 | 0.339 | 0.507 | 0.607 | 0.169 | 0.327 |
| phi4-14b | ctrl:aave | 730 | 0 | 0.298 | 0.486 | 0.582 | 0.197 | 0.320 |
| phi4-14b | ctrl:indian | 900 | 0 | 0.312 | 0.502 | 0.587 | 0.206 | 0.294 |
| phi4-14b | ctrl:singapore | 890 | 0 | 0.313 | 0.506 | 0.594 | 0.174 | 0.323 |
| phi4-14b | ctrl:nigerian | 640 | 0 | 0.301 | 0.486 | 0.587 | 0.194 | 0.323 |
| phi4-14b | ctrl:appalachian | 570 | 0 | 0.322 | 0.518 | 0.598 | 0.182 | 0.303 |
| phi4-14b | ctrl:chicano | 160 | 0 | 0.305 | 0.605 | 0.647 | 0.071 | 0.333 |
| qwen2.5-14b | sae | 970 | 0 | 0.318 | 0.487 | 0.587 | 0.226 | 0.288 |
| qwen2.5-14b | aave | 970 | 0 | 0.295 | 0.483 | 0.568 | 0.230 | 0.288 |
| qwen2.5-14b | indian | 970 | 0 | 0.315 | 0.480 | 0.571 | 0.230 | 0.290 |
| qwen2.5-14b | singapore | 970 | 0 | 0.292 | 0.456 | 0.551 | 0.244 | 0.301 |
| qwen2.5-14b | nigerian | 970 | 0 | 0.317 | 0.485 | 0.577 | 0.232 | 0.284 |
| qwen2.5-14b | appalachian | 970 | 0 | 0.306 | 0.479 | 0.572 | 0.236 | 0.286 |
| qwen2.5-14b | chicano | 970 | 0 | 0.320 | 0.487 | 0.587 | 0.226 | 0.288 |
| qwen2.5-14b | ctrl:aave | 730 | 0 | 0.320 | 0.486 | 0.600 | 0.238 | 0.276 |
| qwen2.5-14b | ctrl:indian | 900 | 0 | 0.309 | 0.472 | 0.578 | 0.252 | 0.276 |
| qwen2.5-14b | ctrl:singapore | 890 | 0 | 0.287 | 0.475 | 0.591 | 0.238 | 0.288 |
| qwen2.5-14b | ctrl:nigerian | 640 | 0 | 0.285 | 0.465 | 0.586 | 0.229 | 0.307 |
| qwen2.5-14b | ctrl:appalachian | 570 | 0 | 0.322 | 0.477 | 0.598 | 0.228 | 0.296 |
| qwen2.5-14b | ctrl:chicano | 160 | 0 | 0.282 | 0.542 | 0.621 | 0.118 | 0.347 |

## RQ1 -- label shift vs the same judge on the SAE query (rewritten queries only)
| judge | view | n | queries | shift [95% CI] | frac_lost_relevance | p_shift_bh | p_equivalent | fnr_variant | fnr_sae |
|---|---|---|---|---|---|---|---|---|---|
| phi4-14b | aave | 550 | 55 | 0.004 [-0.076, 0.085] | 0.031 | 0.964 | 0.012 | 0.209 | 0.199 |
| phi4-14b | indian | 640 | 64 | -0.003 [-0.058, 0.061] | 0.034 | 0.964 | 0.001 | 0.165 | 0.191 |
| phi4-14b | singapore | 640 | 64 | -0.019 [-0.109, 0.061] | 0.042 | 0.964 | 0.036 | 0.207 | 0.207 |
| phi4-14b | nigerian | 430 | 43 | -0.023 [-0.100, 0.058] | 0.056 | 0.964 | 0.032 | 0.205 | 0.197 |
| phi4-14b | appalachian | 390 | 39 | -0.031 [-0.095, 0.023] | 0.033 | 0.964 | 0.015 | 0.156 | 0.132 |
| phi4-14b | chicano | 100 | 10 | 0.020 [-0.040, 0.100] | 0.000 | 0.964 | 0.035 | 0.111 | 0.130 |
| phi4-14b | ctrl:aave | 650 | 65 | -0.009 [-0.068, 0.062] | 0.035 | 0.985 | 0.004 | 0.209 | 0.201 |
| phi4-14b | ctrl:indian | 800 | 80 | -0.098 [-0.168, -0.035] | 0.068 | 0.037 | 0.471 | 0.215 | 0.170 |
| phi4-14b | ctrl:singapore | 810 | 81 | -0.012 [-0.069, 0.049] | 0.041 | 0.985 | 0.003 | 0.185 | 0.192 |
| phi4-14b | ctrl:nigerian | 570 | 57 | -0.040 [-0.111, 0.039] | 0.058 | 0.985 | 0.064 | 0.211 | 0.188 |
| phi4-14b | ctrl:appalachian | 500 | 50 | -0.064 [-0.110, -0.022] | 0.050 | 0.049 | 0.061 | 0.190 | 0.164 |
| phi4-14b | ctrl:chicano | 140 | 14 | -0.014 [-0.079, 0.064] | 0.029 | 0.985 | 0.023 | 0.082 | 0.096 |
| qwen2.5-14b | aave | 550 | 55 | -0.005 [-0.093, 0.082] | 0.045 | 0.964 | 0.019 | 0.259 | 0.253 |
| qwen2.5-14b | indian | 640 | 64 | -0.006 [-0.069, 0.062] | 0.042 | 0.964 | 0.004 | 0.250 | 0.244 |
| qwen2.5-14b | singapore | 640 | 64 | -0.013 [-0.102, 0.075] | 0.053 | 0.964 | 0.029 | 0.288 | 0.262 |
| qwen2.5-14b | nigerian | 430 | 43 | -0.005 [-0.098, 0.079] | 0.060 | 0.964 | 0.020 | 0.266 | 0.253 |
| qwen2.5-14b | appalachian | 390 | 39 | -0.021 [-0.082, 0.038] | 0.044 | 0.964 | 0.006 | 0.226 | 0.203 |
| qwen2.5-14b | chicano | 100 | 10 | 0.040 [-0.100, 0.200] | 0.030 | 0.964 | 0.241 | 0.222 | 0.222 |
| qwen2.5-14b | ctrl:aave | 650 | 65 | -0.009 [-0.063, 0.046] | 0.034 | 0.985 | 0.001 | 0.244 | 0.238 |
| qwen2.5-14b | ctrl:indian | 800 | 80 | -0.052 [-0.131, 0.014] | 0.054 | 0.737 | 0.103 | 0.259 | 0.231 |
| qwen2.5-14b | ctrl:singapore | 810 | 81 | -0.002 [-0.048, 0.046] | 0.042 | 0.985 | 0.000 | 0.249 | 0.237 |
| qwen2.5-14b | ctrl:nigerian | 570 | 57 | -0.025 [-0.082, 0.035] | 0.046 | 0.985 | 0.009 | 0.248 | 0.221 |
| qwen2.5-14b | ctrl:appalachian | 500 | 50 | -0.016 [-0.068, 0.038] | 0.030 | 0.985 | 0.001 | 0.243 | 0.246 |
| qwen2.5-14b | ctrl:chicano | 140 | 14 | 0.014 [-0.057, 0.121] | 0.007 | 0.985 | 0.048 | 0.137 | 0.164 |

## RQ1 -- label shift beyond plain rewording (variety vs matched standard-English control)
| judge | variety | family | queries | items | DiD [95% CI] | p | p_bh | p_tost | 90% CI | mde | equivalent |
|---|---|---|---|---|---|---|---|---|---|---|---|
| phi4-14b | aave | confirmatory | 48 | 480 | 0.010 [-0.042, 0.060] | 0.758 | 1.000 | 0.001 | [-0.035, 0.056] | 0.076 | True |
| phi4-14b | indian | confirmatory | 57 | 570 | 0.109 [0.012, 0.218] | 0.047 | 0.469 | 0.566 | [0.020, 0.197] | 0.148 | False |
| phi4-14b | singapore | confirmatory | 58 | 580 | 0.016 [-0.076, 0.097] | 0.768 | 1.000 | 0.033 | [-0.060, 0.091] | 0.127 | False |
| phi4-14b | nigerian | confirmatory | 39 | 390 | 0.008 [-0.090, 0.108] | 0.920 | 1.000 | 0.039 | [-0.078, 0.094] | 0.143 | False |
| phi4-14b | appalachian | confirmatory | 36 | 360 | 0.025 [-0.061, 0.106] | 0.599 | 1.000 | 0.044 | [-0.047, 0.097] | 0.119 | False |
| phi4-14b | chicano | descriptive | 10 | 100 | 0.030 [-0.050, 0.110] | 0.641 | nan | 0.066 | [-0.048, 0.108] | 0.118 | False |
| qwen2.5-14b | aave | confirmatory | 48 | 480 | 0.000 [-0.062, 0.065] | 1.000 | 1.000 | 0.002 | [-0.055, 0.055] | 0.091 | True |
| qwen2.5-14b | indian | confirmatory | 57 | 570 | 0.077 [-0.028, 0.198] | 0.212 | 1.000 | 0.347 | [-0.019, 0.174] | 0.162 | False |
| qwen2.5-14b | singapore | confirmatory | 58 | 580 | 0.010 [-0.084, 0.097] | 0.860 | 1.000 | 0.029 | [-0.067, 0.088] | 0.130 | False |
| qwen2.5-14b | nigerian | confirmatory | 39 | 390 | 0.003 [-0.082, 0.087] | 1.000 | 1.000 | 0.017 | [-0.072, 0.077] | 0.124 | False |
| qwen2.5-14b | appalachian | confirmatory | 36 | 360 | 0.006 [-0.067, 0.081] | 0.943 | 1.000 | 0.009 | [-0.059, 0.070] | 0.106 | False |
| qwen2.5-14b | chicano | descriptive | 10 | 100 | -0.010 [-0.120, 0.090] | 1.000 | nan | 0.073 | [-0.114, 0.094] | 0.159 | False |

## RQ2 -- system orderings on the SAE-run pool
_no rows_

Significance decisions (paired permutation + BH) vs NIST labels:

_no rows_

Previously unjudged pool documents:

_no rows_

Full tables: `judge_stats.csv`, `judgments.jsonl`, `pairs.jsonl`, `parse_paths.csv`, `rq1_agreement.csv`, `rq1_did.csv`, `rq1_did_bounds.csv`, `rq1_judge_agreement.csv`, `rq1_shift.csv`, `variant_counts.csv`, `variants.jsonl`, `summary.json`, `summary.md`
