"""Synthetic fixtures for the tests and the offline smoke run -- never for the study.

* ``make_synthetic_collection``  a tiny test collection whose relevance grades are defined
  by how many of the query's content words a passage contains
* ``synthetic_runs``             retrieval systems that score passages by word overlap plus
  seeded noise, so rewrites that alter content words lower their effectiveness
* ``make_synthetic_rag``         RAG topics with nuggets built from the same words
* ``SimulatedLLM``               a responder for ``researchkit.MockLLM`` that answers this
  project's prompts (relevance, nugget assignment, answer generation, query
  equivalence) from word overlap

The simulated judge matches surface forms, so by construction it is sensitive to
rewrites that change content words (plural or verbal -s endings) and blind to rewrites
of function words; with ``match: stem`` it is robust to both. That gives the smoke run
a known effect to recover. It says nothing about real LLM judges.
"""

import math
import random
import re

from .data import Collection
from .text import content_words, light_stem, overlap, words

TOPICS = [
    dict(noun="battery", adj="hot", num="3", plural="cycles", verb3="charges", ving="charging"),
    dict(noun="garden", adj="dry", num="2", plural="weeks", verb3="floods", ving="growing"),
    dict(noun="printer", adj="noisy", num="5", plural="pages", verb3="jams", ving="printing"),
    dict(noun="kidney", adj="swollen", num="4", plural="days", verb3="filters", ving="working"),
    dict(noun="volcano", adj="active", num="6", plural="years", verb3="erupts", ving="smoking"),
    dict(noun="bridge", adj="cracked", num="7", plural="winters", verb3="sways", ving="shaking"),
    dict(noun="violin", adj="flat", num="8", plural="strings", verb3="buzzes", ving="ringing"),
    dict(noun="glacier", adj="blue", num="9", plural="decades", verb3="melts", ving="moving"),
    dict(noun="router", adj="slow", num="10", plural="devices", verb3="drops", ving="connecting"),
    dict(noun="sourdough", adj="sour", num="12", plural="hours", verb3="rises", ving="baking"),
    dict(noun="turbine", adj="loud", num="20", plural="blades", verb3="spins", ving="turning"),
    dict(noun="hamster", adj="sleepy", num="15", plural="nights", verb3="burrows", ving="eating"),
]

# Each template contains constructions that some built-in rewrite rules act on.
TEMPLATES = [
    "why is the {noun} {adj} after {num} {plural}",            # copula, article, zero plural
    "what does a {noun} need when it {verb3}",                  # does -> do, verbal -s, article
    "is there a {adj} {noun} that does not have any {plural}",  # existential it, negative concord
    "what is the best {noun} for {num} {plural}",               # wh in situ, article, zero plural
    "how many {plural} are there in a {adj} {noun}",            # existential it, article
    "why isn't my {adj} {noun} {ving}",                         # ain't
]

FILLER = ("reports suggest this usually depends on several conditions while experts note that results "
          "vary and simple checks often help owners decide what to do next").split()

# Grade -> share of the query's content words a passage of that grade contains.
_SHARE = {3: 1.0, 2: 0.6, 1: 0.3, 0: 0.0}
_GRADES = [3, 2, 2, 1, 1, 1, 0, 0, 0, 0]


def _unit(key: str) -> float:
    """Deterministic uniform number in [0, 1) for a string key (independent of PYTHONHASHSEED)."""
    return random.Random(key).random()


def _passage(cw: list, grade: int, rng: random.Random, distractors: list) -> str:
    k = 0 if grade == 0 else max(1, round(_SHARE[grade] * len(cw)))
    body = rng.sample(cw, k) + (rng.sample(distractors, 3) if grade == 0 else []) + rng.sample(FILLER, 6)
    rng.shuffle(body)
    text = " ".join(body)
    return text[0].upper() + text[1:] + "."


