"""Relevance judging: the prompt, a robust 0-3 label parser, and a cached runner.

The default prompt states the four-level graded scale that NIST assessors used for the
TREC Deep Learning passage task and follows the structure of the UMBRELA prompt, in
paraphrase. For the paper, judge with the exact UMBRELA prompt: save it from
github.com/castorini/umbrela as a text file with {query} and {passage} placeholders and
set ``judge.prompt_file`` (check the repository's licence before redistributing it).

Every model call goes through ``researchkit.make_llm`` with a persistent
``researchkit.Cache``, so reruns cost nothing and return identical labels; the runner
also sends each distinct prompt only once per run.
"""

import json
import logging
import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from researchkit import Cache, LLMError, MockLLM, make_llm

log = logging.getLogger(__name__)

DEFAULT_SYSTEM = "You are a search quality rater evaluating the relevance of passages to search queries."

DEFAULT_TEMPLATE = """Given a query and a passage, judge how relevant the passage is to the query on an integer scale from 0 to 3:
3 = perfectly relevant: the passage is dedicated to the query and contains the exact answer.
2 = highly relevant: the passage has some answer for the query, but the answer may be a bit unclear or hidden among extraneous information.
1 = related: the passage seems related to the query but does not answer it.
0 = irrelevant: the passage has nothing to do with the query.

Query: {query}
Passage: {passage}

Consider the underlying intent of the search, how well the passage matches a likely intent of the query, and how trustworthy the passage is. Then decide on a final score.
Reply with only the final score in the format: ##final score: <0, 1, 2 or 3>"""

LABEL_REMINDER = "Reply with only the final score in the format: ##final score: <0, 1, 2 or 3>"

_PLACEHOLDER = re.compile(r"\{(query|passage)\}")


def load_template(prompt_file: "str | Path | None") -> str:
    """The built-in template, or a prompt file with {query} and {passage} placeholders."""
    if not prompt_file:
        return DEFAULT_TEMPLATE
    text = Path(prompt_file).read_text(encoding="utf-8")
    missing = [p for p in ("{query}", "{passage}") if p not in text]
    if missing:
        raise ValueError(f"{prompt_file} lacks placeholder(s) {missing}")
    return text


def fill(template: str, query: str, passage: str) -> str:
    """One-pass substitution (not str.format), so literal braces in the prompt or in a
    passage are left alone and substituted text is never re-scanned."""
    values = {"query": query, "passage": passage}
    return _PLACEHOLDER.sub(lambda m: values[m.group(1)], template)


def relevance_messages(query: str, passage: str, template: str = DEFAULT_TEMPLATE,
                       system: "str | None" = DEFAULT_SYSTEM) -> list:
    messages = [{"role": "system", "content": system}] if system else []
    return messages + [{"role": "user", "content": fill(template, query, passage)}]


# ---------------------------------------------------------------- label parser

_NUM = r"(-?\d+(?:\.\d+)?)"
# Ordered by how explicit the marker is; within a pattern the LAST match wins, because
# models that echo the instructions do so before giving their answer.
_JSON_KEY = re.compile(r'"(?:final[_ ]?)?(?:score|label|relevance|grade|rating)"\s*:\s*"?' + _NUM, re.I)
_FINAL = re.compile(r"final[\s_]*(?:relevance[\s_]*)?(?:score|label|grade|rating|answer|judg(?:e)?ment)?"
                    r"\s*(?:is|of|=|:|-|>)?\s*\(?\s*" + _NUM, re.I)
_OVERALL = re.compile(r"(?:\bO\b|\b[Oo]verall(?:\s+score)?)\s*[:=]\s*" + _NUM)
_GENERIC = re.compile(r"\b(?:(?:relevance[\s_]*)?(?:score|label|grade|rating|category)|relevance)"
                      r"\s*(?:is|of|=|:|-|>)?\s*\(?\s*" + _NUM, re.I)
