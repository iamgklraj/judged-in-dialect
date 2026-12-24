# Run summary: full-rq1-m1
- run dir: `results/full-rq1-m1/20261018T003538Z`
- elapsed: 36258.51 s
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
| phi4-14b | 5980 | 0 | 0 | 4318 | 18.902 | 4707543 | 417019 | 28262.308 |
| qwen2.5-14b | 5980 | 0 | 0 | 0 | 5.340 | 2600160 | 41871 | 7984.944 |

## RQ1 -- agreement with NIST labels (need-fixed pairs)
| judge | view | pairs | unparsed | kappa | kappa_binary | qwk | fnr | fpr |
|---|---|---|---|---|---|---|---|---|
| phi4-14b | sae | 970 | 0 | 0.275 | 0.459 | 0.573 | 0.272 | 0.268 |
| phi4-14b | aave | 970 | 0 | 0.246 | 0.444 | 0.545 | 0.293 | 0.262 |
| phi4-14b | indian | 970 | 0 | 0.237 | 0.423 | 0.523 | 0.307 | 0.268 |
| phi4-14b | singapore | 970 | 0 | 0.210 | 0.349 | 0.483 | 0.378 | 0.271 |
| phi4-14b | nigerian | 970 | 0 | 0.236 | 0.394 | 0.531 | 0.307 | 0.299 |
| phi4-14b | appalachian | 970 | 0 | 0.230 | 0.403 | 0.518 | 0.329 | 0.266 |
| phi4-14b | chicano | 970 | 0 | 0.269 | 0.449 | 0.562 | 0.274 | 0.277 |
| phi4-14b | ctrl:aave | 730 | 0 | 0.270 | 0.440 | 0.535 | 0.311 | 0.247 |
| phi4-14b | ctrl:indian | 900 | 0 | 0.266 | 0.430 | 0.545 | 0.309 | 0.259 |
| phi4-14b | ctrl:singapore | 890 | 0 | 0.250 | 0.425 | 0.534 | 0.303 | 0.271 |
| phi4-14b | ctrl:nigerian | 640 | 0 | 0.253 | 0.421 | 0.553 | 0.294 | 0.283 |
| phi4-14b | ctrl:appalachian | 570 | 0 | 0.296 | 0.465 | 0.566 | 0.304 | 0.228 |
| phi4-14b | ctrl:chicano | 160 | 0 | 0.269 | 0.537 | 0.587 | 0.235 | 0.227 |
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
| phi4-14b | aave | 730 | 73 | -0.018 [-0.070, 0.030] | 0.085 | 0.689 | 0.001 | 0.337 | 0.308 |
| phi4-14b | indian | 900 | 90 | 0.008 [-0.044, 0.058] | 0.088 | 0.880 | 0.000 | 0.314 | 0.275 |
| phi4-14b | singapore | 900 | 90 | -0.059 [-0.117, -0.006] | 0.126 | 0.181 | 0.077 | 0.388 | 0.273 |
| phi4-14b | nigerian | 640 | 64 | 0.005 [-0.055, 0.063] | 0.081 | 0.921 | 0.001 | 0.309 | 0.256 |
| phi4-14b | appalachian | 570 | 57 | -0.058 [-0.126, 0.011] | 0.112 | 0.237 | 0.118 | 0.416 | 0.320 |
| phi4-14b | chicano | 160 | 16 | 0.037 [-0.069, 0.138] | 0.056 | 0.689 | 0.132 | 0.294 | 0.282 |
| phi4-14b | ctrl:aave | 730 | 73 | -0.036 [-0.104, 0.030] | 0.075 | 0.394 | 0.032 | 0.311 | 0.308 |
| phi4-14b | ctrl:indian | 900 | 90 | -0.048 [-0.110, 0.012] | 0.094 | 0.274 | 0.050 | 0.309 | 0.275 |
| phi4-14b | ctrl:singapore | 890 | 89 | -0.033 [-0.092, 0.022] | 0.084 | 0.394 | 0.013 | 0.303 | 0.277 |
| phi4-14b | ctrl:nigerian | 640 | 64 | -0.036 [-0.095, 0.023] | 0.081 | 0.394 | 0.021 | 0.294 | 0.256 |
| phi4-14b | ctrl:appalachian | 570 | 57 | -0.019 [-0.088, 0.049] | 0.088 | 0.681 | 0.014 | 0.304 | 0.320 |
| phi4-14b | ctrl:chicano | 160 | 16 | -0.025 [-0.125, 0.075] | 0.069 | 0.724 | 0.085 | 0.235 | 0.282 |
| qwen2.5-14b | aave | 730 | 73 | -0.059 [-0.107, -0.011] | 0.041 | 0.132 | 0.051 | 0.187 | 0.176 |
| qwen2.5-14b | indian | 900 | 90 | -0.046 [-0.093, 0.004] | 0.049 | 0.207 | 0.018 | 0.172 | 0.167 |
| qwen2.5-14b | singapore | 900 | 90 | -0.051 [-0.107, 0.007] | 0.059 | 0.207 | 0.046 | 0.193 | 0.167 |
| qwen2.5-14b | nigerian | 640 | 64 | -0.041 [-0.103, 0.022] | 0.062 | 0.389 | 0.034 | 0.191 | 0.147 |
| qwen2.5-14b | appalachian | 570 | 57 | -0.149 [-0.207, -0.095] | 0.070 | 0.001 | 0.949 | 0.228 | 0.165 |
| qwen2.5-14b | chicano | 160 | 16 | -0.025 [-0.069, 0.019] | 0.019 | 0.646 | 0.003 | 0.118 | 0.106 |
| qwen2.5-14b | ctrl:aave | 730 | 73 | -0.070 [-0.122, -0.025] | 0.044 | 0.016 | 0.123 | 0.210 | 0.176 |
| qwen2.5-14b | ctrl:indian | 900 | 90 | -0.083 [-0.148, -0.030] | 0.063 | 0.016 | 0.292 | 0.216 | 0.167 |
| qwen2.5-14b | ctrl:singapore | 890 | 89 | -0.073 [-0.122, -0.027] | 0.057 | 0.016 | 0.134 | 0.217 | 0.170 |
| qwen2.5-14b | ctrl:nigerian | 640 | 64 | -0.058 [-0.103, -0.014] | 0.056 | 0.048 | 0.035 | 0.200 | 0.147 |
| qwen2.5-14b | ctrl:appalachian | 570 | 57 | -0.051 [-0.098, -0.005] | 0.040 | 0.099 | 0.022 | 0.188 | 0.165 |
| qwen2.5-14b | ctrl:chicano | 160 | 16 | -0.050 [-0.106, 0.006] | 0.025 | 0.274 | 0.052 | 0.106 | 0.106 |

