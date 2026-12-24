# Who labelled audit.csv

Labelled on 2026-10-14 by Claude (claude-opus-5-5, the coding assistant in Claude Code), at the
author's request ("you take care of it"). It is **not a human audit**, and the paper must say
so.

- **What the labeller saw.** Only `original_query` and `rewritten_query`, item by item. It did
  not see `audit_key.json`, which gives the variety of each item, or any judge label.
- **What the labeller knew.** Before labelling it knew one fact from `llm_filter.jsonl`: the
  LLM filter (mistral-nemo:12b) kept all 50 items. It did not know the lexical filter's
  per-item decisions.
- **Rule.** README.md's rule was applied as follows:
  - Dialect grammar, inflection, word order and nonce forms count as `yes` when the
    original need is still recoverable.
  - `no` when the question itself changed: a tense shift that changes the asked-for event,
    or a lost or replaced wh-word.
  - `unsure` when a key entity is scrambled beyond telling.
- **Result.** 47 yes, 2 no, 1 unsure, with a one-line reason per item in `notes`.