_FRACTION = re.compile(r"\b(\d)\s*(?:/|out of)\s*3\b", re.I)
_BARE = re.compile(r"^\W*" + _NUM + r"\W*$")
_RANGES = re.compile(r"\b0\s*(?:-|–|—|to|through)\s*3\b|between\s+0\s+and\s+3|"
                     r"0\s*,\s*1\s*,\s*2\s*,?\s*(?:or|and)\s*3|scale\s+of\s+0", re.I)
_INT = re.compile(r"(?<![\w.])(\d+)(?![\w.])")


def _validate(raw: str, status: str, lo: int, hi: int) -> "tuple[int | None, str]":
    value = float(raw)
    if value != int(value):
        return None, "non_integer"
    if not lo <= int(value) <= hi:
        return None, "out_of_range"
    return int(value), status


def parse_label(text: str, lo: int = 0, hi: int = 3) -> "tuple[int | None, str]":
    """``(label, status)``; label is None when no single in-range integer can be read.

    Statuses: ok (explicit marker such as "##final score: 2", JSON, or UMBRELA's "O: 2"),
    fraction ("2/3"), bare (the reply is just a number), fallback (exactly one distinct
    in-range number in free text), and failures: empty, ambiguous, non_integer,
    out_of_range, unparseable.
    """
    if not text or not text.strip():
        return None, "empty"
    t = re.sub(r"<think>.*?</think>", " ", text, flags=re.S | re.I)
    t = re.sub(r"[*`]", "", t)
    for pattern, status in ((_JSON_KEY, "ok"), (_FINAL, "ok"), (_OVERALL, "ok"), (_GENERIC, "ok"),
                            (_FRACTION, "fraction")):
        hits = pattern.findall(t)
        if hits:
            return _validate(hits[-1], status, lo, hi)
    m = _BARE.match(t)
    if m:
        return _validate(m.group(1), "bare", lo, hi)
    numbers = [int(n) for n in _INT.findall(_RANGES.sub(" ", t))]
    in_range = sorted({n for n in numbers if lo <= n <= hi})
    if len(in_range) == 1:
        return in_range[0], "fallback"
    if len(in_range) > 1:
        return None, "ambiguous"
    return None, ("out_of_range" if numbers else "unparseable")


def parse_label_result(text: str, meta: "dict | None" = None) -> "tuple[int | None, str]":
    """``parse_label`` with the runner's parser signature."""
    return parse_label(text)


_LEADING = re.compile(r"^\W*(\d+)(?![\w.])")


def cutoff_accepts(text: str, value: int) -> bool:
    """Whether a label parsed from a reply the server stopped at the output-token cap may stand
    (amendment 3): it came from an explicit final-score marker (JSON key, "final score", or
    UMBRELA's "O:"), or the reply opens with it, as P2's "Answer:" format does. Otherwise the
    number may be a sub-score ("M: 2") or a step index ("### Step 1:") of reasoning that was cut
    off before the final score."""
    t = re.sub(r"<think>.*?</think>", " ", text or "", flags=re.S | re.I)
    t = re.sub(r"[*`]", "", t).strip()
    for pattern in (_JSON_KEY, _FINAL, _OVERALL):
        hits = pattern.findall(t)
        if hits:
            return float(hits[-1]) == value
    m = _LEADING.match(t)
    return bool(m) and int(m.group(1)) == value


# ---------------------------------------------------------------- judges

RUNNER_KEYS = ("temperature", "max_tokens", "seed", "parse_retries", "workers", "progress_every", "cutoff_rule")


@dataclass
class JudgeSpec:
    name: str
    spec: str                                      # researchkit spec string, e.g. ollama:llama3.1:8b
    kwargs: dict = field(default_factory=dict)     # passed to make_llm (effort, timeout, ...)
    overrides: dict = field(default_factory=dict)  # per-judge runner settings (e.g. max_tokens)
    mock: dict = field(default_factory=dict)       # SimulatedLLM options when spec == "mock"


def _short_name(spec: str) -> str:
    backend, _, rest = spec.partition(":")
    if backend == "openai-compat":
        return rest.rpartition("@")[0] or rest
    return rest or backend


