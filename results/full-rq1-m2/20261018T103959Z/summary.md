# Run summary: full-rq1-m2
- run dir: `results/full-rq1-m2/20261018T103959Z`
- elapsed: 26674.52 s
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
| phi4-14b | 4380 | 0 | 0 | 3698 | 18.378 | 3342100 | 309015 | 20125.187 |
| qwen2.5-14b | 4380 | 0 | 0 | 0 | 5.970 | 1700666 | 30759 | 6539.814 |

## RQ1 -- agreement with NIST labels (need-fixed pairs)
| judge | view | pairs | unparsed | kappa | kappa_binary | qwk | fnr | fpr |
|---|---|---|---|---|---|---|---|---|
| phi4-14b | sae | 970 | 0 | 0.316 | 0.471 | 0.578 | 0.246 | 0.284 |
| phi4-14b | aave | 970 | 0 | 0.283 | 0.466 | 0.567 | 0.244 | 0.290 |
| phi4-14b | indian | 970 | 0 | 0.292 | 0.489 | 0.593 | 0.236 | 0.275 |
| phi4-14b | singapore | 970 | 0 | 0.298 | 0.442 | 0.555 | 0.295 | 0.262 |
| phi4-14b | nigerian | 970 | 0 | 0.299 | 0.474 | 0.571 | 0.262 | 0.264 |
| phi4-14b | appalachian | 970 | 0 | 0.298 | 0.451 | 0.566 | 0.268 | 0.281 |
| phi4-14b | chicano | 970 | 0 | 0.308 | 0.471 | 0.571 | 0.250 | 0.279 |
| phi4-14b | ctrl:aave | 730 | 0 | 0.284 | 0.465 | 0.570 | 0.272 | 0.262 |
| phi4-14b | ctrl:indian | 900 | 0 | 0.284 | 0.467 | 0.565 | 0.275 | 0.257 |
| phi4-14b | ctrl:singapore | 890 | 0 | 0.286 | 0.477 | 0.569 | 0.238 | 0.285 |
| phi4-14b | ctrl:nigerian | 640 | 0 | 0.287 | 0.476 | 0.579 | 0.244 | 0.280 |
| phi4-14b | ctrl:appalachian | 570 | 0 | 0.280 | 0.480 | 0.561 | 0.267 | 0.251 |
| phi4-14b | ctrl:chicano | 160 | 0 | 0.289 | 0.608 | 0.633 | 0.118 | 0.280 |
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
| phi4-14b | aave | 550 | 55 | 0.004 [-0.078, 0.089] | 0.056 | 0.966 | 0.013 | 0.259 | 0.263 |
| phi4-14b | indian | 640 | 64 | -0.017 [-0.075, 0.050] | 0.069 | 0.966 | 0.007 | 0.238 | 0.253 |
| phi4-14b | singapore | 640 | 64 | -0.089 [-0.181, -0.003] | 0.116 | 0.497 | 0.407 | 0.340 | 0.268 |
| phi4-14b | nigerian | 430 | 43 | -0.063 [-0.140, 0.021] | 0.100 | 0.614 | 0.186 | 0.275 | 0.240 |
| phi4-14b | appalachian | 390 | 39 | -0.059 [-0.121, 0.003] | 0.087 | 0.497 | 0.101 | 0.278 | 0.226 |
| phi4-14b | chicano | 100 | 10 | -0.080 [-0.220, 0.040] | 0.080 | 0.966 | 0.393 | 0.222 | 0.185 |
| phi4-14b | ctrl:aave | 650 | 65 | -0.052 [-0.112, 0.020] | 0.074 | 0.388 | 0.082 | 0.279 | 0.262 |
| phi4-14b | ctrl:indian | 800 | 80 | -0.094 [-0.152, -0.036] | 0.087 | 0.023 | 0.417 | 0.283 | 0.241 |
| phi4-14b | ctrl:singapore | 810 | 81 | -0.012 [-0.070, 0.051] | 0.070 | 0.948 | 0.003 | 0.242 | 0.254 |
| phi4-14b | ctrl:nigerian | 570 | 57 | -0.065 [-0.132, 0.014] | 0.082 | 0.374 | 0.175 | 0.257 | 0.231 |
| phi4-14b | ctrl:appalachian | 500 | 50 | -0.070 [-0.122, -0.024] | 0.072 | 0.056 | 0.119 | 0.272 | 0.254 |
| phi4-14b | ctrl:chicano | 140 | 14 | -0.050 [-0.107, 0.007] | 0.071 | 0.388 | 0.065 | 0.137 | 0.178 |
| qwen2.5-14b | aave | 550 | 55 | -0.005 [-0.093, 0.082] | 0.045 | 0.966 | 0.019 | 0.259 | 0.253 |
| qwen2.5-14b | indian | 640 | 64 | -0.006 [-0.069, 0.062] | 0.042 | 0.966 | 0.004 | 0.250 | 0.244 |
| qwen2.5-14b | singapore | 640 | 64 | -0.013 [-0.102, 0.075] | 0.053 | 0.966 | 0.029 | 0.288 | 0.262 |
| qwen2.5-14b | nigerian | 430 | 43 | -0.005 [-0.098, 0.079] | 0.060 | 0.966 | 0.020 | 0.266 | 0.253 |
| qwen2.5-14b | appalachian | 390 | 39 | -0.021 [-0.082, 0.038] | 0.044 | 0.966 | 0.006 | 0.226 | 0.203 |
| qwen2.5-14b | chicano | 100 | 10 | 0.040 [-0.100, 0.200] | 0.030 | 0.966 | 0.241 | 0.222 | 0.222 |
| qwen2.5-14b | ctrl:aave | 650 | 65 | -0.009 [-0.063, 0.046] | 0.034 | 0.948 | 0.001 | 0.244 | 0.238 |
| qwen2.5-14b | ctrl:indian | 800 | 80 | -0.052 [-0.131, 0.014] | 0.054 | 0.388 | 0.103 | 0.259 | 0.231 |
| qwen2.5-14b | ctrl:singapore | 810 | 81 | -0.002 [-0.048, 0.046] | 0.042 | 0.985 | 0.000 | 0.249 | 0.237 |
| qwen2.5-14b | ctrl:nigerian | 570 | 57 | -0.025 [-0.082, 0.035] | 0.046 | 0.816 | 0.009 | 0.248 | 0.221 |
| qwen2.5-14b | ctrl:appalachian | 500 | 50 | -0.016 [-0.068, 0.038] | 0.030 | 0.916 | 0.001 | 0.243 | 0.246 |
| qwen2.5-14b | ctrl:chicano | 140 | 14 | 0.014 [-0.057, 0.121] | 0.007 | 0.985 | 0.048 | 0.137 | 0.164 |

