# Amendment 2: how it was implemented (p01), 2026-10-17

Written on 2026-10-17 at about 07:00 EDT. It belongs with
`preregistration-amendment-2-2026-10-17.md`. No M1, M2 or P2 label and no normalization existed
when it was written; those jobs had not started. Nothing has been seen beyond amendment 1 §0 and
the implementation notes of amendment 1, including their erratum and their disclosure of the
RQ2 exposure.

## Inputs and items

- **Prompts.** Copied byte-exact from the amendment, as checked by tests:
  - `configs/prompts/umbrela_dialect_aware.txt` (M1). The informed-judge paragraph is its own
    paragraph, with a blank line before `Query:`.
  - `configs/prompts/simple_relevance_p2.txt` (P2).
  - The normalization prompt, in `scripts/make_normalized.py`.
- **Items.** No single-feature ablations.
  - M1 and M2 judge the original queries, the six varieties and the six `ctrl:*` views.
  - P2 adds the `null` view.
  - M2 normalizes the originals, the variety rewrites and the controls; ablations and null are not
    normalized.
- **Normalization cleaning:**
  - the first non-empty line of the reply is used;
  - a matching pair of straight or curly quotes at both ends is stripped, repeatedly;
  - runs of whitespace collapse to one space, as queries.tsv stores text;
  - an empty result keeps the input;
  - nothing else is changed, so a reply like `Query: ...` is kept and counted.

  "Unchanged" means the same case-insensitive tokens; exact identity is recorded separately.
- **Parsing.** Amendment 1's parser and single retry are unchanged. P2 replies like "Answer: N",
  "N", "N." and "**N**" parse on the first attempt. "Answer: N." and "The answer is N." fail the
  first parse and go to the retry, whose reminder asks for "##final score: N". Parse paths are
  reported per condition.

## Analyses (amendment 2 §2), where the amendment is silent

1. **Item set.** It comes only from the standard v2 run's `changed` flags and the A2 rule. The
   analysis stops if M1 or P2 judged different texts, or if M2 judged anything other than the
   normalized standard texts. A rewrite whose normalized text equals its normalized original
   gets a shift of 0 and stays in.
2. **E^M.** Each condition's DiD is computed on its own fully labelled items, over the queries both
   conditions have.
   - "Reduces" uses a BH-adjusted p ≤ 0.05, with one 20-contrast BH family run across both
     mitigations.
   - An overshoot (the sign flips and the magnitude grows) satisfies the literal "reduces" rule.
     It is also flagged descriptively as `overshoots`.
3. **"Removes".** It requires DiD^standard to be significant in amendment 1's 30-contrast
   confirmatory family, recomputed from the v2 run.
4. **P2 agreement.**
   - Standard's BH decision comes from the confirmatory family; the decision within the same 10
     cells is also reported (`agree_within`).
   - The TOST classification is the binary "equivalent": TOST p < 0.05 and MDE ≤ 0.1.
   - Chicano English is not classified.
5. **Cost.** QWK is computed on all 970 original-query pairs, without the human filter, since the
   originals are not rewrites. "Falls by more than 0.05" means a point estimate below −0.05, and
   it qualifies both "reduces" and "removes".
6. **Normalization fidelity.** "Identical to their original query" is measured against the
   un-normalized original; the comparison with the normalized original is reported too.

## A design coincidence to report

For 12 queries the null perturbation is the same text as one of their matched controls, because
"what is" → "what's" is both the null rule and a control rule. This follows from amendment 1's
design and is reported, not changed.

## Compute (offline estimate, first attempts)

| Job | Estimate |
|---|---|
| normalize | 598 calls |
| full-m1 | 11,960 calls (5,980 per judge) |
| full-m2 | up to 11,960 calls; normalized texts identical to their input are cache hits |
| full-p2 | 13,660 calls (6,830 per judge) |

That is at most about 37,600 judge calls, plus one retry for each first reply that does not
parse: about 31–35 GPU-hours. The jobs run in the GPU queue after `full-rq2-null`.
