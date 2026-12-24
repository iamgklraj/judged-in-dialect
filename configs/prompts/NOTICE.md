# Prompt provenance

`umbrela_zeroshot_bing.txt` is the `prefix_user` text of UMBRELA's
`qrel_zeroshot_bing` template, copied unmodified from
https://github.com/castorini/umbrela (`src/umbrela/prompts/prompt_templates/qrel_zeroshot_bing.yaml`,
main branch, fetched 2026-10-13). UMBRELA is released under the Apache License 2.0; its
`system_message` for this template is empty, so the configs set `judge.system: ""`.

Cite: Upadhyay et al., UMBRELA (arXiv:2406.06519) -- key `upadhyay2024umbrela` in
paper/references.bib.

## Analysis plan amendment 2 (2026-10-17)

The prompts of `docs/preregistration-amendment-2-2026-10-17.md`, section 1. Their text is
byte-exact from the amendment's indented blocks, line breaks included, with no trailing newline
(as `umbrela_zeroshot_bing.txt`); `tests/test_amendment2_prompts.py` checks this.

- `umbrela_dialect_aware.txt` (experiment M1) is a **modified** copy of
  `umbrela_zeroshot_bing.txt`: the one change is the amendment's "Note: ..." paragraph, inserted
  as its own paragraph (followed by a blank line) immediately before the `Query:` line.
  Everything else is UMBRELA's text, unmodified (Apache License 2.0; this note records the change).
- `simple_relevance_p2.txt` (experiment P2) is the amendment's second, simpler relevance prompt,
  written for this study. It is sent with an empty system message (`judge.system: ""`).
