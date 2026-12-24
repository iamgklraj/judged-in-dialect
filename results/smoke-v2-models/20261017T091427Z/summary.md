# Smoke test: OLMo 2 paraphrases and the gpt-oss-20b judge

OLMo calls: 0 of 8; gpt-oss calls: 6 of 6.


## gpt-oss-20b (settings of configs/full_rq1_v2.yaml, parse retries off)

| query | grade | max_tokens | status | label | latency s | tokens out | finish | reasoning chars |
|---|---|---|---|---|---|---|---|---|
| who is robert gray | 3 | 1024 | ok | 3 | 12.1695 | 64 | stop | 213 |
| cost of interior concrete flooring | 2 | 1024 | ok | 3 | 1.3537 | 45 | stop | 132 |
| why did the us volunterilay enter ww1 | 1 | 1024 | ok | 1 | 2.076 | 81 | stop | 327 |
| who formed the commonwealth of independent states | 0 | 1024 | ok | 0 | 1.3209 | 48 | stop | 132 |
| what-all wifi vs bluetooth | 3 | 1024 | ok | 3 | 1.4376 | 54 | stop | 159 |
| who is robert gray | 3 | 64 | ok | 3 | 1.7356 | 64 | stop | 213 |

## OLMo 2 paraphrases (temperature 0.7)

| query | seed | paraphrase | latency s |
|---|---|---|---|
| who is robert gray | 0 | who is robert gray | 0.0 |
| who is robert gray | 1 | biography of actor robert gray | 0.0 |
| cost of interior concrete flooring | 0 | expense of installing concrete flooring inside a home | 0.0 |
| cost of interior concrete flooring | 1 | how much does an interior concrete floor cost | 0.0 |
| why did the us volunterilay enter ww1 | 0 | why did american volunteers enlist in world war i | 0.0 |
| why did the us volunterilay enter ww1 | 1 | when and why did the united states voluntarily participate in world war i | 0.0 |
| who formed the commonwealth of independent states | 0 | when was the commonwealth of independent states established | 0.0 |
| who formed the commonwealth of independent states | 1 | what group established the commonwealth of independent states | 0.0 |
