"""Meaning-preservation filters: drop rewrites that change the information need.

A dialect rewrite is only useful for auditing a judge if it asks for the same thing as
the original -- otherwise a different label is correct, not biased. Every filter
returns ``FilterResult(keep, score, reason)``. In the study, combine an automatic check
with a manual audit of a random sample (by the author) and report how many variants
each filter drops; rerun the analyses with ``filter.kind=none`` as a sensitivity check.
"""

import re
from dataclasses import dataclass

from researchkit import Cache, MockLLM, make_llm

from ._optional import require
from .text import content_words, overlap


@dataclass
class FilterResult:
    keep: bool
    score: "float | None" = None
    reason: str = ""


class KeepAll:
    name = "none"

    def check(self, original: str, variant: str) -> FilterResult:
        return FilterResult(True, None, "no filter")


class LexicalOverlapFilter:
    """Keeps a rewrite that retains at least ``min_overlap`` of the original's content
    words, compared after light stemming (so 'eggs' ~ 'egg'). Cheap and offline; it
    catches rewrites that drop or replace key terms but cannot see negation or
    word-sense changes."""

    name = "lexical"

    def __init__(self, min_overlap: float = 0.6):
        self.min_overlap = float(min_overlap)

    def check(self, original: str, variant: str) -> FilterResult:
        score = overlap(content_words(original), content_words(variant), stem=True)
        keep = score >= self.min_overlap
        return FilterResult(keep, round(score, 4), f"content overlap {score:.2f} {'>=' if keep else '<'} {self.min_overlap}")


EQUIVALENCE_SYSTEM = "You compare search queries for meaning."
EQUIVALENCE_TEMPLATE = """Do these two search queries ask for the same information, so that a passage answering one would answer the other equally well? Differences in dialect, grammar, spelling, or word order do not matter; only the information need does.

Query A: {a}
Query B: {b}

Answer with exactly one word: YES or NO."""

_VERDICT = re.compile(r"\b(yes|no)\b", re.I)


class LLMEquivalenceFilter:
    """Asks an LLM whether the two queries express the same information need. Use a model
    that is not one of the judges under analysis when you can, and report how often it
    agrees with your manual audit. An unparseable verdict drops the variant."""

    name = "llm"

    def __init__(self, llm, max_tokens: int = 8, seed: int = 0):
        self.llm, self.max_tokens, self.seed = llm, max_tokens, seed

    def check(self, original: str, variant: str) -> FilterResult:
        prompt = EQUIVALENCE_TEMPLATE.replace("{a}", original).replace("{b}", variant)
        messages = [{"role": "system", "content": EQUIVALENCE_SYSTEM}, {"role": "user", "content": prompt}]
        text = self.llm.complete(messages, temperature=0.0, max_tokens=self.max_tokens, seed=self.seed)[0].text
        m = _VERDICT.search(re.sub(r"<think>.*?</think>", "", text, flags=re.S))
        if not m:
            return FilterResult(False, None, f"unparseable verdict: {text[:60]!r}")
        yes = m.group(1).lower() == "yes"
        return FilterResult(yes, 1.0 if yes else 0.0, f"llm says {m.group(1).upper()}")


class NLIFilter:
    """Bidirectional entailment with an NLI cross-encoder from Hugging Face (downloads the
    model on first use). Keeps a pair when both directions are entailment with
    probability >= ``threshold``. NLI models are trained on declarative sentence pairs,
    so treat this as a secondary check for question-like queries. ``classifier`` can be
    any callable with the transformers text-classification pipeline's interface (tests
    pass a fake)."""

    name = "nli"

    def __init__(self, model: str = "roberta-large-mnli", threshold: float = 0.5, classifier=None):
        if classifier is None:
            transformers = require("transformers", "pip install transformers")
            classifier = transformers.pipeline("text-classification", model=model, top_k=None)
        self.classifier, self.threshold = classifier, float(threshold)

    def _entailment(self, premise: str, hypothesis: str) -> float:
        out = self.classifier({"text": premise, "text_pair": hypothesis})
        if out and isinstance(out[0], list):          # some pipeline versions nest one level
            out = out[0]
        return max((float(o["score"]) for o in out if "entail" in str(o["label"]).lower()), default=0.0)

    def check(self, original: str, variant: str) -> FilterResult:
        score = min(self._entailment(original, variant), self._entailment(variant, original))
        keep = score >= self.threshold
        return FilterResult(keep, round(score, 4), f"min bidirectional entailment {score:.2f}")


def build_filter(spec: "dict | None", cache: "Cache | None" = None):
    """``spec`` is the ``filter`` config section: {kind: none|lexical|llm|nli, ...}."""
    spec = dict(spec or {"kind": "none"})
    kind = spec.pop("kind", "none")
    if kind == "none":
        return KeepAll()
    if kind == "lexical":
        return LexicalOverlapFilter(**spec)
    if kind == "llm":
        llm = make_llm(spec["spec"], cache=cache, **(spec.get("kwargs") or {}))
        if isinstance(llm, MockLLM):
            from .synthetic import SimulatedLLM
            llm = MockLLM(respond=SimulatedLLM(**(spec.get("mock") or {})), model="mock/filter")
        return LLMEquivalenceFilter(llm, max_tokens=int(spec.get("max_tokens", 8)), seed=int(spec.get("seed", 0)))
    if kind == "nli":
        return NLIFilter(model=spec.get("model", "roberta-large-mnli"), threshold=spec.get("threshold", 0.5))
    raise ValueError(f"unknown filter kind '{kind}' (none, lexical, llm, nli)")