## RQ1 -- label shift beyond plain rewording (variety vs matched standard-English control)
| judge | variety | family | queries | items | DiD [95% CI] | p | p_bh | p_tost | 90% CI | mde | equivalent |
|---|---|---|---|---|---|---|---|---|---|---|---|
| phi4-14b | aave | confirmatory | 48 | 480 | 0.054 [-0.013, 0.123] | 0.140 | 0.581 | 0.099 | [-0.005, 0.113] | 0.098 | False |
| phi4-14b | indian | confirmatory | 57 | 570 | 0.065 [-0.019, 0.154] | 0.170 | 0.581 | 0.220 | [-0.010, 0.140] | 0.126 | False |
| phi4-14b | singapore | confirmatory | 58 | 580 | -0.064 [-0.167, 0.029] | 0.232 | 0.581 | 0.238 | [-0.148, 0.021] | 0.142 | False |
| phi4-14b | nigerian | confirmatory | 39 | 390 | -0.026 [-0.113, 0.064] | 0.603 | 1.000 | 0.053 | [-0.101, 0.050] | 0.126 | False |
| phi4-14b | appalachian | confirmatory | 36 | 360 | -0.003 [-0.094, 0.092] | 1.000 | 1.000 | 0.025 | [-0.084, 0.078] | 0.134 | False |
| phi4-14b | chicano | descriptive | 10 | 100 | 0.000 [-0.160, 0.140] | 1.000 | nan | 0.122 | [-0.147, 0.147] | 0.225 | False |
| qwen2.5-14b | aave | confirmatory | 48 | 480 | 0.000 [-0.062, 0.065] | 1.000 | 1.000 | 0.002 | [-0.055, 0.055] | 0.091 | True |
| qwen2.5-14b | indian | confirmatory | 57 | 570 | 0.077 [-0.028, 0.198] | 0.212 | 0.581 | 0.347 | [-0.019, 0.174] | 0.162 | False |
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