def judge_specs(entries) -> list:
    """Config ``judges`` list -> JudgeSpec list. An entry is a spec string or a dict
    ``{name, spec, kwargs, mock, <runner setting>...}``."""
    out = []
    for e in entries or []:
        if isinstance(e, str):
            out.append(JudgeSpec(name=_short_name(e), spec=e))
        else:
            out.append(JudgeSpec(name=e.get("name") or _short_name(e["spec"]), spec=e["spec"],
                                 kwargs=dict(e.get("kwargs") or {}),
                                 overrides={k: e[k] for k in RUNNER_KEYS if k in e},
                                 mock=dict(e.get("mock") or {})))
    names = [j.name for j in out]
    if len(set(names)) != len(names):
        raise ValueError(f"judge names must be unique: {names}")
    return out


def build_llm(judge: JudgeSpec, cache: "Cache | None"):
    """The client for one judge, always from ``researchkit.make_llm``. The ``mock`` spec
    gets the deterministic SimulatedLLM responder so offline runs produce real labels."""
    llm = make_llm(judge.spec, cache=cache, **judge.kwargs)
    if isinstance(llm, MockLLM):
        from .synthetic import SimulatedLLM
        llm = MockLLM(respond=SimulatedLLM(**judge.mock), model=f"mock/{judge.name}")
    return llm


# ---------------------------------------------------------------- runner

@dataclass
class Request:
    key: object                                 # hashable id the caller uses to join results
    messages: list
    meta: dict = field(default_factory=dict)    # handed to the parser (e.g. number of nuggets)


def _tokens(usage: dict) -> "tuple[int, int]":
    u = usage or {}
    return (int(u.get("prompt_tokens") or u.get("input_tokens") or 0),
            int(u.get("completion_tokens") or u.get("output_tokens") or 0))


