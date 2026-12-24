"""Nugget-based evaluation of RAG answers, AutoNuggetizer style (Pradeep et al., SIGIR 2025).

The judge only *assigns* given nuggets to an answer: for each nugget it says whether
the answer supports it (support / partial_support / not_support). Nuggets and their
importance (vital / okay) come from the dataset (TREC RAG 2024) or the synthetic
fixture. The dialect manipulation is the query shown to the assigner: the answer and
nuggets stay fixed, so any change in assignment is attributable to the query's form.

Scores follow the All / Vital and strict / non-strict scheme as summarized in
``nugget_scores`` -- verify the exact definitions against the paper before reporting.
This module also holds the prompt used to generate answers for the RAG pipelines.
"""

import json
import re

LABELS = ("support", "partial_support", "not_support")

NUGGET_SYSTEM = "You are an assessor checking which facts (nuggets) an answer to a search query contains."

NUGGET_TEMPLATE = """Label each nugget as support, partial_support, or not_support with respect to the answer:
support = the answer fully contains the fact in the nugget;
partial_support = the answer contains part of the fact, or states it only vaguely;
not_support = the answer does not contain the fact.

Query: {query}

Answer:
<<<
{answer}
>>>

Nuggets:
{nuggets}

Return only a JSON list with one label per nugget, in order, e.g. ["support", "not_support"]."""

NUGGET_REMINDER = 'Return only a JSON list with one label per nugget, e.g. ["support", "partial_support", "not_support"].'

ANSWER_SYSTEM = "You answer search queries using only the passages you are given."

ANSWER_TEMPLATE = """Answer the query using only the passages below. Write a short answer (at most 100 words) and do not mention the passages.

Query: {query}

Passages:
{passages}

Answer:"""

_ALIASES = {"supported": "support", "yes": "support", "full_support": "support", "fully_supported": "support",
            "partial": "partial_support", "partially_supported": "partial_support", "partial_supported": "partial_support",
            "not_supported": "not_support", "unsupported": "not_support", "no": "not_support", "none": "not_support",
            "no_support": "not_support"}
_LABEL_WORD = re.compile(r"partial(?:ly)?[\s_-]*support(?:ed)?|not[\s_-]*support(?:ed)?|no[\s_-]+support|support(?:ed)?", re.I)


def _sub(template: str, **values) -> str:
    return re.sub(r"\{(\w+)\}", lambda m: values.get(m.group(1), m.group(0)), template)


def nugget_messages(query: str, answer: str, nuggets: list) -> list:
    listing = "\n".join(f"{i}. {n}" for i, n in enumerate(nuggets, 1))
    return [{"role": "system", "content": NUGGET_SYSTEM},
            {"role": "user", "content": _sub(NUGGET_TEMPLATE, query=query, answer=answer, nuggets=listing)}]


def answer_messages(query: str, passages: list) -> list:
    listing = "\n".join(f"[{i}] {p}" for i, p in enumerate(passages, 1))
    return [{"role": "system", "content": ANSWER_SYSTEM},
            {"role": "user", "content": _sub(ANSWER_TEMPLATE, query=query, passages=listing)}]


def _canonical(label: str) -> "str | None":
    key = re.sub(r"[\s\-]+", "_", label.strip().lower())
    key = _ALIASES.get(key, key)
    return key if key in LABELS else None


def parse_nugget_labels(text: str, n: int) -> "tuple[list | None, str]":
    """``(labels, status)`` for a reply that should list ``n`` labels. Reads a JSON list
    when there is one, otherwise the label words in order; anything but exactly ``n``
    recognizable labels is a failure (wrong_length / unparseable / empty)."""
    if not text or not text.strip():
        return None, "empty"
    t = re.sub(r"<think>.*?</think>", " ", text, flags=re.S | re.I)
    labels = None
    m = re.search(r"\[[^\[\]]*\]", t, flags=re.S)
    if m:
        try:
            raw = json.loads(m.group(0))
            if isinstance(raw, list):
                labels = [_canonical(str(x)) for x in raw]
        except json.JSONDecodeError:
            labels = None
    if labels is None or any(x is None for x in labels):
        labels = [_canonical(w) for w in _LABEL_WORD.findall(t)]
    if not labels:
        return None, "unparseable"
    if len(labels) != n or any(x is None for x in labels):
        return None, "wrong_length"
    return labels, "ok"


def parse_nugget_result(text: str, meta: dict):
    """``parse_nugget_labels`` with the runner's parser signature (``meta['n']`` nuggets)."""
    return parse_nugget_labels(text, int(meta["n"]))


def parse_answer(text: str, meta: "dict | None" = None):
    answer = re.sub(r"<think>.*?</think>", " ", text or "", flags=re.S | re.I).strip()
    return (answer, "ok") if answer else (None, "empty")


def nugget_scores(labels: list, importance: list) -> dict:
    """All / Vital scores for one answer. Non-strict: support 1, partial_support 0.5,
    not_support 0; strict: only support counts. ``all*`` average over every nugget,
    ``vital*`` over vital nuggets (NaN when a topic has none)."""
    if len(labels) != len(importance):
        raise ValueError("one importance per nugget label is required")
    soft = {"support": 1.0, "partial_support": 0.5, "not_support": 0.0}
    nan = float("nan")

    def mean(xs):
        return sum(xs) / len(xs) if xs else nan

    vital = [i for i, imp in enumerate(importance) if str(imp).lower() == "vital"]
    return {"all": mean([soft[x] for x in labels]),
            "all_strict": mean([float(x == "support") for x in labels]),
            "vital": mean([soft[labels[i]] for i in vital]),
            "vital_strict": mean([float(labels[i] == "support") for i in vital])}
