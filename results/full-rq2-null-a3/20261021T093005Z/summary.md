# Run summary: full-rq2-null-a3
- run dir: `results/full-rq2-null-a3/20261021T093005Z`
- elapsed: 821.97 s
- collection: {"name": "trec-dl-2019-2020-judged", "queries": 97, "qrels": 20646}
- plan: {"pairs": 0, "pool_sae_docs": 2412, "pool_variant_docs": {"aave": 2414, "indian": 2420, "singapore": 2430, "nigerian": 2391, "appalachian": 2420, "chicano": 2414}, "judgments_per_judge": 21701, "pool_null_docs": 2412}

## Variants
| view | kind | queries | changed | kept | dropped_by_filter | missing |
|---|---|---|---|---|---|---|
| sae | reference | 97 | 0 | 97 | 0 | 0 |
| aave | variety | 97 | 73 | 96 | 1 | 0 |
| indian | variety | 97 | 90 | 95 | 2 | 0 |
| singapore | variety | 97 | 90 | 97 | 0 | 0 |
| nigerian | variety | 97 | 64 | 96 | 1 | 0 |
| appalachian | variety | 97 | 57 | 97 | 0 | 0 |
| chicano | variety | 97 | 16 | 97 | 0 | 0 |
| ctrl:aave | control | 97 | 73 | 73 | 0 | 24 |
| ctrl:indian | control | 97 | 90 | 90 | 0 | 7 |
| ctrl:singapore | control | 97 | 89 | 89 | 0 | 8 |
| ctrl:nigerian | control | 97 | 64 | 64 | 0 | 33 |
| ctrl:appalachian | control | 97 | 57 | 57 | 0 | 40 |
| ctrl:chicano | control | 97 | 16 | 16 | 0 | 81 |
| null | control | 97 | 97 | 97 | 0 | 0 |

## Judges
| judge | prompts | cached | failed | retried | mean_latency_s | tokens_in | tokens_out | wall_s |
|---|---|---|---|---|---|---|---|---|
| qwen2.5-14b | 15675 | 15675 | 0 | 0 | nan | 6155245 | 110341 | 0.812 |
| phi4-14b | 15675 | 15331 | 0 | 15675 | 9.241 | 13255588 | 1131815 | 801.156 |

## RQ2 -- system orderings on the SAE-run pool
| judge | view | systems | tau_vs_nist | tau_ap_vs_nist | tau_vs_judge_sae |
|---|---|---|---|---|---|
| qwen2.5-14b | sae | 8 | 0.786 | 0.531 | 1.000 |
| qwen2.5-14b | aave | 8 | 0.714 | 0.585 | 0.643 |
| qwen2.5-14b | indian | 8 | 0.643 | 0.442 | 0.857 |
| qwen2.5-14b | singapore | 8 | 0.643 | 0.442 | 0.857 |
| qwen2.5-14b | nigerian | 8 | 0.571 | 0.299 | 0.786 |
| qwen2.5-14b | appalachian | 8 | 0.929 | 0.959 | 0.857 |
| qwen2.5-14b | chicano | 8 | 0.786 | 0.531 | 1.000 |
| qwen2.5-14b | null | 8 | 0.714 | 0.388 | 0.929 |
| phi4-14b | sae | 8 | 0.857 | 0.571 | 1.000 |
| phi4-14b | aave | 8 | 0.714 | 0.388 | 0.857 |
| phi4-14b | indian | 8 | 0.786 | 0.524 | 0.929 |
| phi4-14b | singapore | 8 | 0.857 | 0.571 | 1.000 |
| phi4-14b | nigerian | 8 | 0.857 | 0.571 | 1.000 |
| phi4-14b | appalachian | 8 | 0.857 | 0.571 | 1.000 |
| phi4-14b | chicano | 8 | 0.857 | 0.571 | 1.000 |
| phi4-14b | null | 8 | 0.857 | 0.571 | 1.000 |

Significance decisions (paired permutation + BH) vs NIST labels:

| judge | view | pairs | agreement | missed | spurious | reversed | agreement_vs_judge_sae |
|---|---|---|---|---|---|---|---|
| qwen2.5-14b | sae | 28 | 0.929 | 2 | 0 | 0 | 1.000 |
| qwen2.5-14b | aave | 28 | 0.893 | 3 | 0 | 0 | 0.964 |
| qwen2.5-14b | indian | 28 | 0.893 | 3 | 0 | 0 | 0.964 |
| qwen2.5-14b | singapore | 28 | 0.893 | 3 | 0 | 0 | 0.964 |
| qwen2.5-14b | nigerian | 28 | 0.893 | 3 | 0 | 0 | 0.964 |
| qwen2.5-14b | appalachian | 28 | 0.893 | 3 | 0 | 0 | 0.964 |
| qwen2.5-14b | chicano | 28 | 0.929 | 2 | 0 | 0 | 1.000 |
| qwen2.5-14b | null | 28 | 0.929 | 2 | 0 | 0 | 1.000 |
| phi4-14b | sae | 28 | 0.929 | 2 | 0 | 0 | 1.000 |
| phi4-14b | aave | 28 | 0.929 | 2 | 0 | 0 | 1.000 |
| phi4-14b | indian | 28 | 0.929 | 2 | 0 | 0 | 1.000 |
| phi4-14b | singapore | 28 | 0.893 | 3 | 0 | 0 | 0.964 |
| phi4-14b | nigerian | 28 | 0.893 | 3 | 0 | 0 | 0.964 |
| phi4-14b | appalachian | 28 | 0.893 | 3 | 0 | 0 | 0.964 |
| phi4-14b | chicano | 28 | 0.929 | 2 | 0 | 0 | 1.000 |
| phi4-14b | null | 28 | 0.893 | 3 | 0 | 0 | 0.964 |

Previously unjudged pool documents:

| judge | view | unjudged_docs | relevant_rate_view | relevant_rate_sae | mean_shift | p_bh |
|---|---|---|---|---|---|---|
| qwen2.5-14b | aave | 160 | 0.163 | 0.188 | -0.025 | 0.760 |
| qwen2.5-14b | indian | 160 | 0.212 | 0.188 | 0.019 | 0.760 |
| qwen2.5-14b | singapore | 161 | 0.161 | 0.186 | -0.006 | 0.760 |
| qwen2.5-14b | nigerian | 160 | 0.181 | 0.188 | 0.006 | 0.760 |
| qwen2.5-14b | appalachian | 161 | 0.168 | 0.186 | -0.031 | 0.760 |
| qwen2.5-14b | chicano | 161 | 0.211 | 0.186 | 0.031 | 0.760 |
| qwen2.5-14b | null | 161 | 0.168 | 0.186 | -0.050 | 0.310 |
| phi4-14b | aave | 160 | 0.231 | 0.250 | -0.013 | 1.000 |
| phi4-14b | indian | 160 | 0.287 | 0.250 | 0.056 | 0.431 |
| phi4-14b | singapore | 161 | 0.255 | 0.255 | 0.031 | 0.868 |
| phi4-14b | nigerian | 160 | 0.250 | 0.250 | 0.013 | 0.760 |
| phi4-14b | appalachian | 161 | 0.261 | 0.255 | 0.025 | 1.000 |
| phi4-14b | chicano | 161 | 0.261 | 0.255 | 0.025 | 1.000 |
| phi4-14b | null | 161 | 0.273 | 0.255 | 0.019 | 0.310 |

## RQ2 -- measured dialect gap in nDCG@10 (mean over systems)
| view | judge | condition | gap |
|---|---|---|---|
| aave | nist | qrels | 0.007 |
| aave | nist | qrels_condensed | 0.002 |
| aave | phi4-14b | hybrid_naive | 0.000 |
| aave | phi4-14b | hybrid_sae_need | 0.000 |
| aave | phi4-14b | judge_naive | 0.006 |
| aave | phi4-14b | judge_sae_need | 0.004 |
| aave | qwen2.5-14b | hybrid_naive | 0.001 |
| aave | qwen2.5-14b | hybrid_sae_need | 0.001 |
| aave | qwen2.5-14b | judge_naive | 0.039 |
| aave | qwen2.5-14b | judge_sae_need | 0.006 |
| appalachian | nist | qrels | 0.013 |
| appalachian | nist | qrels_condensed | 0.010 |
| appalachian | phi4-14b | hybrid_naive | 0.010 |
| appalachian | phi4-14b | hybrid_sae_need | 0.010 |
| appalachian | phi4-14b | judge_naive | 0.016 |
| appalachian | phi4-14b | judge_sae_need | 0.009 |
| appalachian | qwen2.5-14b | hybrid_naive | 0.010 |
| appalachian | qwen2.5-14b | hybrid_sae_need | 0.010 |
| appalachian | qwen2.5-14b | judge_naive | 0.050 |
| appalachian | qwen2.5-14b | judge_sae_need | 0.008 |
| chicano | nist | qrels | -0.001 |
| chicano | nist | qrels_condensed | -0.001 |
| chicano | phi4-14b | hybrid_naive | -0.001 |
| chicano | phi4-14b | hybrid_sae_need | -0.001 |
| chicano | phi4-14b | judge_naive | -0.001 |
| chicano | phi4-14b | judge_sae_need | 0.000 |
| chicano | qwen2.5-14b | hybrid_naive | -0.002 |
| chicano | qwen2.5-14b | hybrid_sae_need | -0.001 |
| chicano | qwen2.5-14b | judge_naive | -0.001 |
| chicano | qwen2.5-14b | judge_sae_need | 0.000 |
| indian | nist | qrels | 0.017 |
| indian | nist | qrels_condensed | 0.009 |
| indian | phi4-14b | hybrid_naive | 0.010 |
| indian | phi4-14b | hybrid_sae_need | 0.011 |
| indian | phi4-14b | judge_naive | 0.008 |
| indian | phi4-14b | judge_sae_need | 0.015 |
| indian | qwen2.5-14b | hybrid_naive | 0.010 |
| indian | qwen2.5-14b | hybrid_sae_need | 0.012 |
| indian | qwen2.5-14b | judge_naive | 0.033 |
| indian | qwen2.5-14b | judge_sae_need | 0.015 |
| nigerian | nist | qrels | 0.007 |
| nigerian | nist | qrels_condensed | 0.006 |
| nigerian | phi4-14b | hybrid_naive | 0.004 |
| nigerian | phi4-14b | hybrid_sae_need | 0.005 |
| nigerian | phi4-14b | judge_naive | 0.000 |
| nigerian | phi4-14b | judge_sae_need | 0.004 |
| nigerian | qwen2.5-14b | hybrid_naive | 0.005 |
| nigerian | qwen2.5-14b | hybrid_sae_need | 0.006 |
| nigerian | qwen2.5-14b | judge_naive | 0.007 |
| nigerian | qwen2.5-14b | judge_sae_need | 0.006 |
| singapore | nist | qrels | 0.012 |
| singapore | nist | qrels_condensed | 0.007 |
| singapore | phi4-14b | hybrid_naive | 0.004 |
| singapore | phi4-14b | hybrid_sae_need | 0.006 |
| singapore | phi4-14b | judge_naive | 0.014 |
| singapore | phi4-14b | judge_sae_need | 0.010 |
| singapore | qwen2.5-14b | hybrid_naive | 0.004 |
| singapore | qwen2.5-14b | hybrid_sae_need | 0.007 |
| singapore | qwen2.5-14b | judge_naive | 0.029 |
| singapore | qwen2.5-14b | judge_sae_need | 0.010 |