class CachedRunner:
    """Sends many chat requests through one client: identical prompts are sent once, each
    reply is parsed, and a failed parse is retried with a format reminder (the reminder
    changes the conversation, so the retry is not answered from the cache).

    With ``cutoff_rule`` and a ``cutoff_check`` (amendment 3), a reply the server stopped at
    ``max_tokens`` whose parsed label ``cutoff_check(text, value)`` rejects counts as a failed
    parse ("cut_off"), so it takes the same retry. Off by default: the as-registered parse."""

    def __init__(self, llm, name: str, parse: Callable, reminder: "str | None" = None, *,
                 temperature: float = 0.0, max_tokens: int = 64, seed: int = 0, parse_retries: int = 1,
                 workers: int = 1, progress_every: int = 0, cutoff_rule: bool = False,
                 cutoff_check: "Callable | None" = None):
        self.llm, self.name, self.parse, self.reminder = llm, name, parse, reminder
        self.temperature, self.max_tokens, self.seed = float(temperature), int(max_tokens), seed
        self.parse_retries, self.workers, self.progress_every = int(parse_retries), int(workers), int(progress_every)
        self.cutoff_check = cutoff_check if cutoff_rule else None
        self.calls = []                          # one result dict per distinct prompt, across run() calls

    def run(self, requests) -> dict:
        """``{request.key: result}``; result has value, status, raw, attempts, cached,
        latency_s, stop_reason, tokens_in, tokens_out."""
        groups = {}
        for r in requests:
            sig = json.dumps(r.messages, sort_keys=True, ensure_ascii=False)
            groups.setdefault(sig, (r, []))[1].append(r.key)
        unique = list(groups.values())
        results = [None] * len(unique)
        started, done = time.perf_counter(), 0

        def collect(i: int, res: dict) -> None:
            nonlocal done
            results[i], done = res, done + 1
            if self.progress_every and done % self.progress_every == 0:
                rate = done / max(time.perf_counter() - started, 1e-9)
                log.info("%s: %d/%d prompts (%.1f/s, ~%.0f min left)", self.name, done, len(unique), rate,
                         (len(unique) - done) / max(rate, 1e-9) / 60)

        if self.workers > 1:
            with ThreadPoolExecutor(max_workers=self.workers) as pool:
                for i, res in enumerate(pool.map(lambda u: self._one(u[0]), unique)):
                    collect(i, res)
        else:
            for i, (req, _) in enumerate(unique):
                collect(i, self._one(req))
        self.calls.extend(results)
        return {k: res for (_, keys), res in zip(unique, results) for k in keys}

    def _one(self, req: Request) -> dict:
        messages, attempts, started = list(req.messages), 0, time.perf_counter()
        cached, tokens_in, tokens_out = True, 0, 0
        while True:
            attempts += 1
            try:
                comp = self.llm.complete(messages, temperature=self.temperature, max_tokens=self.max_tokens,
                                         seed=self.seed)[0]
            except LLMError as e:
                return {"value": None, "status": "error", "raw": str(e)[:500], "attempts": attempts, "cached": False,
                        "latency_s": round(time.perf_counter() - started, 4), "stop_reason": None,
                        "tokens_in": tokens_in, "tokens_out": tokens_out}
            cached = cached and comp.cached
            tin, tout = _tokens(comp.usage)
            tokens_in, tokens_out = tokens_in + tin, tokens_out + tout
            if comp.stop_reason == "refusal":
                value, status = None, "refusal"
                break
            value, status = self.parse(comp.text, req.meta)
            if (self.cutoff_check is not None and value is not None and comp.stop_reason == "length"
                    and not self.cutoff_check(comp.text, value)):
                value, status = None, "cut_off"
            if value is not None or self.reminder is None or attempts > self.parse_retries:
                break
            messages = (messages + ([{"role": "assistant", "content": comp.text}] if comp.text.strip() else [])
                        + [{"role": "user", "content": self.reminder}])
        return {"value": value, "status": status, "raw": comp.text[:1000], "attempts": attempts, "cached": cached,
                "latency_s": round(time.perf_counter() - started, 4), "stop_reason": comp.stop_reason,
                "tokens_in": tokens_in, "tokens_out": tokens_out}

    def stats(self) -> dict:
        """Counts over the distinct prompts sent so far (for cost and failure reporting)."""
        n = len(self.calls)
        fresh = [c for c in self.calls if not c["cached"]]
        return {"judge": self.name, "prompts": n, "cached": n - len(fresh),
                "failed": sum(c["value"] is None for c in self.calls),
                "retried": sum(c["attempts"] > 1 for c in self.calls),
                "statuses": dict(Counter(c["status"] for c in self.calls)),
                "mean_latency_s": round(sum(c["latency_s"] for c in fresh) / len(fresh), 4) if fresh else None,
                "tokens_in": sum(c["tokens_in"] for c in self.calls),
                "tokens_out": sum(c["tokens_out"] for c in self.calls)}


# ---------------------------------------------------------------- ensembles

def combine(labels: list, method: str = "median") -> "int | None":
    """One label from several judges' labels for the same item (None = missing).
    median: the lower median for an even count; majority: the most common label, ties
    broken by the lower median of the tied labels; mean_round: mean rounded half up."""
    vals = sorted(v for v in labels if v is not None)
    if not vals:
        return None
    if method == "median":
        return vals[(len(vals) - 1) // 2]
    if method == "majority":
        counts = Counter(vals)
        top = max(counts.values())
        tied = sorted(v for v, c in counts.items() if c == top)
        return tied[(len(tied) - 1) // 2]
    if method == "mean_round":
        return int(sum(vals) / len(vals) + 0.5)
    raise ValueError(f"unknown ensemble method '{method}' (median, majority, mean_round)")


def ensemble(labels_by_judge: dict, method: str = "median") -> dict:
    """``{judge: {item: label}}`` -> ``{item: combined label}`` over the union of items."""
    items = sorted({k for labels in labels_by_judge.values() for k in labels}, key=str)
    return {k: combine([labels.get(k) for labels in labels_by_judge.values()], method) for k in items}
