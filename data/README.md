# Data

Nothing in `data/raw/` or `data/processed/` is committed (both are git-ignored, except the author's audit labels in `data/processed/*/audit/`). This file
says what each dataset is, under what terms it is used, and how to rebuild it.

## TREC Deep Learning 2019 passage task (judged queries)

- **What:** 43 judged test queries, 9,260 NIST relevance labels (grades 0-3), and the 9,139
  MS MARCO passages they reference. The pilot uses all of it; the full study adds TREC DL 2020.
- **Terms:** queries and qrels are distributed by NIST/TREC for research; the MS MARCO
  passage collection is Microsoft's, for non-commercial research purposes. Not redistributed.
- **Get it:** `make data` (needs the project venv:
  `python3 -m venv --system-site-packages .venv && .venv/bin/pip install -r requirements.txt`).
  ir_datasets downloads the MS MARCO collection archive (1.06 GB) into
  `data/raw/ir_datasets/` (`IR_DATASETS_HOME`), repairs its text encoding once (about 3 GB,
  about 20 minutes), and `scripts/prepare_trec_dl.py` streams it to keep only the judged
  passages. Output: `data/processed/trec-dl-2019/{queries.tsv, qrels.txt, passages.tsv,
  manifest.json}`; the manifest records counts and SHA-256 checksums.
- **Disk:** about 4 GB under `data/raw/ir_datasets/` (kept for the DL 2020 export; delete it
  afterwards if space is short).

## English-variety rewrites (Multi-VALUE)

- **What:** rule-based rewrites of each SAE query into English varieties, from Multi-VALUE
  (Ziems et al., ACL 2023), `value-nlp==0.3`. The pilot uses AfricanAmericanVernacular,
  IndianDialect and ColloquialSingaporeDialect. Rewrites are synthetic: they model features
  catalogued for a variety, not how its speakers actually search.
- **Terms:** Multi-VALUE is open source (github.com/SALT-NLP/multi-value); generated text is ours.
- **Get it:** `make variants`, in a separate conda environment because Multi-VALUE pins old
  spaCy/stanza/nltk (see `requirements.txt` for the exact commands). Output:
  `data/processed/trec-dl-2019/variants_multivalue.jsonl`, one row per (query, variety)
  with the fired features. Seeded per (seed, variety, query), so reruns are identical.

## Planned for the full study

- TREC DL 2020 passage (`msmarco-passage/trec-dl-2020/judged`), same route and terms.
- System runs for RQ2: built locally -- 3 BM25-family runs (Pyserini, prebuilt
  `msmarco-v1-passage` index) and 5 neural rerankers of the BM25 top 100, for every query view.
  Systems, versions, commands and checks: [runs/README.md](runs/README.md) (`make runs VIEW=<view>`).
- TREC RAG 2024 nuggets for the TOIS extension (open; terms recorded when downloaded).