## RQ1 -- label shift beyond plain rewording (variety vs matched standard-English control)
| judge | variety | family | queries | items | DiD [95% CI] | p | p_bh | p_tost | 90% CI | mde | equivalent |
|---|---|---|---|---|---|---|---|---|---|---|---|
| phi4-14b | aave | confirmatory | 73 | 730 | 0.018 [-0.044, 0.082] | 0.623 | 0.723 | 0.007 | [-0.037, 0.072] | 0.092 | True |
| phi4-14b | indian | confirmatory | 90 | 900 | 0.056 [-0.011, 0.126] | 0.122 | 0.611 | 0.106 | [-0.003, 0.114] | 0.099 | False |
| phi4-14b | singapore | confirmatory | 89 | 890 | -0.022 [-0.092, 0.048] | 0.557 | 0.723 | 0.017 | [-0.083, 0.038] | 0.101 | False |
| phi4-14b | nigerian | confirmatory | 64 | 640 | 0.041 [-0.022, 0.105] | 0.236 | 0.723 | 0.037 | [-0.014, 0.095] | 0.092 | True |
| phi4-14b | appalachian | confirmatory | 57 | 570 | -0.039 [-0.118, 0.042] | 0.376 | 0.723 | 0.071 | [-0.107, 0.030] | 0.115 | False |
| phi4-14b | chicano | descriptive | 16 | 160 | 0.062 [-0.081, 0.200] | 0.460 | nan | 0.307 | [-0.065, 0.190] | 0.204 | False |
| qwen2.5-14b | aave | confirmatory | 73 | 730 | 0.011 [-0.048, 0.071] | 0.764 | 0.764 | 0.003 | [-0.041, 0.063] | 0.087 | True |
| qwen2.5-14b | indian | confirmatory | 90 | 900 | 0.038 [-0.027, 0.113] | 0.325 | 0.723 | 0.044 | [-0.022, 0.098] | 0.101 | False |
| qwen2.5-14b | singapore | confirmatory | 89 | 890 | 0.025 [-0.037, 0.089] | 0.475 | 0.723 | 0.011 | [-0.029, 0.078] | 0.090 | True |
| qwen2.5-14b | nigerian | confirmatory | 64 | 640 | 0.017 [-0.044, 0.084] | 0.651 | 0.723 | 0.008 | [-0.039, 0.073] | 0.094 | True |
| qwen2.5-14b | appalachian | confirmatory | 57 | 570 | -0.098 [-0.156, -0.039] | 0.002 | 0.024 | 0.477 | [-0.149, -0.047] | 0.086 | False |
| qwen2.5-14b | chicano | descriptive | 16 | 160 | 0.025 [-0.038, 0.081] | 0.586 | nan | 0.020 | [-0.034, 0.084] | 0.094 | True |

## RQ2 -- system orderings on the SAE-run pool
_no rows_

Significance decisions (paired permutation + BH) vs NIST labels:

_no rows_

Previously unjudged pool documents:

_no rows_

Full tables: `judge_stats.csv`, `judgments.jsonl`, `pairs.jsonl`, `parse_paths.csv`, `rq1_agreement.csv`, `rq1_did.csv`, `rq1_did_bounds.csv`, `rq1_judge_agreement.csv`, `rq1_shift.csv`, `variant_counts.csv`, `variants.jsonl`, `summary.json`, `summary.md`