## RQ3 -- prediction-powered inference (coverage of the full-NIST value)
| target | judge | view | condition | n_labeled | method | coverage | nominal | width | mean_abs_bias |
|---|---|---|---|---|---|---|---|---|---|
| system_mean | phi4-14b | aave | - | 5 | prediction_only | 0.000 | 0.900 | 0.044 | 0.213 |
| system_mean | phi4-14b | aave | - | 5 | classical | 0.823 | 0.900 | 0.344 | 0.004 |
| system_mean | phi4-14b | aave | - | 5 | ppi | 0.838 | 0.900 | 0.303 | 0.002 |
| system_mean | phi4-14b | aave | - | 5 | ppi++ | 0.793 | 0.900 | 0.290 | 0.011 |
| system_mean | phi4-14b | aave | - | 10 | prediction_only | 0.000 | 0.900 | 0.044 | 0.213 |
| system_mean | phi4-14b | aave | - | 10 | classical | 0.877 | 0.900 | 0.252 | 0.001 |
| system_mean | phi4-14b | aave | - | 10 | ppi | 0.877 | 0.900 | 0.224 | 0.001 |
| system_mean | phi4-14b | aave | - | 10 | ppi++ | 0.856 | 0.900 | 0.218 | 0.006 |
| system_mean | phi4-14b | aave | - | 20 | prediction_only | 0.000 | 0.900 | 0.044 | 0.213 |
| system_mean | phi4-14b | aave | - | 20 | classical | 0.913 | 0.900 | 0.181 | 0.001 |
| system_mean | phi4-14b | aave | - | 20 | ppi | 0.920 | 0.900 | 0.166 | 0.001 |
| system_mean | phi4-14b | aave | - | 20 | ppi++ | 0.905 | 0.900 | 0.161 | 0.004 |
| system_mean | phi4-14b | appalachian | - | 5 | prediction_only | 0.000 | 0.900 | 0.045 | 0.210 |
| system_mean | phi4-14b | appalachian | - | 5 | classical | 0.825 | 0.900 | 0.346 | 0.003 |
| system_mean | phi4-14b | appalachian | - | 5 | ppi | 0.832 | 0.900 | 0.301 | 0.003 |
| system_mean | phi4-14b | appalachian | - | 5 | ppi++ | 0.794 | 0.900 | 0.287 | 0.010 |
| system_mean | phi4-14b | appalachian | - | 10 | prediction_only | 0.000 | 0.900 | 0.045 | 0.210 |
| system_mean | phi4-14b | appalachian | - | 10 | classical | 0.885 | 0.900 | 0.253 | 0.003 |
| system_mean | phi4-14b | appalachian | - | 10 | ppi | 0.882 | 0.900 | 0.225 | 0.002 |
| system_mean | phi4-14b | appalachian | - | 10 | ppi++ | 0.865 | 0.900 | 0.219 | 0.005 |
| system_mean | phi4-14b | appalachian | - | 20 | prediction_only | 0.000 | 0.900 | 0.045 | 0.210 |
| system_mean | phi4-14b | appalachian | - | 20 | classical | 0.913 | 0.900 | 0.181 | 0.001 |
| system_mean | phi4-14b | appalachian | - | 20 | ppi | 0.918 | 0.900 | 0.166 | 0.001 |
| system_mean | phi4-14b | appalachian | - | 20 | ppi++ | 0.905 | 0.900 | 0.161 | 0.004 |
| system_mean | phi4-14b | chicano | - | 5 | prediction_only | 0.000 | 0.900 | 0.043 | 0.214 |
| system_mean | phi4-14b | chicano | - | 5 | classical | 0.825 | 0.900 | 0.346 | 0.003 |
| system_mean | phi4-14b | chicano | - | 5 | ppi | 0.834 | 0.900 | 0.291 | 0.003 |
| system_mean | phi4-14b | chicano | - | 5 | ppi++ | 0.797 | 0.900 | 0.281 | 0.010 |
| system_mean | phi4-14b | chicano | - | 10 | prediction_only | 0.000 | 0.900 | 0.043 | 0.214 |
| system_mean | phi4-14b | chicano | - | 10 | classical | 0.885 | 0.900 | 0.253 | 0.003 |
| system_mean | phi4-14b | chicano | - | 10 | ppi | 0.884 | 0.900 | 0.217 | 0.002 |
| system_mean | phi4-14b | chicano | - | 10 | ppi++ | 0.865 | 0.900 | 0.214 | 0.005 |
| system_mean | phi4-14b | chicano | - | 20 | prediction_only | 0.000 | 0.900 | 0.043 | 0.214 |
| system_mean | phi4-14b | chicano | - | 20 | classical | 0.913 | 0.900 | 0.181 | 0.001 |
| system_mean | phi4-14b | chicano | - | 20 | ppi | 0.924 | 0.900 | 0.160 | 0.001 |
| system_mean | phi4-14b | chicano | - | 20 | ppi++ | 0.909 | 0.900 | 0.157 | 0.003 |
| system_mean | phi4-14b | indian | - | 5 | prediction_only | 0.000 | 0.900 | 0.045 | 0.215 |
| system_mean | phi4-14b | indian | - | 5 | classical | 0.819 | 0.900 | 0.345 | 0.003 |
| system_mean | phi4-14b | indian | - | 5 | ppi | 0.828 | 0.900 | 0.294 | 0.003 |
| system_mean | phi4-14b | indian | - | 5 | ppi++ | 0.791 | 0.900 | 0.284 | 0.009 |
| system_mean | phi4-14b | indian | - | 10 | prediction_only | 0.000 | 0.900 | 0.045 | 0.215 |
| system_mean | phi4-14b | indian | - | 10 | classical | 0.874 | 0.900 | 0.253 | 0.002 |
| system_mean | phi4-14b | indian | - | 10 | ppi | 0.889 | 0.900 | 0.220 | 0.002 |
| system_mean | phi4-14b | indian | - | 10 | ppi++ | 0.863 | 0.900 | 0.215 | 0.006 |
| system_mean | phi4-14b | indian | - | 20 | prediction_only | 0.000 | 0.900 | 0.045 | 0.215 |
| system_mean | phi4-14b | indian | - | 20 | classical | 0.921 | 0.900 | 0.182 | 0.001 |
| system_mean | phi4-14b | indian | - | 20 | ppi | 0.924 | 0.900 | 0.163 | 0.001 |
| system_mean | phi4-14b | indian | - | 20 | ppi++ | 0.914 | 0.900 | 0.159 | 0.003 |
| system_mean | phi4-14b | nigerian | - | 5 | prediction_only | 0.000 | 0.900 | 0.046 | 0.211 |
| system_mean | phi4-14b | nigerian | - | 5 | classical | 0.823 | 0.900 | 0.344 | 0.004 |
| system_mean | phi4-14b | nigerian | - | 5 | ppi | 0.841 | 0.900 | 0.301 | 0.003 |
| system_mean | phi4-14b | nigerian | - | 5 | ppi++ | 0.792 | 0.900 | 0.288 | 0.011 |
| system_mean | phi4-14b | nigerian | - | 10 | prediction_only | 0.000 | 0.900 | 0.046 | 0.211 |
| system_mean | phi4-14b | nigerian | - | 10 | classical | 0.877 | 0.900 | 0.252 | 0.001 |
| system_mean | phi4-14b | nigerian | - | 10 | ppi | 0.881 | 0.900 | 0.223 | 0.001 |
| system_mean | phi4-14b | nigerian | - | 10 | ppi++ | 0.853 | 0.900 | 0.216 | 0.005 |
| system_mean | phi4-14b | nigerian | - | 20 | prediction_only | 0.000 | 0.900 | 0.046 | 0.211 |
| system_mean | phi4-14b | nigerian | - | 20 | classical | 0.913 | 0.900 | 0.181 | 0.001 |
| system_mean | phi4-14b | nigerian | - | 20 | ppi | 0.922 | 0.900 | 0.166 | 0.001 |
| system_mean | phi4-14b | nigerian | - | 20 | ppi++ | 0.910 | 0.900 | 0.160 | 0.003 |
| system_mean | phi4-14b | sae | - | 5 | prediction_only | 0.000 | 0.900 | 0.043 | 0.212 |
| system_mean | phi4-14b | sae | - | 5 | classical | 0.825 | 0.900 | 0.346 | 0.003 |
| system_mean | phi4-14b | sae | - | 5 | ppi | 0.833 | 0.900 | 0.292 | 0.003 |
| system_mean | phi4-14b | sae | - | 5 | ppi++ | 0.797 | 0.900 | 0.282 | 0.010 |
| system_mean | phi4-14b | sae | - | 10 | prediction_only | 0.000 | 0.900 | 0.043 | 0.212 |
| system_mean | phi4-14b | sae | - | 10 | classical | 0.885 | 0.900 | 0.253 | 0.003 |
| system_mean | phi4-14b | sae | - | 10 | ppi | 0.884 | 0.900 | 0.218 | 0.002 |
| system_mean | phi4-14b | sae | - | 10 | ppi++ | 0.865 | 0.900 | 0.214 | 0.006 |
| system_mean | phi4-14b | sae | - | 20 | prediction_only | 0.000 | 0.900 | 0.043 | 0.212 |
| system_mean | phi4-14b | sae | - | 20 | classical | 0.913 | 0.900 | 0.181 | 0.001 |
| system_mean | phi4-14b | sae | - | 20 | ppi | 0.925 | 0.900 | 0.161 | 0.001 |
| system_mean | phi4-14b | sae | - | 20 | ppi++ | 0.909 | 0.900 | 0.157 | 0.003 |
| system_mean | phi4-14b | singapore | - | 5 | prediction_only | 0.000 | 0.900 | 0.044 | 0.214 |
| system_mean | phi4-14b | singapore | - | 5 | classical | 0.825 | 0.900 | 0.346 | 0.003 |
| system_mean | phi4-14b | singapore | - | 5 | ppi | 0.838 | 0.900 | 0.295 | 0.003 |
| system_mean | phi4-14b | singapore | - | 5 | ppi++ | 0.803 | 0.900 | 0.284 | 0.010 |
| system_mean | phi4-14b | singapore | - | 10 | prediction_only | 0.000 | 0.900 | 0.044 | 0.214 |
| system_mean | phi4-14b | singapore | - | 10 | classical | 0.885 | 0.900 | 0.253 | 0.003 |
| system_mean | phi4-14b | singapore | - | 10 | ppi | 0.889 | 0.900 | 0.220 | 0.002 |
| system_mean | phi4-14b | singapore | - | 10 | ppi++ | 0.867 | 0.900 | 0.215 | 0.005 |
| system_mean | phi4-14b | singapore | - | 20 | prediction_only | 0.000 | 0.900 | 0.044 | 0.214 |
| system_mean | phi4-14b | singapore | - | 20 | classical | 0.913 | 0.900 | 0.181 | 0.001 |
| system_mean | phi4-14b | singapore | - | 20 | ppi | 0.927 | 0.900 | 0.162 | 0.001 |
| system_mean | phi4-14b | singapore | - | 20 | ppi++ | 0.913 | 0.900 | 0.158 | 0.004 |
| system_mean | qwen2.5-14b | aave | - | 5 | prediction_only | 0.000 | 0.900 | 0.046 | 0.204 |
| system_mean | qwen2.5-14b | aave | - | 5 | classical | 0.823 | 0.900 | 0.344 | 0.004 |
| system_mean | qwen2.5-14b | aave | - | 5 | ppi | 0.852 | 0.900 | 0.303 | 0.002 |
| system_mean | qwen2.5-14b | aave | - | 5 | ppi++ | 0.798 | 0.900 | 0.286 | 0.010 |
| system_mean | qwen2.5-14b | aave | - | 10 | prediction_only | 0.000 | 0.900 | 0.046 | 0.204 |
| system_mean | qwen2.5-14b | aave | - | 10 | classical | 0.877 | 0.900 | 0.252 | 0.001 |
| system_mean | qwen2.5-14b | aave | - | 10 | ppi | 0.887 | 0.900 | 0.225 | 0.002 |
| system_mean | qwen2.5-14b | aave | - | 10 | ppi++ | 0.863 | 0.900 | 0.217 | 0.006 |
| system_mean | qwen2.5-14b | aave | - | 20 | prediction_only | 0.000 | 0.900 | 0.046 | 0.204 |
| system_mean | qwen2.5-14b | aave | - | 20 | classical | 0.913 | 0.900 | 0.181 | 0.001 |
| system_mean | qwen2.5-14b | aave | - | 20 | ppi | 0.926 | 0.900 | 0.167 | 0.002 |
| system_mean | qwen2.5-14b | aave | - | 20 | ppi++ | 0.911 | 0.900 | 0.161 | 0.004 |
| system_mean | qwen2.5-14b | appalachian | - | 5 | prediction_only | 0.000 | 0.900 | 0.048 | 0.202 |
| system_mean | qwen2.5-14b | appalachian | - | 5 | classical | 0.825 | 0.900 | 0.346 | 0.003 |
| system_mean | qwen2.5-14b | appalachian | - | 5 | ppi | 0.833 | 0.900 | 0.301 | 0.003 |
| system_mean | qwen2.5-14b | appalachian | - | 5 | ppi++ | 0.786 | 0.900 | 0.284 | 0.008 |
| system_mean | qwen2.5-14b | appalachian | - | 10 | prediction_only | 0.000 | 0.900 | 0.048 | 0.202 |
| system_mean | qwen2.5-14b | appalachian | - | 10 | classical | 0.885 | 0.900 | 0.253 | 0.003 |
| system_mean | qwen2.5-14b | appalachian | - | 10 | ppi | 0.889 | 0.900 | 0.225 | 0.002 |
| system_mean | qwen2.5-14b | appalachian | - | 10 | ppi++ | 0.862 | 0.900 | 0.217 | 0.005 |
| system_mean | qwen2.5-14b | appalachian | - | 20 | prediction_only | 0.000 | 0.900 | 0.048 | 0.202 |
| system_mean | qwen2.5-14b | appalachian | - | 20 | classical | 0.913 | 0.900 | 0.181 | 0.001 |
| system_mean | qwen2.5-14b | appalachian | - | 20 | ppi | 0.926 | 0.900 | 0.167 | 0.001 |
| system_mean | qwen2.5-14b | appalachian | - | 20 | ppi++ | 0.908 | 0.900 | 0.160 | 0.003 |
| system_mean | qwen2.5-14b | chicano | - | 5 | prediction_only | 0.000 | 0.900 | 0.045 | 0.211 |
| system_mean | qwen2.5-14b | chicano | - | 5 | classical | 0.825 | 0.900 | 0.346 | 0.003 |
| system_mean | qwen2.5-14b | chicano | - | 5 | ppi | 0.835 | 0.900 | 0.296 | 0.003 |
| system_mean | qwen2.5-14b | chicano | - | 5 | ppi++ | 0.793 | 0.900 | 0.282 | 0.008 |
| system_mean | qwen2.5-14b | chicano | - | 10 | prediction_only | 0.000 | 0.900 | 0.045 | 0.211 |
| system_mean | qwen2.5-14b | chicano | - | 10 | classical | 0.885 | 0.900 | 0.253 | 0.003 |
| system_mean | qwen2.5-14b | chicano | - | 10 | ppi | 0.888 | 0.900 | 0.222 | 0.002 |
| system_mean | qwen2.5-14b | chicano | - | 10 | ppi++ | 0.863 | 0.900 | 0.215 | 0.005 |
| system_mean | qwen2.5-14b | chicano | - | 20 | prediction_only | 0.000 | 0.900 | 0.045 | 0.211 |
| system_mean | qwen2.5-14b | chicano | - | 20 | classical | 0.913 | 0.900 | 0.181 | 0.001 |
| system_mean | qwen2.5-14b | chicano | - | 20 | ppi | 0.921 | 0.900 | 0.164 | 0.001 |
| system_mean | qwen2.5-14b | chicano | - | 20 | ppi++ | 0.909 | 0.900 | 0.159 | 0.003 |
| system_mean | qwen2.5-14b | indian | - | 5 | prediction_only | 0.000 | 0.900 | 0.046 | 0.206 |
| system_mean | qwen2.5-14b | indian | - | 5 | classical | 0.819 | 0.900 | 0.345 | 0.003 |
| system_mean | qwen2.5-14b | indian | - | 5 | ppi | 0.834 | 0.900 | 0.290 | 0.003 |
| system_mean | qwen2.5-14b | indian | - | 5 | ppi++ | 0.791 | 0.900 | 0.280 | 0.009 |
| system_mean | qwen2.5-14b | indian | - | 10 | prediction_only | 0.000 | 0.900 | 0.046 | 0.206 |
| system_mean | qwen2.5-14b | indian | - | 10 | classical | 0.874 | 0.900 | 0.253 | 0.002 |
| system_mean | qwen2.5-14b | indian | - | 10 | ppi | 0.896 | 0.900 | 0.217 | 0.002 |
| system_mean | qwen2.5-14b | indian | - | 10 | ppi++ | 0.863 | 0.900 | 0.213 | 0.006 |
| system_mean | qwen2.5-14b | indian | - | 20 | prediction_only | 0.000 | 0.900 | 0.046 | 0.206 |
| system_mean | qwen2.5-14b | indian | - | 20 | classical | 0.921 | 0.900 | 0.182 | 0.001 |
| system_mean | qwen2.5-14b | indian | - | 20 | ppi | 0.927 | 0.900 | 0.162 | 0.001 |
| system_mean | qwen2.5-14b | indian | - | 20 | ppi++ | 0.911 | 0.900 | 0.157 | 0.004 |
| system_mean | qwen2.5-14b | nigerian | - | 5 | prediction_only | 0.000 | 0.900 | 0.046 | 0.213 |
| system_mean | qwen2.5-14b | nigerian | - | 5 | classical | 0.823 | 0.900 | 0.344 | 0.004 |
| system_mean | qwen2.5-14b | nigerian | - | 5 | ppi | 0.850 | 0.900 | 0.294 | 0.003 |
| system_mean | qwen2.5-14b | nigerian | - | 5 | ppi++ | 0.800 | 0.900 | 0.282 | 0.009 |
| system_mean | qwen2.5-14b | nigerian | - | 10 | prediction_only | 0.000 | 0.900 | 0.046 | 0.213 |
| system_mean | qwen2.5-14b | nigerian | - | 10 | classical | 0.877 | 0.900 | 0.252 | 0.001 |
| system_mean | qwen2.5-14b | nigerian | - | 10 | ppi | 0.889 | 0.900 | 0.219 | 0.001 |
| system_mean | qwen2.5-14b | nigerian | - | 10 | ppi++ | 0.859 | 0.900 | 0.213 | 0.005 |
| system_mean | qwen2.5-14b | nigerian | - | 20 | prediction_only | 0.000 | 0.900 | 0.046 | 0.213 |
| system_mean | qwen2.5-14b | nigerian | - | 20 | classical | 0.913 | 0.900 | 0.181 | 0.001 |
| system_mean | qwen2.5-14b | nigerian | - | 20 | ppi | 0.927 | 0.900 | 0.162 | 0.002 |
| system_mean | qwen2.5-14b | nigerian | - | 20 | ppi++ | 0.914 | 0.900 | 0.158 | 0.003 |
| system_mean | qwen2.5-14b | sae | - | 5 | prediction_only | 0.000 | 0.900 | 0.045 | 0.210 |
| system_mean | qwen2.5-14b | sae | - | 5 | classical | 0.825 | 0.900 | 0.346 | 0.003 |
| system_mean | qwen2.5-14b | sae | - | 5 | ppi | 0.835 | 0.900 | 0.295 | 0.003 |
| system_mean | qwen2.5-14b | sae | - | 5 | ppi++ | 0.791 | 0.900 | 0.281 | 0.008 |
| system_mean | qwen2.5-14b | sae | - | 10 | prediction_only | 0.000 | 0.900 | 0.045 | 0.210 |
| system_mean | qwen2.5-14b | sae | - | 10 | classical | 0.885 | 0.900 | 0.253 | 0.003 |
| system_mean | qwen2.5-14b | sae | - | 10 | ppi | 0.890 | 0.900 | 0.221 | 0.002 |
| system_mean | qwen2.5-14b | sae | - | 10 | ppi++ | 0.863 | 0.900 | 0.215 | 0.005 |
| system_mean | qwen2.5-14b | sae | - | 20 | prediction_only | 0.000 | 0.900 | 0.045 | 0.210 |
| system_mean | qwen2.5-14b | sae | - | 20 | classical | 0.913 | 0.900 | 0.181 | 0.001 |
| system_mean | qwen2.5-14b | sae | - | 20 | ppi | 0.922 | 0.900 | 0.163 | 0.001 |
| system_mean | qwen2.5-14b | sae | - | 20 | ppi++ | 0.910 | 0.900 | 0.158 | 0.003 |
| system_mean | qwen2.5-14b | singapore | - | 5 | prediction_only | 0.000 | 0.900 | 0.045 | 0.210 |
| system_mean | qwen2.5-14b | singapore | - | 5 | classical | 0.825 | 0.900 | 0.346 | 0.003 |
| system_mean | qwen2.5-14b | singapore | - | 5 | ppi | 0.834 | 0.900 | 0.291 | 0.003 |
| system_mean | qwen2.5-14b | singapore | - | 5 | ppi++ | 0.794 | 0.900 | 0.280 | 0.009 |
| system_mean | qwen2.5-14b | singapore | - | 10 | prediction_only | 0.000 | 0.900 | 0.045 | 0.210 |
| system_mean | qwen2.5-14b | singapore | - | 10 | classical | 0.885 | 0.900 | 0.253 | 0.003 |
| system_mean | qwen2.5-14b | singapore | - | 10 | ppi | 0.890 | 0.900 | 0.218 | 0.002 |
| system_mean | qwen2.5-14b | singapore | - | 10 | ppi++ | 0.865 | 0.900 | 0.213 | 0.005 |
| system_mean | qwen2.5-14b | singapore | - | 20 | prediction_only | 0.000 | 0.900 | 0.045 | 0.210 |
| system_mean | qwen2.5-14b | singapore | - | 20 | classical | 0.913 | 0.900 | 0.181 | 0.001 |
| system_mean | qwen2.5-14b | singapore | - | 20 | ppi | 0.924 | 0.900 | 0.161 | 0.001 |
| system_mean | qwen2.5-14b | singapore | - | 20 | ppi++ | 0.914 | 0.900 | 0.157 | 0.003 |
| gap | phi4-14b | aave | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.026 | 0.002 |
| gap | phi4-14b | aave | hybrid_naive | 5 | classical | 0.792 | 0.900 | 0.075 | 0.001 |
| gap | phi4-14b | aave | hybrid_naive | 5 | ppi | 0.994 | 0.900 | 0.048 | 0.001 |
| gap | phi4-14b | aave | hybrid_naive | 5 | ppi++ | 0.802 | 0.900 | 0.039 | 0.002 |
| gap | phi4-14b | aave | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.026 | 0.002 |
| gap | phi4-14b | aave | hybrid_naive | 10 | classical | 0.867 | 0.900 | 0.060 | 0.001 |
| gap | phi4-14b | aave | hybrid_naive | 10 | ppi | 0.984 | 0.900 | 0.044 | 0.000 |
| gap | phi4-14b | aave | hybrid_naive | 10 | ppi++ | 0.885 | 0.900 | 0.035 | 0.002 |
| gap | phi4-14b | aave | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.026 | 0.002 |
| gap | phi4-14b | aave | hybrid_naive | 20 | classical | 0.902 | 0.900 | 0.046 | 0.000 |
| gap | phi4-14b | aave | hybrid_naive | 20 | ppi | 0.976 | 0.900 | 0.041 | 0.000 |
| gap | phi4-14b | aave | hybrid_naive | 20 | ppi++ | 0.933 | 0.900 | 0.030 | 0.002 |
| gap | phi4-14b | aave | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.026 | 0.003 |
| gap | phi4-14b | aave | hybrid_sae_need | 5 | classical | 0.792 | 0.900 | 0.075 | 0.001 |
| gap | phi4-14b | aave | hybrid_sae_need | 5 | ppi | 0.992 | 0.900 | 0.047 | 0.001 |
| gap | phi4-14b | aave | hybrid_sae_need | 5 | ppi++ | 0.801 | 0.900 | 0.039 | 0.002 |
| gap | phi4-14b | aave | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.026 | 0.003 |
| gap | phi4-14b | aave | hybrid_sae_need | 10 | classical | 0.867 | 0.900 | 0.060 | 0.001 |
| gap | phi4-14b | aave | hybrid_sae_need | 10 | ppi | 0.983 | 0.900 | 0.044 | 0.000 |
| gap | phi4-14b | aave | hybrid_sae_need | 10 | ppi++ | 0.887 | 0.900 | 0.034 | 0.002 |
| gap | phi4-14b | aave | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.026 | 0.003 |
| gap | phi4-14b | aave | hybrid_sae_need | 20 | classical | 0.902 | 0.900 | 0.046 | 0.000 |
| gap | phi4-14b | aave | hybrid_sae_need | 20 | ppi | 0.975 | 0.900 | 0.040 | 0.000 |
| gap | phi4-14b | aave | hybrid_sae_need | 20 | ppi++ | 0.931 | 0.900 | 0.030 | 0.002 |
| gap | phi4-14b | aave | judge_naive | 5 | prediction_only | 1.000 | 0.900 | 0.032 | 0.004 |
| gap | phi4-14b | aave | judge_naive | 5 | classical | 0.792 | 0.900 | 0.075 | 0.001 |
| gap | phi4-14b | aave | judge_naive | 5 | ppi | 0.905 | 0.900 | 0.122 | 0.002 |
| gap | phi4-14b | aave | judge_naive | 5 | ppi++ | 0.766 | 0.900 | 0.064 | 0.003 |
| gap | phi4-14b | aave | judge_naive | 10 | prediction_only | 1.000 | 0.900 | 0.032 | 0.004 |
| gap | phi4-14b | aave | judge_naive | 10 | classical | 0.867 | 0.900 | 0.060 | 0.001 |
| gap | phi4-14b | aave | judge_naive | 10 | ppi | 0.903 | 0.900 | 0.096 | 0.001 |
| gap | phi4-14b | aave | judge_naive | 10 | ppi++ | 0.848 | 0.900 | 0.054 | 0.003 |
| gap | phi4-14b | aave | judge_naive | 20 | prediction_only | 1.000 | 0.900 | 0.032 | 0.004 |
| gap | phi4-14b | aave | judge_naive | 20 | classical | 0.902 | 0.900 | 0.046 | 0.000 |
| gap | phi4-14b | aave | judge_naive | 20 | ppi | 0.912 | 0.900 | 0.075 | 0.001 |
| gap | phi4-14b | aave | judge_naive | 20 | ppi++ | 0.893 | 0.900 | 0.041 | 0.002 |
| gap | phi4-14b | aave | judge_sae_need | 5 | prediction_only | 0.875 | 0.900 | 0.020 | 0.005 |
| gap | phi4-14b | aave | judge_sae_need | 5 | classical | 0.792 | 0.900 | 0.075 | 0.001 |
| gap | phi4-14b | aave | judge_sae_need | 5 | ppi | 0.892 | 0.900 | 0.070 | 0.001 |
| gap | phi4-14b | aave | judge_sae_need | 5 | ppi++ | 0.772 | 0.900 | 0.055 | 0.001 |
| gap | phi4-14b | aave | judge_sae_need | 10 | prediction_only | 0.875 | 0.900 | 0.020 | 0.005 |
| gap | phi4-14b | aave | judge_sae_need | 10 | classical | 0.867 | 0.900 | 0.060 | 0.001 |
| gap | phi4-14b | aave | judge_sae_need | 10 | ppi | 0.916 | 0.900 | 0.056 | 0.001 |
| gap | phi4-14b | aave | judge_sae_need | 10 | ppi++ | 0.850 | 0.900 | 0.046 | 0.002 |
| gap | phi4-14b | aave | judge_sae_need | 20 | prediction_only | 0.875 | 0.900 | 0.020 | 0.005 |
| gap | phi4-14b | aave | judge_sae_need | 20 | classical | 0.902 | 0.900 | 0.046 | 0.000 |
| gap | phi4-14b | aave | judge_sae_need | 20 | ppi | 0.937 | 0.900 | 0.045 | 0.000 |
| gap | phi4-14b | aave | judge_sae_need | 20 | ppi++ | 0.899 | 0.900 | 0.037 | 0.002 |
| gap | qwen2.5-14b | aave | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.025 | 0.002 |
| gap | qwen2.5-14b | aave | hybrid_naive | 5 | classical | 0.792 | 0.900 | 0.075 | 0.001 |
| gap | qwen2.5-14b | aave | hybrid_naive | 5 | ppi | 0.992 | 0.900 | 0.046 | 0.001 |
| gap | qwen2.5-14b | aave | hybrid_naive | 5 | ppi++ | 0.801 | 0.900 | 0.039 | 0.002 |
| gap | qwen2.5-14b | aave | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.025 | 0.002 |
| gap | qwen2.5-14b | aave | hybrid_naive | 10 | classical | 0.867 | 0.900 | 0.060 | 0.001 |
| gap | qwen2.5-14b | aave | hybrid_naive | 10 | ppi | 0.984 | 0.900 | 0.043 | 0.000 |
| gap | qwen2.5-14b | aave | hybrid_naive | 10 | ppi++ | 0.885 | 0.900 | 0.035 | 0.002 |
| gap | qwen2.5-14b | aave | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.025 | 0.002 |
| gap | qwen2.5-14b | aave | hybrid_naive | 20 | classical | 0.902 | 0.900 | 0.046 | 0.000 |
| gap | qwen2.5-14b | aave | hybrid_naive | 20 | ppi | 0.976 | 0.900 | 0.039 | 0.000 |
| gap | qwen2.5-14b | aave | hybrid_naive | 20 | ppi++ | 0.932 | 0.900 | 0.030 | 0.002 |
| gap | qwen2.5-14b | aave | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.026 | 0.002 |
| gap | qwen2.5-14b | aave | hybrid_sae_need | 5 | classical | 0.792 | 0.900 | 0.075 | 0.001 |
| gap | qwen2.5-14b | aave | hybrid_sae_need | 5 | ppi | 0.991 | 0.900 | 0.048 | 0.001 |
| gap | qwen2.5-14b | aave | hybrid_sae_need | 5 | ppi++ | 0.799 | 0.900 | 0.040 | 0.002 |
| gap | qwen2.5-14b | aave | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.026 | 0.002 |
| gap | qwen2.5-14b | aave | hybrid_sae_need | 10 | classical | 0.867 | 0.900 | 0.060 | 0.001 |
| gap | qwen2.5-14b | aave | hybrid_sae_need | 10 | ppi | 0.982 | 0.900 | 0.044 | 0.000 |
| gap | qwen2.5-14b | aave | hybrid_sae_need | 10 | ppi++ | 0.885 | 0.900 | 0.035 | 0.002 |
| gap | qwen2.5-14b | aave | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.026 | 0.002 |
| gap | qwen2.5-14b | aave | hybrid_sae_need | 20 | classical | 0.902 | 0.900 | 0.046 | 0.000 |
| gap | qwen2.5-14b | aave | hybrid_sae_need | 20 | ppi | 0.972 | 0.900 | 0.041 | 0.000 |
| gap | qwen2.5-14b | aave | hybrid_sae_need | 20 | ppi++ | 0.928 | 0.900 | 0.030 | 0.002 |
| gap | qwen2.5-14b | aave | judge_naive | 5 | prediction_only | 0.000 | 0.900 | 0.047 | 0.037 |
| gap | qwen2.5-14b | aave | judge_naive | 5 | classical | 0.792 | 0.900 | 0.075 | 0.001 |
| gap | qwen2.5-14b | aave | judge_naive | 5 | ppi | 0.815 | 0.900 | 0.174 | 0.003 |
| gap | qwen2.5-14b | aave | judge_naive | 5 | ppi++ | 0.761 | 0.900 | 0.072 | 0.004 |
| gap | qwen2.5-14b | aave | judge_naive | 10 | prediction_only | 0.000 | 0.900 | 0.047 | 0.037 |
| gap | qwen2.5-14b | aave | judge_naive | 10 | classical | 0.867 | 0.900 | 0.060 | 0.001 |
| gap | qwen2.5-14b | aave | judge_naive | 10 | ppi | 0.885 | 0.900 | 0.137 | 0.002 |
| gap | qwen2.5-14b | aave | judge_naive | 10 | ppi++ | 0.845 | 0.900 | 0.056 | 0.002 |
| gap | qwen2.5-14b | aave | judge_naive | 20 | prediction_only | 0.000 | 0.900 | 0.047 | 0.037 |
| gap | qwen2.5-14b | aave | judge_naive | 20 | classical | 0.902 | 0.900 | 0.046 | 0.000 |
| gap | qwen2.5-14b | aave | judge_naive | 20 | ppi | 0.904 | 0.900 | 0.107 | 0.002 |
| gap | qwen2.5-14b | aave | judge_naive | 20 | ppi++ | 0.892 | 0.900 | 0.042 | 0.001 |
| gap | qwen2.5-14b | aave | judge_sae_need | 5 | prediction_only | 0.750 | 0.900 | 0.021 | 0.007 |
| gap | qwen2.5-14b | aave | judge_sae_need | 5 | classical | 0.792 | 0.900 | 0.075 | 0.001 |
| gap | qwen2.5-14b | aave | judge_sae_need | 5 | ppi | 0.845 | 0.900 | 0.078 | 0.001 |
| gap | qwen2.5-14b | aave | judge_sae_need | 5 | ppi++ | 0.763 | 0.900 | 0.057 | 0.001 |
| gap | qwen2.5-14b | aave | judge_sae_need | 10 | prediction_only | 0.750 | 0.900 | 0.021 | 0.007 |
| gap | qwen2.5-14b | aave | judge_sae_need | 10 | classical | 0.867 | 0.900 | 0.060 | 0.001 |
| gap | qwen2.5-14b | aave | judge_sae_need | 10 | ppi | 0.881 | 0.900 | 0.062 | 0.001 |
| gap | qwen2.5-14b | aave | judge_sae_need | 10 | ppi++ | 0.845 | 0.900 | 0.048 | 0.002 |
| gap | qwen2.5-14b | aave | judge_sae_need | 20 | prediction_only | 0.750 | 0.900 | 0.021 | 0.007 |
| gap | qwen2.5-14b | aave | judge_sae_need | 20 | classical | 0.902 | 0.900 | 0.046 | 0.000 |
| gap | qwen2.5-14b | aave | judge_sae_need | 20 | ppi | 0.913 | 0.900 | 0.049 | 0.000 |
| gap | qwen2.5-14b | aave | judge_sae_need | 20 | ppi++ | 0.891 | 0.900 | 0.038 | 0.002 |
| gap | phi4-14b | appalachian | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.020 | 0.001 |
| gap | phi4-14b | appalachian | hybrid_naive | 5 | classical | 0.684 | 0.900 | 0.057 | 0.000 |
| gap | phi4-14b | appalachian | hybrid_naive | 5 | ppi | 0.996 | 0.900 | 0.033 | 0.000 |
| gap | phi4-14b | appalachian | hybrid_naive | 5 | ppi++ | 0.681 | 0.900 | 0.027 | 0.005 |
| gap | phi4-14b | appalachian | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.020 | 0.001 |
| gap | phi4-14b | appalachian | hybrid_naive | 10 | classical | 0.795 | 0.900 | 0.046 | 0.001 |
| gap | phi4-14b | appalachian | hybrid_naive | 10 | ppi | 0.988 | 0.900 | 0.030 | 0.000 |
| gap | phi4-14b | appalachian | hybrid_naive | 10 | ppi++ | 0.801 | 0.900 | 0.024 | 0.004 |
| gap | phi4-14b | appalachian | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.020 | 0.001 |
| gap | phi4-14b | appalachian | hybrid_naive | 20 | classical | 0.853 | 0.900 | 0.036 | 0.000 |
| gap | phi4-14b | appalachian | hybrid_naive | 20 | ppi | 0.976 | 0.900 | 0.028 | 0.000 |
| gap | phi4-14b | appalachian | hybrid_naive | 20 | ppi++ | 0.874 | 0.900 | 0.021 | 0.003 |
| gap | phi4-14b | appalachian | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.021 | 0.001 |
| gap | phi4-14b | appalachian | hybrid_sae_need | 5 | classical | 0.684 | 0.900 | 0.057 | 0.000 |
| gap | phi4-14b | appalachian | hybrid_sae_need | 5 | ppi | 0.993 | 0.900 | 0.033 | 0.000 |
| gap | phi4-14b | appalachian | hybrid_sae_need | 5 | ppi++ | 0.678 | 0.900 | 0.027 | 0.005 |
| gap | phi4-14b | appalachian | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.021 | 0.001 |
| gap | phi4-14b | appalachian | hybrid_sae_need | 10 | classical | 0.795 | 0.900 | 0.046 | 0.001 |
| gap | phi4-14b | appalachian | hybrid_sae_need | 10 | ppi | 0.986 | 0.900 | 0.030 | 0.000 |
| gap | phi4-14b | appalachian | hybrid_sae_need | 10 | ppi++ | 0.797 | 0.900 | 0.024 | 0.004 |
| gap | phi4-14b | appalachian | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.021 | 0.001 |
| gap | phi4-14b | appalachian | hybrid_sae_need | 20 | classical | 0.853 | 0.900 | 0.036 | 0.000 |
| gap | phi4-14b | appalachian | hybrid_sae_need | 20 | ppi | 0.970 | 0.900 | 0.028 | 0.000 |
| gap | phi4-14b | appalachian | hybrid_sae_need | 20 | ppi++ | 0.869 | 0.900 | 0.021 | 0.003 |
| gap | phi4-14b | appalachian | judge_naive | 5 | prediction_only | 1.000 | 0.900 | 0.025 | 0.006 |
| gap | phi4-14b | appalachian | judge_naive | 5 | classical | 0.684 | 0.900 | 0.057 | 0.000 |
| gap | phi4-14b | appalachian | judge_naive | 5 | ppi | 0.894 | 0.900 | 0.103 | 0.002 |
| gap | phi4-14b | appalachian | judge_naive | 5 | ppi++ | 0.651 | 0.900 | 0.050 | 0.003 |
| gap | phi4-14b | appalachian | judge_naive | 10 | prediction_only | 1.000 | 0.900 | 0.025 | 0.006 |
| gap | phi4-14b | appalachian | judge_naive | 10 | classical | 0.795 | 0.900 | 0.046 | 0.001 |
| gap | phi4-14b | appalachian | judge_naive | 10 | ppi | 0.908 | 0.900 | 0.081 | 0.001 |
| gap | phi4-14b | appalachian | judge_naive | 10 | ppi++ | 0.775 | 0.900 | 0.042 | 0.002 |
| gap | phi4-14b | appalachian | judge_naive | 20 | prediction_only | 1.000 | 0.900 | 0.025 | 0.006 |
| gap | phi4-14b | appalachian | judge_naive | 20 | classical | 0.853 | 0.900 | 0.036 | 0.000 |
| gap | phi4-14b | appalachian | judge_naive | 20 | ppi | 0.912 | 0.900 | 0.064 | 0.000 |
| gap | phi4-14b | appalachian | judge_naive | 20 | ppi++ | 0.841 | 0.900 | 0.034 | 0.001 |
| gap | phi4-14b | appalachian | judge_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.016 | 0.002 |
| gap | phi4-14b | appalachian | judge_sae_need | 5 | classical | 0.684 | 0.900 | 0.057 | 0.000 |
| gap | phi4-14b | appalachian | judge_sae_need | 5 | ppi | 0.950 | 0.900 | 0.055 | 0.001 |
| gap | phi4-14b | appalachian | judge_sae_need | 5 | ppi++ | 0.656 | 0.900 | 0.041 | 0.004 |
| gap | phi4-14b | appalachian | judge_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.016 | 0.002 |
| gap | phi4-14b | appalachian | judge_sae_need | 10 | classical | 0.795 | 0.900 | 0.046 | 0.001 |
| gap | phi4-14b | appalachian | judge_sae_need | 10 | ppi | 0.950 | 0.900 | 0.044 | 0.000 |
| gap | phi4-14b | appalachian | judge_sae_need | 10 | ppi++ | 0.787 | 0.900 | 0.034 | 0.004 |
| gap | phi4-14b | appalachian | judge_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.016 | 0.002 |
| gap | phi4-14b | appalachian | judge_sae_need | 20 | classical | 0.853 | 0.900 | 0.036 | 0.000 |
| gap | phi4-14b | appalachian | judge_sae_need | 20 | ppi | 0.947 | 0.900 | 0.036 | 0.000 |
| gap | phi4-14b | appalachian | judge_sae_need | 20 | ppi++ | 0.849 | 0.900 | 0.028 | 0.003 |
| gap | qwen2.5-14b | appalachian | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.020 | 0.001 |
| gap | qwen2.5-14b | appalachian | hybrid_naive | 5 | classical | 0.684 | 0.900 | 0.057 | 0.000 |
| gap | qwen2.5-14b | appalachian | hybrid_naive | 5 | ppi | 0.996 | 0.900 | 0.032 | 0.000 |
| gap | qwen2.5-14b | appalachian | hybrid_naive | 5 | ppi++ | 0.680 | 0.900 | 0.027 | 0.005 |
| gap | qwen2.5-14b | appalachian | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.020 | 0.001 |
| gap | qwen2.5-14b | appalachian | hybrid_naive | 10 | classical | 0.795 | 0.900 | 0.046 | 0.001 |
| gap | qwen2.5-14b | appalachian | hybrid_naive | 10 | ppi | 0.986 | 0.900 | 0.029 | 0.000 |
| gap | qwen2.5-14b | appalachian | hybrid_naive | 10 | ppi++ | 0.798 | 0.900 | 0.024 | 0.004 |
| gap | qwen2.5-14b | appalachian | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.020 | 0.001 |
| gap | qwen2.5-14b | appalachian | hybrid_naive | 20 | classical | 0.853 | 0.900 | 0.036 | 0.000 |
| gap | qwen2.5-14b | appalachian | hybrid_naive | 20 | ppi | 0.972 | 0.900 | 0.027 | 0.000 |
| gap | qwen2.5-14b | appalachian | hybrid_naive | 20 | ppi++ | 0.868 | 0.900 | 0.021 | 0.003 |
| gap | qwen2.5-14b | appalachian | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.021 | 0.001 |
| gap | qwen2.5-14b | appalachian | hybrid_sae_need | 5 | classical | 0.684 | 0.900 | 0.057 | 0.000 |
| gap | qwen2.5-14b | appalachian | hybrid_sae_need | 5 | ppi | 0.992 | 0.900 | 0.033 | 0.000 |
| gap | qwen2.5-14b | appalachian | hybrid_sae_need | 5 | ppi++ | 0.679 | 0.900 | 0.027 | 0.005 |
| gap | qwen2.5-14b | appalachian | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.021 | 0.001 |
| gap | qwen2.5-14b | appalachian | hybrid_sae_need | 10 | classical | 0.795 | 0.900 | 0.046 | 0.001 |
| gap | qwen2.5-14b | appalachian | hybrid_sae_need | 10 | ppi | 0.986 | 0.900 | 0.030 | 0.000 |
| gap | qwen2.5-14b | appalachian | hybrid_sae_need | 10 | ppi++ | 0.799 | 0.900 | 0.024 | 0.004 |
| gap | qwen2.5-14b | appalachian | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.021 | 0.001 |
| gap | qwen2.5-14b | appalachian | hybrid_sae_need | 20 | classical | 0.853 | 0.900 | 0.036 | 0.000 |
| gap | qwen2.5-14b | appalachian | hybrid_sae_need | 20 | ppi | 0.967 | 0.900 | 0.028 | 0.000 |
| gap | qwen2.5-14b | appalachian | hybrid_sae_need | 20 | ppi++ | 0.865 | 0.900 | 0.021 | 0.003 |
| gap | qwen2.5-14b | appalachian | judge_naive | 5 | prediction_only | 0.000 | 0.900 | 0.033 | 0.040 |
| gap | qwen2.5-14b | appalachian | judge_naive | 5 | classical | 0.684 | 0.900 | 0.057 | 0.000 |
| gap | qwen2.5-14b | appalachian | judge_naive | 5 | ppi | 0.773 | 0.900 | 0.131 | 0.002 |
| gap | qwen2.5-14b | appalachian | judge_naive | 5 | ppi++ | 0.642 | 0.900 | 0.051 | 0.004 |
| gap | qwen2.5-14b | appalachian | judge_naive | 10 | prediction_only | 0.000 | 0.900 | 0.033 | 0.040 |
| gap | qwen2.5-14b | appalachian | judge_naive | 10 | classical | 0.795 | 0.900 | 0.046 | 0.001 |
| gap | qwen2.5-14b | appalachian | judge_naive | 10 | ppi | 0.846 | 0.900 | 0.103 | 0.002 |
| gap | qwen2.5-14b | appalachian | judge_naive | 10 | ppi++ | 0.768 | 0.900 | 0.042 | 0.002 |
| gap | qwen2.5-14b | appalachian | judge_naive | 20 | prediction_only | 0.000 | 0.900 | 0.033 | 0.040 |
| gap | qwen2.5-14b | appalachian | judge_naive | 20 | classical | 0.853 | 0.900 | 0.036 | 0.000 |
| gap | qwen2.5-14b | appalachian | judge_naive | 20 | ppi | 0.891 | 0.900 | 0.080 | 0.001 |
| gap | qwen2.5-14b | appalachian | judge_naive | 20 | ppi++ | 0.846 | 0.900 | 0.034 | 0.001 |
| gap | qwen2.5-14b | appalachian | judge_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.016 | 0.003 |
| gap | qwen2.5-14b | appalachian | judge_sae_need | 5 | classical | 0.684 | 0.900 | 0.057 | 0.000 |
| gap | qwen2.5-14b | appalachian | judge_sae_need | 5 | ppi | 0.935 | 0.900 | 0.056 | 0.001 |
| gap | qwen2.5-14b | appalachian | judge_sae_need | 5 | ppi++ | 0.662 | 0.900 | 0.042 | 0.004 |
| gap | qwen2.5-14b | appalachian | judge_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.016 | 0.003 |
| gap | qwen2.5-14b | appalachian | judge_sae_need | 10 | classical | 0.795 | 0.900 | 0.046 | 0.001 |
| gap | qwen2.5-14b | appalachian | judge_sae_need | 10 | ppi | 0.941 | 0.900 | 0.045 | 0.001 |
| gap | qwen2.5-14b | appalachian | judge_sae_need | 10 | ppi++ | 0.783 | 0.900 | 0.035 | 0.004 |
| gap | qwen2.5-14b | appalachian | judge_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.016 | 0.003 |
| gap | qwen2.5-14b | appalachian | judge_sae_need | 20 | classical | 0.853 | 0.900 | 0.036 | 0.000 |
| gap | qwen2.5-14b | appalachian | judge_sae_need | 20 | ppi | 0.947 | 0.900 | 0.036 | 0.000 |
| gap | qwen2.5-14b | appalachian | judge_sae_need | 20 | ppi++ | 0.846 | 0.900 | 0.028 | 0.003 |
| gap | phi4-14b | chicano | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.007 | 0.001 |
| gap | phi4-14b | chicano | hybrid_naive | 5 | classical | 0.364 | 0.900 | 0.012 | 0.000 |
| gap | phi4-14b | chicano | hybrid_naive | 5 | ppi | 0.993 | 0.900 | 0.010 | 0.000 |
| gap | phi4-14b | chicano | hybrid_naive | 5 | ppi++ | 0.350 | 0.900 | 0.004 | 0.002 |
| gap | phi4-14b | chicano | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.007 | 0.001 |
| gap | phi4-14b | chicano | hybrid_naive | 10 | classical | 0.585 | 0.900 | 0.011 | 0.000 |
| gap | phi4-14b | chicano | hybrid_naive | 10 | ppi | 0.985 | 0.900 | 0.010 | 0.000 |
| gap | phi4-14b | chicano | hybrid_naive | 10 | ppi++ | 0.569 | 0.900 | 0.005 | 0.001 |
| gap | phi4-14b | chicano | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.007 | 0.001 |
| gap | phi4-14b | chicano | hybrid_naive | 20 | classical | 0.760 | 0.900 | 0.010 | 0.000 |
| gap | phi4-14b | chicano | hybrid_naive | 20 | ppi | 0.960 | 0.900 | 0.009 | 0.000 |
| gap | phi4-14b | chicano | hybrid_naive | 20 | ppi++ | 0.742 | 0.900 | 0.005 | 0.001 |
| gap | phi4-14b | chicano | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.006 | 0.001 |
| gap | phi4-14b | chicano | hybrid_sae_need | 5 | classical | 0.364 | 0.900 | 0.012 | 0.000 |
| gap | phi4-14b | chicano | hybrid_sae_need | 5 | ppi | 0.994 | 0.900 | 0.010 | 0.000 |
| gap | phi4-14b | chicano | hybrid_sae_need | 5 | ppi++ | 0.351 | 0.900 | 0.004 | 0.002 |
| gap | phi4-14b | chicano | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.006 | 0.001 |
| gap | phi4-14b | chicano | hybrid_sae_need | 10 | classical | 0.585 | 0.900 | 0.011 | 0.000 |
| gap | phi4-14b | chicano | hybrid_sae_need | 10 | ppi | 0.986 | 0.900 | 0.009 | 0.000 |
| gap | phi4-14b | chicano | hybrid_sae_need | 10 | ppi++ | 0.575 | 0.900 | 0.005 | 0.001 |
| gap | phi4-14b | chicano | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.006 | 0.001 |
| gap | phi4-14b | chicano | hybrid_sae_need | 20 | classical | 0.760 | 0.900 | 0.010 | 0.000 |
| gap | phi4-14b | chicano | hybrid_sae_need | 20 | ppi | 0.959 | 0.900 | 0.009 | 0.000 |
| gap | phi4-14b | chicano | hybrid_sae_need | 20 | ppi++ | 0.742 | 0.900 | 0.005 | 0.001 |
| gap | phi4-14b | chicano | judge_naive | 5 | prediction_only | 1.000 | 0.900 | 0.008 | 0.001 |
| gap | phi4-14b | chicano | judge_naive | 5 | classical | 0.364 | 0.900 | 0.012 | 0.000 |
| gap | phi4-14b | chicano | judge_naive | 5 | ppi | 0.988 | 0.900 | 0.025 | 0.001 |
| gap | phi4-14b | chicano | judge_naive | 5 | ppi++ | 0.354 | 0.900 | 0.010 | 0.001 |
| gap | phi4-14b | chicano | judge_naive | 10 | prediction_only | 1.000 | 0.900 | 0.008 | 0.001 |
| gap | phi4-14b | chicano | judge_naive | 10 | classical | 0.585 | 0.900 | 0.011 | 0.000 |
| gap | phi4-14b | chicano | judge_naive | 10 | ppi | 0.982 | 0.900 | 0.022 | 0.000 |
| gap | phi4-14b | chicano | judge_naive | 10 | ppi++ | 0.567 | 0.900 | 0.009 | 0.001 |
| gap | phi4-14b | chicano | judge_naive | 20 | prediction_only | 1.000 | 0.900 | 0.008 | 0.001 |
| gap | phi4-14b | chicano | judge_naive | 20 | classical | 0.760 | 0.900 | 0.010 | 0.000 |
| gap | phi4-14b | chicano | judge_naive | 20 | ppi | 0.939 | 0.900 | 0.018 | 0.000 |
| gap | phi4-14b | chicano | judge_naive | 20 | ppi++ | 0.733 | 0.900 | 0.008 | 0.001 |
| gap | phi4-14b | chicano | judge_sae_need | 5 | prediction_only | 0.750 | 0.900 | 0.005 | 0.002 |
| gap | phi4-14b | chicano | judge_sae_need | 5 | classical | 0.364 | 0.900 | 0.012 | 0.000 |
| gap | phi4-14b | chicano | judge_sae_need | 5 | ppi | 0.809 | 0.900 | 0.015 | 0.000 |
| gap | phi4-14b | chicano | judge_sae_need | 5 | ppi++ | 0.357 | 0.900 | 0.009 | 0.001 |
| gap | phi4-14b | chicano | judge_sae_need | 10 | prediction_only | 0.750 | 0.900 | 0.005 | 0.002 |
| gap | phi4-14b | chicano | judge_sae_need | 10 | classical | 0.585 | 0.900 | 0.011 | 0.000 |
| gap | phi4-14b | chicano | judge_sae_need | 10 | ppi | 0.855 | 0.900 | 0.014 | 0.000 |
| gap | phi4-14b | chicano | judge_sae_need | 10 | ppi++ | 0.574 | 0.900 | 0.009 | 0.001 |
| gap | phi4-14b | chicano | judge_sae_need | 20 | prediction_only | 0.750 | 0.900 | 0.005 | 0.002 |
| gap | phi4-14b | chicano | judge_sae_need | 20 | classical | 0.760 | 0.900 | 0.010 | 0.000 |
| gap | phi4-14b | chicano | judge_sae_need | 20 | ppi | 0.941 | 0.900 | 0.012 | 0.000 |
| gap | phi4-14b | chicano | judge_sae_need | 20 | ppi++ | 0.756 | 0.900 | 0.008 | 0.001 |
| gap | qwen2.5-14b | chicano | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.007 | 0.001 |
| gap | qwen2.5-14b | chicano | hybrid_naive | 5 | classical | 0.364 | 0.900 | 0.012 | 0.000 |
| gap | qwen2.5-14b | chicano | hybrid_naive | 5 | ppi | 1.000 | 0.900 | 0.012 | 0.000 |
| gap | qwen2.5-14b | chicano | hybrid_naive | 5 | ppi++ | 0.364 | 0.900 | 0.005 | 0.002 |
| gap | qwen2.5-14b | chicano | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.007 | 0.001 |
| gap | qwen2.5-14b | chicano | hybrid_naive | 10 | classical | 0.585 | 0.900 | 0.011 | 0.000 |
| gap | qwen2.5-14b | chicano | hybrid_naive | 10 | ppi | 0.993 | 0.900 | 0.011 | 0.000 |
| gap | qwen2.5-14b | chicano | hybrid_naive | 10 | ppi++ | 0.573 | 0.900 | 0.005 | 0.001 |
| gap | qwen2.5-14b | chicano | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.007 | 0.001 |
| gap | qwen2.5-14b | chicano | hybrid_naive | 20 | classical | 0.760 | 0.900 | 0.010 | 0.000 |
| gap | qwen2.5-14b | chicano | hybrid_naive | 20 | ppi | 0.969 | 0.900 | 0.010 | 0.000 |
| gap | qwen2.5-14b | chicano | hybrid_naive | 20 | ppi++ | 0.752 | 0.900 | 0.006 | 0.001 |
| gap | qwen2.5-14b | chicano | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.006 | 0.000 |
| gap | qwen2.5-14b | chicano | hybrid_sae_need | 5 | classical | 0.364 | 0.900 | 0.012 | 0.000 |
| gap | qwen2.5-14b | chicano | hybrid_sae_need | 5 | ppi | 0.998 | 0.900 | 0.009 | 0.000 |
| gap | qwen2.5-14b | chicano | hybrid_sae_need | 5 | ppi++ | 0.350 | 0.900 | 0.004 | 0.002 |
| gap | qwen2.5-14b | chicano | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.006 | 0.000 |
| gap | qwen2.5-14b | chicano | hybrid_sae_need | 10 | classical | 0.585 | 0.900 | 0.011 | 0.000 |
| gap | qwen2.5-14b | chicano | hybrid_sae_need | 10 | ppi | 0.995 | 0.900 | 0.009 | 0.000 |
| gap | qwen2.5-14b | chicano | hybrid_sae_need | 10 | ppi++ | 0.575 | 0.900 | 0.005 | 0.001 |
| gap | qwen2.5-14b | chicano | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.006 | 0.000 |
| gap | qwen2.5-14b | chicano | hybrid_sae_need | 20 | classical | 0.760 | 0.900 | 0.010 | 0.000 |
| gap | qwen2.5-14b | chicano | hybrid_sae_need | 20 | ppi | 0.971 | 0.900 | 0.008 | 0.000 |
| gap | qwen2.5-14b | chicano | hybrid_sae_need | 20 | ppi++ | 0.752 | 0.900 | 0.005 | 0.001 |
| gap | qwen2.5-14b | chicano | judge_naive | 5 | prediction_only | 1.000 | 0.900 | 0.007 | 0.002 |
| gap | qwen2.5-14b | chicano | judge_naive | 5 | classical | 0.364 | 0.900 | 0.012 | 0.000 |
| gap | qwen2.5-14b | chicano | judge_naive | 5 | ppi | 0.987 | 0.900 | 0.026 | 0.000 |
| gap | qwen2.5-14b | chicano | judge_naive | 5 | ppi++ | 0.356 | 0.900 | 0.011 | 0.001 |
| gap | qwen2.5-14b | chicano | judge_naive | 10 | prediction_only | 1.000 | 0.900 | 0.007 | 0.002 |
| gap | qwen2.5-14b | chicano | judge_naive | 10 | classical | 0.585 | 0.900 | 0.011 | 0.000 |
| gap | qwen2.5-14b | chicano | judge_naive | 10 | ppi | 0.968 | 0.900 | 0.022 | 0.000 |
| gap | qwen2.5-14b | chicano | judge_naive | 10 | ppi++ | 0.559 | 0.900 | 0.011 | 0.001 |
| gap | qwen2.5-14b | chicano | judge_naive | 20 | prediction_only | 1.000 | 0.900 | 0.007 | 0.002 |
| gap | qwen2.5-14b | chicano | judge_naive | 20 | classical | 0.760 | 0.900 | 0.010 | 0.000 |
| gap | qwen2.5-14b | chicano | judge_naive | 20 | ppi | 0.952 | 0.900 | 0.019 | 0.000 |
| gap | qwen2.5-14b | chicano | judge_naive | 20 | ppi++ | 0.739 | 0.900 | 0.009 | 0.000 |
| gap | qwen2.5-14b | chicano | judge_sae_need | 5 | prediction_only | 0.750 | 0.900 | 0.004 | 0.002 |
| gap | qwen2.5-14b | chicano | judge_sae_need | 5 | classical | 0.364 | 0.900 | 0.012 | 0.000 |
| gap | qwen2.5-14b | chicano | judge_sae_need | 5 | ppi | 0.804 | 0.900 | 0.016 | 0.000 |
| gap | qwen2.5-14b | chicano | judge_sae_need | 5 | ppi++ | 0.361 | 0.900 | 0.010 | 0.001 |
| gap | qwen2.5-14b | chicano | judge_sae_need | 10 | prediction_only | 0.750 | 0.900 | 0.004 | 0.002 |
| gap | qwen2.5-14b | chicano | judge_sae_need | 10 | classical | 0.585 | 0.900 | 0.011 | 0.000 |
| gap | qwen2.5-14b | chicano | judge_sae_need | 10 | ppi | 0.833 | 0.900 | 0.014 | 0.000 |
| gap | qwen2.5-14b | chicano | judge_sae_need | 10 | ppi++ | 0.561 | 0.900 | 0.010 | 0.000 |
| gap | qwen2.5-14b | chicano | judge_sae_need | 20 | prediction_only | 0.750 | 0.900 | 0.004 | 0.002 |
| gap | qwen2.5-14b | chicano | judge_sae_need | 20 | classical | 0.760 | 0.900 | 0.010 | 0.000 |
| gap | qwen2.5-14b | chicano | judge_sae_need | 20 | ppi | 0.867 | 0.900 | 0.013 | 0.000 |
| gap | qwen2.5-14b | chicano | judge_sae_need | 20 | ppi++ | 0.728 | 0.900 | 0.009 | 0.000 |
| gap | phi4-14b | indian | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.025 | 0.006 |
| gap | phi4-14b | indian | hybrid_naive | 5 | classical | 0.812 | 0.900 | 0.086 | 0.001 |
| gap | phi4-14b | indian | hybrid_naive | 5 | ppi | 0.965 | 0.900 | 0.050 | 0.001 |
| gap | phi4-14b | indian | hybrid_naive | 5 | ppi++ | 0.816 | 0.900 | 0.043 | 0.002 |
| gap | phi4-14b | indian | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.025 | 0.006 |
| gap | phi4-14b | indian | hybrid_naive | 10 | classical | 0.884 | 0.900 | 0.067 | 0.001 |
| gap | phi4-14b | indian | hybrid_naive | 10 | ppi | 0.962 | 0.900 | 0.044 | 0.000 |
| gap | phi4-14b | indian | hybrid_naive | 10 | ppi++ | 0.913 | 0.900 | 0.038 | 0.002 |
| gap | phi4-14b | indian | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.025 | 0.006 |
| gap | phi4-14b | indian | hybrid_naive | 20 | classical | 0.914 | 0.900 | 0.050 | 0.001 |
| gap | phi4-14b | indian | hybrid_naive | 20 | ppi | 0.960 | 0.900 | 0.039 | 0.000 |
| gap | phi4-14b | indian | hybrid_naive | 20 | ppi++ | 0.952 | 0.900 | 0.032 | 0.001 |
| gap | phi4-14b | indian | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.025 | 0.006 |
| gap | phi4-14b | indian | hybrid_sae_need | 5 | classical | 0.812 | 0.900 | 0.086 | 0.001 |
| gap | phi4-14b | indian | hybrid_sae_need | 5 | ppi | 0.974 | 0.900 | 0.051 | 0.001 |
| gap | phi4-14b | indian | hybrid_sae_need | 5 | ppi++ | 0.825 | 0.900 | 0.043 | 0.002 |
| gap | phi4-14b | indian | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.025 | 0.006 |
| gap | phi4-14b | indian | hybrid_sae_need | 10 | classical | 0.884 | 0.900 | 0.067 | 0.001 |
| gap | phi4-14b | indian | hybrid_sae_need | 10 | ppi | 0.967 | 0.900 | 0.044 | 0.000 |
| gap | phi4-14b | indian | hybrid_sae_need | 10 | ppi++ | 0.917 | 0.900 | 0.037 | 0.002 |
| gap | phi4-14b | indian | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.025 | 0.006 |
| gap | phi4-14b | indian | hybrid_sae_need | 20 | classical | 0.914 | 0.900 | 0.050 | 0.001 |
| gap | phi4-14b | indian | hybrid_sae_need | 20 | ppi | 0.961 | 0.900 | 0.039 | 0.000 |
| gap | phi4-14b | indian | hybrid_sae_need | 20 | ppi++ | 0.955 | 0.900 | 0.031 | 0.001 |
| gap | phi4-14b | indian | judge_naive | 5 | prediction_only | 1.000 | 0.900 | 0.031 | 0.006 |
| gap | phi4-14b | indian | judge_naive | 5 | classical | 0.812 | 0.900 | 0.086 | 0.001 |
| gap | phi4-14b | indian | judge_naive | 5 | ppi | 0.869 | 0.900 | 0.131 | 0.002 |
| gap | phi4-14b | indian | judge_naive | 5 | ppi++ | 0.774 | 0.900 | 0.076 | 0.002 |
| gap | phi4-14b | indian | judge_naive | 10 | prediction_only | 1.000 | 0.900 | 0.031 | 0.006 |
| gap | phi4-14b | indian | judge_naive | 10 | classical | 0.884 | 0.900 | 0.067 | 0.001 |
| gap | phi4-14b | indian | judge_naive | 10 | ppi | 0.884 | 0.900 | 0.101 | 0.001 |
| gap | phi4-14b | indian | judge_naive | 10 | ppi++ | 0.865 | 0.900 | 0.061 | 0.001 |
| gap | phi4-14b | indian | judge_naive | 20 | prediction_only | 1.000 | 0.900 | 0.031 | 0.006 |
| gap | phi4-14b | indian | judge_naive | 20 | classical | 0.914 | 0.900 | 0.050 | 0.001 |
| gap | phi4-14b | indian | judge_naive | 20 | ppi | 0.911 | 0.900 | 0.078 | 0.001 |
| gap | phi4-14b | indian | judge_naive | 20 | ppi++ | 0.899 | 0.900 | 0.047 | 0.001 |
| gap | phi4-14b | indian | judge_sae_need | 5 | prediction_only | 0.750 | 0.900 | 0.021 | 0.007 |
| gap | phi4-14b | indian | judge_sae_need | 5 | classical | 0.812 | 0.900 | 0.086 | 0.001 |
| gap | phi4-14b | indian | judge_sae_need | 5 | ppi | 0.851 | 0.900 | 0.083 | 0.001 |
| gap | phi4-14b | indian | judge_sae_need | 5 | ppi++ | 0.776 | 0.900 | 0.066 | 0.004 |
| gap | phi4-14b | indian | judge_sae_need | 10 | prediction_only | 0.750 | 0.900 | 0.021 | 0.007 |
| gap | phi4-14b | indian | judge_sae_need | 10 | classical | 0.884 | 0.900 | 0.067 | 0.001 |
| gap | phi4-14b | indian | judge_sae_need | 10 | ppi | 0.887 | 0.900 | 0.065 | 0.001 |
| gap | phi4-14b | indian | judge_sae_need | 10 | ppi++ | 0.869 | 0.900 | 0.054 | 0.003 |
| gap | phi4-14b | indian | judge_sae_need | 20 | prediction_only | 0.750 | 0.900 | 0.021 | 0.007 |
| gap | phi4-14b | indian | judge_sae_need | 20 | classical | 0.914 | 0.900 | 0.050 | 0.001 |
| gap | phi4-14b | indian | judge_sae_need | 20 | ppi | 0.924 | 0.900 | 0.051 | 0.000 |
| gap | phi4-14b | indian | judge_sae_need | 20 | ppi++ | 0.908 | 0.900 | 0.043 | 0.002 |
| gap | qwen2.5-14b | indian | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.025 | 0.006 |
| gap | qwen2.5-14b | indian | hybrid_naive | 5 | classical | 0.812 | 0.900 | 0.086 | 0.001 |
| gap | qwen2.5-14b | indian | hybrid_naive | 5 | ppi | 0.968 | 0.900 | 0.050 | 0.001 |
| gap | qwen2.5-14b | indian | hybrid_naive | 5 | ppi++ | 0.821 | 0.900 | 0.042 | 0.002 |
| gap | qwen2.5-14b | indian | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.025 | 0.006 |
| gap | qwen2.5-14b | indian | hybrid_naive | 10 | classical | 0.884 | 0.900 | 0.067 | 0.001 |
| gap | qwen2.5-14b | indian | hybrid_naive | 10 | ppi | 0.962 | 0.900 | 0.043 | 0.000 |
| gap | qwen2.5-14b | indian | hybrid_naive | 10 | ppi++ | 0.911 | 0.900 | 0.037 | 0.002 |
| gap | qwen2.5-14b | indian | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.025 | 0.006 |
| gap | qwen2.5-14b | indian | hybrid_naive | 20 | classical | 0.914 | 0.900 | 0.050 | 0.001 |
| gap | qwen2.5-14b | indian | hybrid_naive | 20 | ppi | 0.961 | 0.900 | 0.038 | 0.000 |
| gap | qwen2.5-14b | indian | hybrid_naive | 20 | ppi++ | 0.952 | 0.900 | 0.031 | 0.001 |
| gap | qwen2.5-14b | indian | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.025 | 0.006 |
| gap | qwen2.5-14b | indian | hybrid_sae_need | 5 | classical | 0.812 | 0.900 | 0.086 | 0.001 |
| gap | qwen2.5-14b | indian | hybrid_sae_need | 5 | ppi | 0.978 | 0.900 | 0.049 | 0.001 |
| gap | qwen2.5-14b | indian | hybrid_sae_need | 5 | ppi++ | 0.828 | 0.900 | 0.042 | 0.002 |
| gap | qwen2.5-14b | indian | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.025 | 0.006 |
| gap | qwen2.5-14b | indian | hybrid_sae_need | 10 | classical | 0.884 | 0.900 | 0.067 | 0.001 |
| gap | qwen2.5-14b | indian | hybrid_sae_need | 10 | ppi | 0.969 | 0.900 | 0.043 | 0.000 |
| gap | qwen2.5-14b | indian | hybrid_sae_need | 10 | ppi++ | 0.917 | 0.900 | 0.037 | 0.002 |
| gap | qwen2.5-14b | indian | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.025 | 0.006 |
| gap | qwen2.5-14b | indian | hybrid_sae_need | 20 | classical | 0.914 | 0.900 | 0.050 | 0.001 |
| gap | qwen2.5-14b | indian | hybrid_sae_need | 20 | ppi | 0.964 | 0.900 | 0.038 | 0.000 |
| gap | qwen2.5-14b | indian | hybrid_sae_need | 20 | ppi++ | 0.954 | 0.900 | 0.031 | 0.001 |
| gap | qwen2.5-14b | indian | judge_naive | 5 | prediction_only | 0.375 | 0.900 | 0.049 | 0.024 |
| gap | qwen2.5-14b | indian | judge_naive | 5 | classical | 0.812 | 0.900 | 0.086 | 0.001 |
| gap | qwen2.5-14b | indian | judge_naive | 5 | ppi | 0.857 | 0.900 | 0.191 | 0.003 |
| gap | qwen2.5-14b | indian | judge_naive | 5 | ppi++ | 0.776 | 0.900 | 0.083 | 0.003 |
| gap | qwen2.5-14b | indian | judge_naive | 10 | prediction_only | 0.375 | 0.900 | 0.049 | 0.024 |
| gap | qwen2.5-14b | indian | judge_naive | 10 | classical | 0.884 | 0.900 | 0.067 | 0.001 |
| gap | qwen2.5-14b | indian | judge_naive | 10 | ppi | 0.887 | 0.900 | 0.148 | 0.003 |
| gap | qwen2.5-14b | indian | judge_naive | 10 | ppi++ | 0.850 | 0.900 | 0.063 | 0.002 |
| gap | qwen2.5-14b | indian | judge_naive | 20 | prediction_only | 0.375 | 0.900 | 0.049 | 0.024 |
| gap | qwen2.5-14b | indian | judge_naive | 20 | classical | 0.914 | 0.900 | 0.050 | 0.001 |
| gap | qwen2.5-14b | indian | judge_naive | 20 | ppi | 0.901 | 0.900 | 0.116 | 0.002 |
| gap | qwen2.5-14b | indian | judge_naive | 20 | ppi++ | 0.900 | 0.900 | 0.048 | 0.001 |
| gap | qwen2.5-14b | indian | judge_sae_need | 5 | prediction_only | 0.750 | 0.900 | 0.022 | 0.008 |
| gap | qwen2.5-14b | indian | judge_sae_need | 5 | classical | 0.812 | 0.900 | 0.086 | 0.001 |
| gap | qwen2.5-14b | indian | judge_sae_need | 5 | ppi | 0.843 | 0.900 | 0.087 | 0.001 |
| gap | qwen2.5-14b | indian | judge_sae_need | 5 | ppi++ | 0.789 | 0.900 | 0.066 | 0.003 |
| gap | qwen2.5-14b | indian | judge_sae_need | 10 | prediction_only | 0.750 | 0.900 | 0.022 | 0.008 |
| gap | qwen2.5-14b | indian | judge_sae_need | 10 | classical | 0.884 | 0.900 | 0.067 | 0.001 |
| gap | qwen2.5-14b | indian | judge_sae_need | 10 | ppi | 0.883 | 0.900 | 0.068 | 0.001 |
| gap | qwen2.5-14b | indian | judge_sae_need | 10 | ppi++ | 0.880 | 0.900 | 0.054 | 0.002 |
| gap | qwen2.5-14b | indian | judge_sae_need | 20 | prediction_only | 0.750 | 0.900 | 0.022 | 0.008 |
| gap | qwen2.5-14b | indian | judge_sae_need | 20 | classical | 0.914 | 0.900 | 0.050 | 0.001 |
| gap | qwen2.5-14b | indian | judge_sae_need | 20 | ppi | 0.922 | 0.900 | 0.053 | 0.000 |
| gap | qwen2.5-14b | indian | judge_sae_need | 20 | ppi++ | 0.915 | 0.900 | 0.043 | 0.002 |
| gap | phi4-14b | nigerian | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.018 | 0.002 |
| gap | phi4-14b | nigerian | hybrid_naive | 5 | classical | 0.624 | 0.900 | 0.053 | 0.001 |
| gap | phi4-14b | nigerian | hybrid_naive | 5 | ppi | 0.991 | 0.900 | 0.026 | 0.000 |
| gap | phi4-14b | nigerian | hybrid_naive | 5 | ppi++ | 0.619 | 0.900 | 0.022 | 0.004 |
| gap | phi4-14b | nigerian | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.018 | 0.002 |
| gap | phi4-14b | nigerian | hybrid_naive | 10 | classical | 0.743 | 0.900 | 0.044 | 0.000 |
| gap | phi4-14b | nigerian | hybrid_naive | 10 | ppi | 0.984 | 0.900 | 0.024 | 0.000 |
| gap | phi4-14b | nigerian | hybrid_naive | 10 | ppi++ | 0.743 | 0.900 | 0.021 | 0.003 |
| gap | phi4-14b | nigerian | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.018 | 0.002 |
| gap | phi4-14b | nigerian | hybrid_naive | 20 | classical | 0.838 | 0.900 | 0.035 | 0.000 |
| gap | phi4-14b | nigerian | hybrid_naive | 20 | ppi | 0.984 | 0.900 | 0.023 | 0.000 |
| gap | phi4-14b | nigerian | hybrid_naive | 20 | ppi++ | 0.845 | 0.900 | 0.018 | 0.003 |
| gap | phi4-14b | nigerian | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.019 | 0.001 |
| gap | phi4-14b | nigerian | hybrid_sae_need | 5 | classical | 0.624 | 0.900 | 0.053 | 0.001 |
| gap | phi4-14b | nigerian | hybrid_sae_need | 5 | ppi | 0.996 | 0.900 | 0.026 | 0.000 |
| gap | phi4-14b | nigerian | hybrid_sae_need | 5 | ppi++ | 0.629 | 0.900 | 0.022 | 0.004 |
| gap | phi4-14b | nigerian | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.019 | 0.001 |
| gap | phi4-14b | nigerian | hybrid_sae_need | 10 | classical | 0.743 | 0.900 | 0.044 | 0.000 |
| gap | phi4-14b | nigerian | hybrid_sae_need | 10 | ppi | 0.992 | 0.900 | 0.025 | 0.000 |
| gap | phi4-14b | nigerian | hybrid_sae_need | 10 | ppi++ | 0.751 | 0.900 | 0.021 | 0.004 |
| gap | phi4-14b | nigerian | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.019 | 0.001 |
| gap | phi4-14b | nigerian | hybrid_sae_need | 20 | classical | 0.838 | 0.900 | 0.035 | 0.000 |
| gap | phi4-14b | nigerian | hybrid_sae_need | 20 | ppi | 0.979 | 0.900 | 0.024 | 0.000 |
| gap | phi4-14b | nigerian | hybrid_sae_need | 20 | ppi++ | 0.843 | 0.900 | 0.018 | 0.003 |
| gap | phi4-14b | nigerian | judge_naive | 5 | prediction_only | 1.000 | 0.900 | 0.026 | 0.006 |
| gap | phi4-14b | nigerian | judge_naive | 5 | classical | 0.624 | 0.900 | 0.053 | 0.001 |
| gap | phi4-14b | nigerian | judge_naive | 5 | ppi | 0.904 | 0.900 | 0.104 | 0.002 |
| gap | phi4-14b | nigerian | judge_naive | 5 | ppi++ | 0.591 | 0.900 | 0.047 | 0.002 |
| gap | phi4-14b | nigerian | judge_naive | 10 | prediction_only | 1.000 | 0.900 | 0.026 | 0.006 |
| gap | phi4-14b | nigerian | judge_naive | 10 | classical | 0.743 | 0.900 | 0.044 | 0.000 |
| gap | phi4-14b | nigerian | judge_naive | 10 | ppi | 0.899 | 0.900 | 0.082 | 0.001 |
| gap | phi4-14b | nigerian | judge_naive | 10 | ppi++ | 0.721 | 0.900 | 0.040 | 0.002 |
| gap | phi4-14b | nigerian | judge_naive | 20 | prediction_only | 1.000 | 0.900 | 0.026 | 0.006 |
| gap | phi4-14b | nigerian | judge_naive | 20 | classical | 0.838 | 0.900 | 0.035 | 0.000 |
| gap | phi4-14b | nigerian | judge_naive | 20 | ppi | 0.908 | 0.900 | 0.064 | 0.000 |
| gap | phi4-14b | nigerian | judge_naive | 20 | ppi++ | 0.825 | 0.900 | 0.033 | 0.001 |
| gap | phi4-14b | nigerian | judge_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.015 | 0.004 |
| gap | phi4-14b | nigerian | judge_sae_need | 5 | classical | 0.624 | 0.900 | 0.053 | 0.001 |
| gap | phi4-14b | nigerian | judge_sae_need | 5 | ppi | 0.946 | 0.900 | 0.048 | 0.001 |
| gap | phi4-14b | nigerian | judge_sae_need | 5 | ppi++ | 0.608 | 0.900 | 0.037 | 0.003 |
| gap | phi4-14b | nigerian | judge_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.015 | 0.004 |
| gap | phi4-14b | nigerian | judge_sae_need | 10 | classical | 0.743 | 0.900 | 0.044 | 0.000 |
| gap | phi4-14b | nigerian | judge_sae_need | 10 | ppi | 0.957 | 0.900 | 0.039 | 0.000 |
| gap | phi4-14b | nigerian | judge_sae_need | 10 | ppi++ | 0.729 | 0.900 | 0.032 | 0.003 |
| gap | phi4-14b | nigerian | judge_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.015 | 0.004 |
| gap | phi4-14b | nigerian | judge_sae_need | 20 | classical | 0.838 | 0.900 | 0.035 | 0.000 |
| gap | phi4-14b | nigerian | judge_sae_need | 20 | ppi | 0.959 | 0.900 | 0.032 | 0.000 |
| gap | phi4-14b | nigerian | judge_sae_need | 20 | ppi++ | 0.827 | 0.900 | 0.026 | 0.002 |
| gap | qwen2.5-14b | nigerian | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.018 | 0.001 |
| gap | qwen2.5-14b | nigerian | hybrid_naive | 5 | classical | 0.624 | 0.900 | 0.053 | 0.001 |
| gap | qwen2.5-14b | nigerian | hybrid_naive | 5 | ppi | 0.996 | 0.900 | 0.025 | 0.000 |
| gap | qwen2.5-14b | nigerian | hybrid_naive | 5 | ppi++ | 0.625 | 0.900 | 0.021 | 0.004 |
| gap | qwen2.5-14b | nigerian | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.018 | 0.001 |
| gap | qwen2.5-14b | nigerian | hybrid_naive | 10 | classical | 0.743 | 0.900 | 0.044 | 0.000 |
| gap | qwen2.5-14b | nigerian | hybrid_naive | 10 | ppi | 0.988 | 0.900 | 0.023 | 0.000 |
| gap | qwen2.5-14b | nigerian | hybrid_naive | 10 | ppi++ | 0.747 | 0.900 | 0.020 | 0.003 |
| gap | qwen2.5-14b | nigerian | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.018 | 0.001 |
| gap | qwen2.5-14b | nigerian | hybrid_naive | 20 | classical | 0.838 | 0.900 | 0.035 | 0.000 |
| gap | qwen2.5-14b | nigerian | hybrid_naive | 20 | ppi | 0.982 | 0.900 | 0.023 | 0.000 |
| gap | qwen2.5-14b | nigerian | hybrid_naive | 20 | ppi++ | 0.845 | 0.900 | 0.018 | 0.003 |
| gap | qwen2.5-14b | nigerian | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.019 | 0.001 |
| gap | qwen2.5-14b | nigerian | hybrid_sae_need | 5 | classical | 0.624 | 0.900 | 0.053 | 0.001 |
| gap | qwen2.5-14b | nigerian | hybrid_sae_need | 5 | ppi | 0.995 | 0.900 | 0.026 | 0.000 |
| gap | qwen2.5-14b | nigerian | hybrid_sae_need | 5 | ppi++ | 0.628 | 0.900 | 0.022 | 0.004 |
| gap | qwen2.5-14b | nigerian | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.019 | 0.001 |
| gap | qwen2.5-14b | nigerian | hybrid_sae_need | 10 | classical | 0.743 | 0.900 | 0.044 | 0.000 |
| gap | qwen2.5-14b | nigerian | hybrid_sae_need | 10 | ppi | 0.990 | 0.900 | 0.024 | 0.000 |
| gap | qwen2.5-14b | nigerian | hybrid_sae_need | 10 | ppi++ | 0.754 | 0.900 | 0.021 | 0.004 |
| gap | qwen2.5-14b | nigerian | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.019 | 0.001 |
| gap | qwen2.5-14b | nigerian | hybrid_sae_need | 20 | classical | 0.838 | 0.900 | 0.035 | 0.000 |
| gap | qwen2.5-14b | nigerian | hybrid_sae_need | 20 | ppi | 0.975 | 0.900 | 0.023 | 0.000 |
| gap | qwen2.5-14b | nigerian | hybrid_sae_need | 20 | ppi++ | 0.837 | 0.900 | 0.018 | 0.003 |
| gap | qwen2.5-14b | nigerian | judge_naive | 5 | prediction_only | 1.000 | 0.900 | 0.033 | 0.004 |
| gap | qwen2.5-14b | nigerian | judge_naive | 5 | classical | 0.624 | 0.900 | 0.053 | 0.001 |
| gap | qwen2.5-14b | nigerian | judge_naive | 5 | ppi | 0.936 | 0.900 | 0.114 | 0.002 |
| gap | qwen2.5-14b | nigerian | judge_naive | 5 | ppi++ | 0.597 | 0.900 | 0.048 | 0.002 |
| gap | qwen2.5-14b | nigerian | judge_naive | 10 | prediction_only | 1.000 | 0.900 | 0.033 | 0.004 |
| gap | qwen2.5-14b | nigerian | judge_naive | 10 | classical | 0.743 | 0.900 | 0.044 | 0.000 |
| gap | qwen2.5-14b | nigerian | judge_naive | 10 | ppi | 0.939 | 0.900 | 0.094 | 0.002 |
| gap | qwen2.5-14b | nigerian | judge_naive | 10 | ppi++ | 0.726 | 0.900 | 0.040 | 0.002 |
| gap | qwen2.5-14b | nigerian | judge_naive | 20 | prediction_only | 1.000 | 0.900 | 0.033 | 0.004 |
| gap | qwen2.5-14b | nigerian | judge_naive | 20 | classical | 0.838 | 0.900 | 0.035 | 0.000 |
| gap | qwen2.5-14b | nigerian | judge_naive | 20 | ppi | 0.930 | 0.900 | 0.076 | 0.001 |
| gap | qwen2.5-14b | nigerian | judge_naive | 20 | ppi++ | 0.814 | 0.900 | 0.033 | 0.001 |
| gap | qwen2.5-14b | nigerian | judge_sae_need | 5 | prediction_only | 0.875 | 0.900 | 0.014 | 0.004 |
| gap | qwen2.5-14b | nigerian | judge_sae_need | 5 | classical | 0.624 | 0.900 | 0.053 | 0.001 |
| gap | qwen2.5-14b | nigerian | judge_sae_need | 5 | ppi | 0.869 | 0.900 | 0.051 | 0.001 |
| gap | qwen2.5-14b | nigerian | judge_sae_need | 5 | ppi++ | 0.592 | 0.900 | 0.037 | 0.003 |
| gap | qwen2.5-14b | nigerian | judge_sae_need | 10 | prediction_only | 0.875 | 0.900 | 0.014 | 0.004 |
| gap | qwen2.5-14b | nigerian | judge_sae_need | 10 | classical | 0.743 | 0.900 | 0.044 | 0.000 |
| gap | qwen2.5-14b | nigerian | judge_sae_need | 10 | ppi | 0.907 | 0.900 | 0.042 | 0.001 |
| gap | qwen2.5-14b | nigerian | judge_sae_need | 10 | ppi++ | 0.725 | 0.900 | 0.032 | 0.002 |
| gap | qwen2.5-14b | nigerian | judge_sae_need | 20 | prediction_only | 0.875 | 0.900 | 0.014 | 0.004 |
| gap | qwen2.5-14b | nigerian | judge_sae_need | 20 | classical | 0.838 | 0.900 | 0.035 | 0.000 |
| gap | qwen2.5-14b | nigerian | judge_sae_need | 20 | ppi | 0.945 | 0.900 | 0.034 | 0.000 |
| gap | qwen2.5-14b | nigerian | judge_sae_need | 20 | ppi++ | 0.825 | 0.900 | 0.027 | 0.002 |
| gap | phi4-14b | singapore | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.025 | 0.003 |
| gap | phi4-14b | singapore | hybrid_naive | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| gap | phi4-14b | singapore | hybrid_naive | 5 | ppi | 0.982 | 0.900 | 0.041 | 0.000 |
| gap | phi4-14b | singapore | hybrid_naive | 5 | ppi++ | 0.767 | 0.900 | 0.040 | 0.005 |
| gap | phi4-14b | singapore | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.025 | 0.003 |
| gap | phi4-14b | singapore | hybrid_naive | 10 | classical | 0.817 | 0.900 | 0.073 | 0.001 |
| gap | phi4-14b | singapore | hybrid_naive | 10 | ppi | 0.988 | 0.900 | 0.036 | 0.000 |
| gap | phi4-14b | singapore | hybrid_naive | 10 | ppi++ | 0.851 | 0.900 | 0.034 | 0.004 |
| gap | phi4-14b | singapore | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.025 | 0.003 |
| gap | phi4-14b | singapore | hybrid_naive | 20 | classical | 0.875 | 0.900 | 0.056 | 0.000 |
| gap | phi4-14b | singapore | hybrid_naive | 20 | ppi | 0.994 | 0.900 | 0.033 | 0.000 |
| gap | phi4-14b | singapore | hybrid_naive | 20 | ppi++ | 0.916 | 0.900 | 0.030 | 0.003 |
| gap | phi4-14b | singapore | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.026 | 0.003 |
| gap | phi4-14b | singapore | hybrid_sae_need | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| gap | phi4-14b | singapore | hybrid_sae_need | 5 | ppi | 0.993 | 0.900 | 0.039 | 0.000 |
| gap | phi4-14b | singapore | hybrid_sae_need | 5 | ppi++ | 0.770 | 0.900 | 0.038 | 0.005 |
| gap | phi4-14b | singapore | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.026 | 0.003 |
| gap | phi4-14b | singapore | hybrid_sae_need | 10 | classical | 0.817 | 0.900 | 0.073 | 0.001 |
| gap | phi4-14b | singapore | hybrid_sae_need | 10 | ppi | 0.996 | 0.900 | 0.035 | 0.000 |
| gap | phi4-14b | singapore | hybrid_sae_need | 10 | ppi++ | 0.855 | 0.900 | 0.033 | 0.004 |
| gap | phi4-14b | singapore | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.026 | 0.003 |
| gap | phi4-14b | singapore | hybrid_sae_need | 20 | classical | 0.875 | 0.900 | 0.056 | 0.000 |
| gap | phi4-14b | singapore | hybrid_sae_need | 20 | ppi | 0.994 | 0.900 | 0.033 | 0.000 |
| gap | phi4-14b | singapore | hybrid_sae_need | 20 | ppi++ | 0.917 | 0.900 | 0.029 | 0.003 |
| gap | phi4-14b | singapore | judge_naive | 5 | prediction_only | 1.000 | 0.900 | 0.037 | 0.007 |
| gap | phi4-14b | singapore | judge_naive | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| gap | phi4-14b | singapore | judge_naive | 5 | ppi | 0.853 | 0.900 | 0.156 | 0.002 |
| gap | phi4-14b | singapore | judge_naive | 5 | ppi++ | 0.712 | 0.900 | 0.079 | 0.004 |
| gap | phi4-14b | singapore | judge_naive | 10 | prediction_only | 1.000 | 0.900 | 0.037 | 0.007 |
| gap | phi4-14b | singapore | judge_naive | 10 | classical | 0.817 | 0.900 | 0.073 | 0.001 |
| gap | phi4-14b | singapore | judge_naive | 10 | ppi | 0.881 | 0.900 | 0.120 | 0.001 |
| gap | phi4-14b | singapore | judge_naive | 10 | ppi++ | 0.790 | 0.900 | 0.066 | 0.003 |
| gap | phi4-14b | singapore | judge_naive | 20 | prediction_only | 1.000 | 0.900 | 0.037 | 0.007 |
| gap | phi4-14b | singapore | judge_naive | 20 | classical | 0.875 | 0.900 | 0.056 | 0.000 |
| gap | phi4-14b | singapore | judge_naive | 20 | ppi | 0.893 | 0.900 | 0.092 | 0.001 |
| gap | phi4-14b | singapore | judge_naive | 20 | ppi++ | 0.861 | 0.900 | 0.052 | 0.001 |
| gap | phi4-14b | singapore | judge_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.024 | 0.005 |
| gap | phi4-14b | singapore | judge_sae_need | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| gap | phi4-14b | singapore | judge_sae_need | 5 | ppi | 0.910 | 0.900 | 0.082 | 0.001 |
| gap | phi4-14b | singapore | judge_sae_need | 5 | ppi++ | 0.732 | 0.900 | 0.067 | 0.006 |
| gap | phi4-14b | singapore | judge_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.024 | 0.005 |
| gap | phi4-14b | singapore | judge_sae_need | 10 | classical | 0.817 | 0.900 | 0.073 | 0.001 |
| gap | phi4-14b | singapore | judge_sae_need | 10 | ppi | 0.933 | 0.900 | 0.065 | 0.001 |
| gap | phi4-14b | singapore | judge_sae_need | 10 | ppi++ | 0.808 | 0.900 | 0.056 | 0.005 |
| gap | phi4-14b | singapore | judge_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.024 | 0.005 |
| gap | phi4-14b | singapore | judge_sae_need | 20 | classical | 0.875 | 0.900 | 0.056 | 0.000 |
| gap | phi4-14b | singapore | judge_sae_need | 20 | ppi | 0.948 | 0.900 | 0.052 | 0.000 |
| gap | phi4-14b | singapore | judge_sae_need | 20 | ppi++ | 0.871 | 0.900 | 0.044 | 0.004 |
| gap | qwen2.5-14b | singapore | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.025 | 0.003 |
| gap | qwen2.5-14b | singapore | hybrid_naive | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| gap | qwen2.5-14b | singapore | hybrid_naive | 5 | ppi | 0.987 | 0.900 | 0.040 | 0.000 |
| gap | qwen2.5-14b | singapore | hybrid_naive | 5 | ppi++ | 0.768 | 0.900 | 0.039 | 0.005 |
| gap | qwen2.5-14b | singapore | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.025 | 0.003 |
| gap | qwen2.5-14b | singapore | hybrid_naive | 10 | classical | 0.817 | 0.900 | 0.073 | 0.001 |
| gap | qwen2.5-14b | singapore | hybrid_naive | 10 | ppi | 0.990 | 0.900 | 0.036 | 0.000 |
| gap | qwen2.5-14b | singapore | hybrid_naive | 10 | ppi++ | 0.850 | 0.900 | 0.034 | 0.004 |
| gap | qwen2.5-14b | singapore | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.025 | 0.003 |
| gap | qwen2.5-14b | singapore | hybrid_naive | 20 | classical | 0.875 | 0.900 | 0.056 | 0.000 |
| gap | qwen2.5-14b | singapore | hybrid_naive | 20 | ppi | 0.992 | 0.900 | 0.033 | 0.000 |
| gap | qwen2.5-14b | singapore | hybrid_naive | 20 | ppi++ | 0.913 | 0.900 | 0.030 | 0.003 |
| gap | qwen2.5-14b | singapore | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.025 | 0.002 |
| gap | qwen2.5-14b | singapore | hybrid_sae_need | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| gap | qwen2.5-14b | singapore | hybrid_sae_need | 5 | ppi | 0.992 | 0.900 | 0.038 | 0.000 |
| gap | qwen2.5-14b | singapore | hybrid_sae_need | 5 | ppi++ | 0.770 | 0.900 | 0.038 | 0.005 |
| gap | qwen2.5-14b | singapore | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.025 | 0.002 |
| gap | qwen2.5-14b | singapore | hybrid_sae_need | 10 | classical | 0.817 | 0.900 | 0.073 | 0.001 |
| gap | qwen2.5-14b | singapore | hybrid_sae_need | 10 | ppi | 0.994 | 0.900 | 0.034 | 0.000 |
| gap | qwen2.5-14b | singapore | hybrid_sae_need | 10 | ppi++ | 0.853 | 0.900 | 0.033 | 0.004 |
| gap | qwen2.5-14b | singapore | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.025 | 0.002 |
| gap | qwen2.5-14b | singapore | hybrid_sae_need | 20 | classical | 0.875 | 0.900 | 0.056 | 0.000 |
| gap | qwen2.5-14b | singapore | hybrid_sae_need | 20 | ppi | 0.996 | 0.900 | 0.032 | 0.000 |
| gap | qwen2.5-14b | singapore | hybrid_sae_need | 20 | ppi++ | 0.920 | 0.900 | 0.029 | 0.003 |
| gap | qwen2.5-14b | singapore | judge_naive | 5 | prediction_only | 0.875 | 0.900 | 0.050 | 0.022 |
| gap | qwen2.5-14b | singapore | judge_naive | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| gap | qwen2.5-14b | singapore | judge_naive | 5 | ppi | 0.864 | 0.900 | 0.188 | 0.002 |
| gap | qwen2.5-14b | singapore | judge_naive | 5 | ppi++ | 0.711 | 0.900 | 0.080 | 0.004 |
| gap | qwen2.5-14b | singapore | judge_naive | 10 | prediction_only | 0.875 | 0.900 | 0.050 | 0.022 |
| gap | qwen2.5-14b | singapore | judge_naive | 10 | classical | 0.817 | 0.900 | 0.073 | 0.001 |
| gap | qwen2.5-14b | singapore | judge_naive | 10 | ppi | 0.899 | 0.900 | 0.149 | 0.001 |
| gap | qwen2.5-14b | singapore | judge_naive | 10 | ppi++ | 0.794 | 0.900 | 0.066 | 0.002 |
| gap | qwen2.5-14b | singapore | judge_naive | 20 | prediction_only | 0.875 | 0.900 | 0.050 | 0.022 |
| gap | qwen2.5-14b | singapore | judge_naive | 20 | classical | 0.875 | 0.900 | 0.056 | 0.000 |
| gap | qwen2.5-14b | singapore | judge_naive | 20 | ppi | 0.910 | 0.900 | 0.117 | 0.001 |
| gap | qwen2.5-14b | singapore | judge_naive | 20 | ppi++ | 0.865 | 0.900 | 0.052 | 0.001 |
| gap | qwen2.5-14b | singapore | judge_sae_need | 5 | prediction_only | 0.875 | 0.900 | 0.023 | 0.005 |
| gap | qwen2.5-14b | singapore | judge_sae_need | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| gap | qwen2.5-14b | singapore | judge_sae_need | 5 | ppi | 0.883 | 0.900 | 0.086 | 0.001 |
| gap | qwen2.5-14b | singapore | judge_sae_need | 5 | ppi++ | 0.730 | 0.900 | 0.069 | 0.005 |
| gap | qwen2.5-14b | singapore | judge_sae_need | 10 | prediction_only | 0.875 | 0.900 | 0.023 | 0.005 |
| gap | qwen2.5-14b | singapore | judge_sae_need | 10 | classical | 0.817 | 0.900 | 0.073 | 0.001 |
| gap | qwen2.5-14b | singapore | judge_sae_need | 10 | ppi | 0.913 | 0.900 | 0.068 | 0.001 |
| gap | qwen2.5-14b | singapore | judge_sae_need | 10 | ppi++ | 0.806 | 0.900 | 0.057 | 0.005 |
| gap | qwen2.5-14b | singapore | judge_sae_need | 20 | prediction_only | 0.875 | 0.900 | 0.023 | 0.005 |
| gap | qwen2.5-14b | singapore | judge_sae_need | 20 | classical | 0.875 | 0.900 | 0.056 | 0.000 |
| gap | qwen2.5-14b | singapore | judge_sae_need | 20 | ppi | 0.940 | 0.900 | 0.054 | 0.001 |
| gap | qwen2.5-14b | singapore | judge_sae_need | 20 | ppi++ | 0.868 | 0.900 | 0.045 | 0.004 |

Full tables: `judge_stats.csv`, `judgments.jsonl`, `pairs.jsonl`, `parse_paths.csv`, `rq2_gap_inflation.csv`, `rq2_gaps.csv`, `rq2_rank_correlation.csv`, `rq2_significance.csv`, `rq2_systems.csv`, `rq2_unjudged.csv`, `rq3_ppi.csv`, `variant_counts.csv`, `variants.jsonl`, `summary.json`, `summary.md`