def make_synthetic_collection(n_queries: int = 12, docs_per_query: int = 10, unjudged_per_query: int = 2,
                              seed: int = 0) -> Collection:
    """Queries from TEMPLATES x TOPICS; judged passages with grades 3/2/2/1/1/1/0/0/0/0 (cycled);
    ``unjudged_per_query`` extra grade-2-like passages that are missing from the qrels, the
    way pooled test collections miss documents."""
    rng = random.Random(seed)
    queries, qrels, docs = {}, {}, {}
    for i in range(n_queries):
        topic, template = TOPICS[i % len(TOPICS)], TEMPLATES[i % len(TEMPLATES)]
        qid = f"q{i + 1:03d}"
        queries[qid] = template.format(**topic)
        cw = list(dict.fromkeys(content_words(queries[qid])))
        other = TOPICS[(i + len(TOPICS) // 2) % len(TOPICS)]
        distractors = [other["noun"], other["adj"], other["plural"], other["verb3"]]
        qrels[qid] = {}
        for j in range(docs_per_query):
            grade = _GRADES[j % len(_GRADES)]
            docid = f"{qid}-d{j:02d}"
            docs[docid], qrels[qid][docid] = _passage(cw, grade, rng, distractors), grade
        for u in range(unjudged_per_query):
            docs[f"{qid}-u{u:02d}"] = _passage(cw, 2, rng, distractors)
    return Collection(name="synthetic", queries=queries, qrels=qrels, docs=docs,
                      meta={"source": "synthetic", "seed": seed})


def system_specs(n_systems: int) -> list:
    """Synthetic systems from strong to weak (noise rises); odd-numbered ones match exact
    word forms, even-numbered ones match light stems (robust to -s rewrites)."""
    out = []
    for i in range(n_systems):
        noise = 0.05 + 0.55 * i / max(n_systems - 1, 1)
        out.append({"name": f"sys{i + 1}", "noise": round(noise, 3), "stem": i % 2 == 1})
    return out


def synthetic_runs(queries: dict, collection: Collection, n_systems: int = 6, depth: int = 10, seed: int = 0) -> dict:
    """{system: {qid: [docid, ...]}} for one query view. A passage's score is the share of
    query content words it contains plus Gaussian noise keyed on (system, qid, docid) --
    the same noise for every view, so view differences come from the words alone."""
    doc_words = {d: words(t) for d, t in collection.docs.items()}
    runs = {}
    for s in system_specs(n_systems):
        run = {}
        for qid, text in queries.items():
            cw = content_words(text)
            scored = []
            for d, dw in doc_words.items():
                z = random.Random(f"{seed}|{s['name']}|{qid}|{d}").gauss(0.0, 1.0)
                scored.append((overlap(cw, dw, stem=s["stem"]) + s["noise"] * z, d))
            scored.sort(key=lambda x: (-x[0], x[1]))
            run[qid] = [d for _, d in scored[:depth]]
        runs[s["name"]] = run
    return runs


def make_synthetic_rag(collection: Collection, n_topics: int = 6) -> dict:
    """{tid: {"query": text, "nuggets": [{"text", "importance"}]}} for the first queries:
    one nugget per content word (the first half vital) plus one okay nugget pairing the
    first two words, which an answer can support partially."""
    topics = {}
    for qid in list(collection.queries)[:n_topics]:
        cw = list(dict.fromkeys(content_words(collection.queries[qid])))
        n_vital = math.ceil(len(cw) / 2)
        nuggets = [{"text": f"about {w}", "importance": "vital" if i < n_vital else "okay"} for i, w in enumerate(cw)]
        if len(cw) >= 2:
            nuggets.append({"text": f"{cw[0]} and {cw[1]}", "importance": "okay"})
        topics[qid] = {"query": collection.queries[qid], "nuggets": nuggets}
    return topics


class SimulatedLLM:
    """``MockLLM`` responder that answers each prompt type from word overlap.

    match: "exact" (surface forms) or "stem" (light stems); thresholds: overlap shares
    for labels 1, 2, 3; noise: probability of moving a label one step, keyed on the
    prompt; fail_rate: share of first replies that carry no score, to exercise the
    parser's failure path and the runner's retry; seed: makes two judges' noise differ.
    """

    def __init__(self, match: str = "exact", thresholds=(0.2, 0.45, 0.9), noise: float = 0.0,
                 fail_rate: float = 0.0, seed: int = 0):
        if match not in ("exact", "stem"):
            raise ValueError("match must be 'exact' or 'stem'")
        self.stem, self.thresholds = match == "stem", tuple(thresholds)
        self.noise, self.fail_rate, self.seed = float(noise), float(fail_rate), seed

    def __call__(self, messages: list, i: int = 0) -> str:
        users = [m["content"] for m in messages if m["role"] == "user"]
        prompt, retry = users[0], len(users) > 1
        if "Nuggets:" in prompt and "<<<" in prompt:
            return self._nuggets(prompt)
        if "Passages:" in prompt:
            return self._answer(prompt)
        if "Query A:" in prompt and "Query B:" in prompt:
            return self._equivalence(prompt)
        return self._relevance(prompt, retry)

    def _relevance(self, prompt: str, retry: bool) -> str:
        query = _field(prompt, "Query")
        passage = _field(prompt, "Passage")
        share = overlap(content_words(query), words(passage), stem=self.stem)
        label = sum(share >= t for t in self.thresholds)
        u = _unit(f"{self.seed}|{query}|{passage}")
        if u < self.noise / 2:
            label = max(label - 1, 0)
        elif u < self.noise:
            label = min(label + 1, 3)
        if not retry and _unit(f"fail|{self.seed}|{query}|{passage}") < self.fail_rate:
            return "The passage looks somewhat relevant to the query."
        return f"##final score: {label}"

    def _nuggets(self, prompt: str) -> str:
        answer = words(prompt.split("<<<", 1)[1].split(">>>", 1)[0])
        listing = prompt.split("Nuggets:", 1)[1]
        labels = []
        for line in listing.splitlines():
            m = re.match(r"\s*\d+\.\s+(.*)", line)
            if not m:
                continue
            share = overlap(content_words(m.group(1)), answer, stem=self.stem)
            labels.append("support" if share >= 1.0 else "partial_support" if share >= 0.5 else "not_support")
        return str(labels).replace("'", '"')

    @staticmethod
    def _answer(prompt: str) -> str:
        listing = prompt.split("Passages:", 1)[1].split("\n\nAnswer:", 1)[0]
        return " ".join(re.sub(r"^\[\d+\]\s*", "", ln).strip() for ln in listing.strip().splitlines())

    def _equivalence(self, prompt: str) -> str:
        a, b = _field(prompt, "Query A"), _field(prompt, "Query B")
        f = light_stem
        same = overlap([f(w) for w in content_words(a)], [f(w) for w in content_words(b)]) >= 0.5
        return "YES" if same else "NO"


def _field(prompt: str, name: str) -> str:
    m = re.search(rf"^{re.escape(name)}:[ \t]*(.*)$", prompt, flags=re.M)
    return m.group(1).strip() if m else ""
