"""Standard-English control rewrites and the null perturbation (analysis plan amendment 1, A1).

``docs/preregistration-amendment-2026-10-16.md``, section 1:

* **Matched control.** Each rewritten (query, variety) pair gets one standard-English rewrite of
  the same original query, matched on the amount of surface change. The candidates are eight
  paraphrases from a model outside the judge and filter families (OLMo 2, temperature 0.7,
  seeds 0-7, ``paraphrase_messages``; made by ``scripts/make_controls.py``) and the rule-based
  rewordings below (``rule_candidates``). ``select_control`` keeps the candidate that minimizes
  |edit distance - that of the variety rewrite|, then |length change - that of the variety
  rewrite|. Both are counted in case-insensitive tokens (words and punctuation marks). Ties go
  to rule-based candidates, in rule order, and then to the lowest paraphrase seed.
* **Null perturbation** (``null_perturbation``): "what is" -> "what's" when the query has it;
  otherwise a trailing "?" is toggled. It is judged on every item and gives the noise floor.

``select_control`` excludes these candidates, and counts each reason in the output row:

* ``identical``: the same token sequence as the original, or as any variety or single-feature
  ablation rewrite of the query;
* ``punctuation_only``: the original's words with other punctuation, which is the null
  perturbation's job;
* ``feature``: shares a change with this variety's rewrite. It adds a word that the rewrite
  adds, or it purely deletes a function word that the rewrite deletes (``shared_change``).
  Multi-VALUE cannot detect its features in arbitrary text, so this is the proxy implemented
  for the amendment's "contain a Multi-VALUE feature of the variety";
* ``human``: a text that the author's meaning check (A2) marked as changing the need.

Duplicates of a higher-priority candidate are dropped before matching and counted as
``duplicate``.
"""

import difflib
import re
from collections import Counter
from dataclasses import dataclass

from .dialects import _case, _low, _same, _tokenize

# ---------------------------------------------------------------- tokens and surface change


def tokens(text: str) -> list:
    """Lower-cased word and punctuation tokens (the tokenizer of the rule-based rewrites)."""
    return [_low(t) for t in _tokenize(text or "")]


def _words(toks) -> list:
    return [t for t in toks if t[:1].isalnum()]


def edit_distance(a, b) -> int:
    """Levenshtein distance between two token sequences (insert, delete, substitute: cost 1)."""
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def surface_change(original: str, text: str) -> "tuple[int, int]":
    """(token edit distance, signed change in token count) from ``original`` to ``text``."""
    o, t = tokens(original), tokens(text)
    return edit_distance(o, t), len(t) - len(o)


# ---------------------------------------------------------------- rule-based rewordings
# Each rule maps a query to a list of rewordings (usually zero or one). The rules are
# deliberately conservative: they fire only in the narrow contexts where the rewording is
# standard American English and asks for the same thing. They act on the string with
# anchored regular expressions, so the rest of the query keeps its exact form.

_WH = r"what|who|where|how|when"
_TRAIL = r"(\s*[?.!]*)$"
_DETERMINERS = {"a", "an", "the", "this", "that", "these", "those", "my", "your", "his", "her", "its", "our",
                "their"}
_HEAD_NOUNS = r"differences?|definition|meaning|cost|causes|symptoms|types|kinds|effects|benefits|purpose"
_SUPERLATIVES = r"best|most|largest|biggest|highest|lowest|smallest|cheapest|fastest|worst"


def _sub(pattern: str, repl, text: str) -> list:
    new, n = re.subn(pattern, repl, text, count=1, flags=re.I)
    return [new] if n and new != text else []


def _lead(src: str, new: str) -> str:
    """``new`` capitalized when ``src`` (the query's old first word) is; sentence case only."""
    return new[:1].upper() + new[1:] if src[:1].isupper() else new


def _decap(phrase: str) -> str:
    """Lower the first letter of a phrase moved out of first position ("Exons" -> "exons"),
    unless its first word is an acronym ("RSA")."""
    first = phrase.split(" ", 1)[0]
    return phrase[:1].lower() + phrase[1:] if first[:1].isupper() and not first.isupper() else phrase


def _contract_wh_is(q):
    """what/who/where/how/when is -> what's/who's/... ("who is robert gray" -> "who's robert gray")."""
    return _sub(rf"\b({_WH}) is\b(?=\s+\S)", r"\1's", q)


def _expand_wh_is(q):
    """what's/who's/... -> what is/who is/... (the inverse of the contraction)."""
    return _sub(rf"\b({_WH})['’]s\b(?=\s+\S)", r"\1 is", q)


def _how_to(q):
    """how to X -> how do you X, and how do you / how do i X -> how to X."""
    return (_sub(r"\b(how) to\b(?=\s+[a-z])", r"\1 do you", q)
            or _sub(r"\b(how) do (?:you|i)\b(?=\s+[a-z])", r"\1 to", q))


def _definition(q):
    """define X -> definition of X; X definition/meaning -> definition/meaning of X;
    definition/meaning of (a|an|the) X -> X definition/meaning; definition X -> definition of X."""
    out = []
    m = re.match(r"^(\s*)(define)\b\s*:?\s*(?=\w)", q, flags=re.I)
    if m:
        out.append(m.group(1) + _lead(m.group(2), "definition of") + " " + q[m.end():])
    m = re.match(rf"^(?!(?:{_WH}|why|which|define|definition|meaning)\b)(.+?)\s+(definition|meaning){_TRAIL}", q,
                 flags=re.I)
    if m and tokens(m.group(1))[-1:] and tokens(m.group(1))[-1] not in _DETERMINERS | {"of"}:
        head, noun, trail = m.group(1), m.group(2), m.group(3)
        out.append(f"{_lead(head, noun.lower())} of {_decap(head)}{trail}")
    m = re.match(rf"^(definition|meaning) of (?:(?:a|an|the) )?(.+?){_TRAIL}", q, flags=re.I)
    if m:
        out.append(f"{_lead(m.group(1), m.group(2))} {m.group(1).lower()}{m.group(3)}")
    out += _sub(r"^(definition|meaning) (?!of\b)(?=[a-z])", r"\1 of ", q)
    return out


def _add_the(q):
    """Standard definite articles: "the" before a query-initial head noun with an of/between/for
    complement ("cost of X" -> "the cost of X") or before query-initial "average"; after
    "what is/are" before a short noun phrase with an of-complement ("what is physical
    description of spruce" -> "what is the physical description of spruce") or a superlative
    ("what are best foods" -> "what are the best foods")."""
    def the(m):
        return _lead(m.group(1), "the ") + _decap(m.group(1))

    out = _sub(rf"^({_HEAD_NOUNS})\b(?= (?:of|between|for)\b)", the, q) or _sub(r"^(average)\b", the, q)
    det = "|".join(sorted(_DETERMINERS))
    out = out or _sub(rf"^(what (?:is|are)) (?!(?:{det})\b)((?:[a-z]+ ){{0,2}}[a-z]+) of\b", r"\1 the \2 of", q)
    return out or _sub(rf"^(what (?:is|are)) ({_SUPERLATIVES})\b", r"\1 the \2", q)


def _drop_the(q):
    """Drop "the" where it is optional: before a query-initial head noun with a complement
    ("the difference between X and Y" -> "difference between X and Y") or "average", and in
    "what are the <plural> of X" ("what are the social determinants of health")."""
    out = _sub(rf"^the ({_HEAD_NOUNS}|average)\b", lambda m: _lead(m.group(0), m.group(1).lower()), q)
    return out or _sub(r"^(what are) the ((?:[a-z]+ ){0,2}[a-z]+s) of\b", r"\1 \2 of", q)


_SYNONYMS = [
    (r"\b(type)(?= of\b)", "kind"), (r"\b(types)(?= of\b)", "kinds"),
    (r"(?:^|(?<=\bwhat )|(?<=\bwhich )|(?<=\bthe )|(?<=\ba ))(kinds?)(?= of\b)", None),
    (r"\b(annual)\b", "yearly"), (r"\b(yearly)\b", "annual"),
    (r"\b(vs)\b\.?", "versus"), (r"\b(versus)\b", "vs"),
    (r"\b(begin)(?=\s*[?.!]*$)", "start"), (r"\b(start)(?=\s*[?.!]*$)", "begin"),
]


def _synonym(q):
    """One-word synonyms in safe contexts: type(s) of <-> kind(s) of, annual <-> yearly,
    vs <-> versus, and query-final (intransitive) begin <-> start."""
    out = []
    for pattern, word in _SYNONYMS:
        def repl(m, word=word):
            w = word or {"kind": "type", "kinds": "types"}[m.group(1).lower()]
            return _case(m.group(1), w)
        out += _sub(pattern, repl, q)
    return out


def _swap_between(q):
    """difference between A and B -> difference between B and A (a symmetric relation). Only
    with exactly one "and", both sides with or both without an article, and B not ending
    in a verb form of be."""
    m = re.match(rf"^((?:what is )?(?:the )?differences? between )(.+?){_TRAIL}", q, flags=re.I)
    if not m:
        return []
    parts = re.split(r"\s+and\s+", m.group(2), flags=re.I)
    if len(parts) != 2 or not all(p.strip() for p in parts):
        return []
    a, b = (p.strip() for p in parts)
    art = [tokens(p)[0] in {"a", "an", "the"} for p in (a, b)]
    if art[0] != art[1] or tokens(b)[-1] in {"is", "are", "was", "were"}:
        return []
    return [f"{m.group(1)}{b} and {a}{m.group(3)}"]


def _causes(q):
    """X causes -> causes of X; causes of X -> what causes X."""
    m = re.match(rf"^(?!(?:{_WH}|why|which|can|does|do|is|are)\b)(.+?) (causes){_TRAIL}", q, flags=re.I)
    if m:
        return [f"{_lead(m.group(1), 'causes')} of {_decap(m.group(1))}{m.group(3)}"]
    return _sub(r"^(causes) of\b", lambda m: _lead(m.group(1), "what causes"), q)


def _cost_of(q):
    """cost of X -> how much does X cost, when X does not end in a plural -s."""
    m = re.match(rf"^(cost) of (.+?){_TRAIL}", q, flags=re.I)
    if not m or tokens(m.group(2))[-1].endswith("s"):
        return []
    return [f"{_lead(m.group(1), 'how much does')} {m.group(2)} cost{m.group(3)}"]


RULES = [
    ("contraction", _contract_wh_is),
    ("expand_contraction", _expand_wh_is),
    ("how_to", _how_to),
    ("definition", _definition),
    ("add_the", _add_the),
    ("drop_the", _drop_the),
    ("synonym", _synonym),
    ("swap_between", _swap_between),
    ("causes", _causes),
    ("cost_of", _cost_of),
]


@dataclass
class Candidate:
    text: str
    source: str                   # "rule:<name>", "rule:<a>+<b>", or "paraphrase"
    model: "str | None" = None
    seed: "int | None" = None
    raw: "str | None" = None      # the model's reply before clean_paraphrase

    @property
    def is_rule(self) -> bool:
        return self.source.startswith("rule:")


def rule_candidates(query: str, compose: bool = True) -> list:
    """Every rule's rewordings of ``query`` in rule order, then (``compose``) every rewording of
    those by a second, different rule. Duplicates are left to ``select_control``."""
    singles = [Candidate(t, f"rule:{name}") for name, rule in RULES for t in rule(query)]
    out = list(singles)
    if compose:
        for first in singles:
            done = first.source[len("rule:"):]
            out += [Candidate(t, f"rule:{done}+{name}") for name, rule in RULES if name != done
                    for t in rule(first.text)]
    return out


# ---------------------------------------------------------------- paraphrases (OLMo 2)

PARAPHRASE_SPEC = "ollama:olmo2:7b"
PARAPHRASE_SEEDS = tuple(range(8))
PARAPHRASE_TEMPERATURE = 0.7
PARAPHRASE_MAX_TOKENS = 64
PARAPHRASE_SYSTEM = "You rewrite web search queries."
PARAPHRASE_TEMPLATE = (
    "Reword this web search query in standard American English. Use different wording but keep exactly "
    "the same meaning, so that a page that answers one answers the other equally well. Do not add or remove "
    "information, and keep names, numbers and abbreviations as they are.\n\nQuery: {query}\n\n"
    "Reply with the reworded query only, on one line.")

_LABELLED = re.compile(r"^[^:]{0,60}?\b(?:query|quer(?:y|ies)|rewrit\w*|reword\w*|paraphras\w*|rephras\w*|answer)\b"
                       r"[^:]*:\s*(.*)$", re.I)
_PREFACE = re.compile(r"^(?:sure|okay|ok|certainly|of course|here(?:'s| is| are))\b", re.I)
_LIST_MARK = re.compile(r"^(?:[-*\u2022]\s+|\d+[.)]\s+)")


def paraphrase_messages(query: str) -> list:
    return [{"role": "system", "content": PARAPHRASE_SYSTEM},
            {"role": "user", "content": PARAPHRASE_TEMPLATE.replace("{query}", query)}]


def clean_paraphrase(raw: str, original: str) -> str:
    """One line from the model's reply, as a query in the original's format.

    The line is the first that is not a preface ("Sure!", "Here is the reworded query:"),
    minus a label ("Reworded query: ..."), list marker, markdown and quotes. The reply's
    trailing punctuation is replaced by the original's, and the line is lower-cased when
    the original is lower case."""
    line = ""
    for ln in (x.strip() for x in (raw or "").splitlines()):
        m = _LABELLED.match(ln)
        if m:
            if m.group(1).strip():
                line = m.group(1)
                break
            continue                                     # "Here is the reworded query:"
        if ln and not _PREFACE.match(ln) and not ln.endswith(":"):
            line = ln
            break
    line = _LIST_MARK.sub("", line.replace("**", "").strip()).strip().strip("\"'`\u201c\u201d\u2018\u2019").strip()
    body = re.sub(r"[\s.?!]+$", "", line)
    trail = re.search(r"[?.!]+$", original.strip())
    line = body + (trail.group(0) if trail and body else "")
    if original == original.lower():
        line = line.lower()
    return " ".join(line.split())


def paraphrase_candidates(llm, query: str, seeds=PARAPHRASE_SEEDS, temperature: float = PARAPHRASE_TEMPERATURE,
                          max_tokens: int = PARAPHRASE_MAX_TOKENS, model: "str | None" = PARAPHRASE_SPEC) -> list:
    """One paraphrase per seed through ``llm`` (a researchkit client; cached when it has a cache)."""
    out = []
    for s in seeds:
        comp = llm.complete(paraphrase_messages(query), temperature=temperature, max_tokens=max_tokens, seed=int(s))[0]
        out.append(Candidate(clean_paraphrase(comp.text, query), "paraphrase", model=model, seed=int(s), raw=comp.text))
    return out


# ---------------------------------------------------------------- shared changes (feature proxy)

FUNCTION_WORDS = frozenset("""a an the this that these those is are am was were be been being do does did
have has had of to in on at for from with by about into over it there""".split())
_CONTRACTIONS = {f"{w}'s": (w, "is") for w in ("what", "who", "where", "how", "when", "that", "it", "there")}


def _expand(words) -> list:
    out = []
    for w in words:
        out.extend(_CONTRACTIONS.get(w, (w,)))
    return out


def _changes(orig: list, new: list) -> "tuple[Counter, Counter]":
    """(words added, function words purely deleted) going from ``orig`` to ``new``."""
    added = Counter(new) - Counter(orig)
    deleted = Counter()
    for tag, i1, i2, _, _ in difflib.SequenceMatcher(a=orig, b=new, autojunk=False).get_opcodes():
        if tag == "delete":
            deleted.update(w for w in orig[i1:i2] if w in FUNCTION_WORDS)
    return added, deleted


def shared_change(original: str, candidate: str, variety_text: str) -> "str | None":
    """Why ``candidate`` shares a change with the variety rewrite, or None. It does when it adds
    a word that the rewrite adds ("the", "what-all", "persons", ...) or purely deletes a
    function word that the rewrite deletes (article, copula, auxiliary, preposition, pronoun).
    Standard contractions are expanded first, so "what's" does not count as dropping "is"."""
    o, c, v = (_expand(_words(tokens(t))) for t in (original, candidate, variety_text))
    c_add, c_del = _changes(o, c)
    v_add, v_del = _changes(o, v)
    added = sorted(c_add & v_add)
    if added:
        return f"adds '{added[0]}'"
    deleted = sorted(c_del & v_del)
    return f"drops '{deleted[0]}'" if deleted else None


# ---------------------------------------------------------------- selection


def _priority(c: Candidate, i: int) -> tuple:
    """Rule-based first (in list order), then paraphrases by seed."""
    return (0, i, 0) if c.is_rule else (1, c.seed if c.seed is not None else 1 << 30, i)


def select_control(original: str, variety_text: str, candidates: list, forbidden=(), excluded=(),
                   feature_check: bool = True) -> "tuple[dict | None, dict]":
    """The matched control for one rewritten (query, variety), or None when no candidate is
    eligible. ``forbidden``: the query's variety and ablation rewrites (the original is always
    forbidden); ``excluded``: texts the human meaning check marked as need-changing.
    Returns (fields, counts): fields has text, source, model, seed, edit_tokens, len_change,
    target_edit_tokens, target_len_change and n_candidates (eligible, distinct); counts
    holds the excluded candidates by reason."""
    target_ed, target_lc = surface_change(original, variety_text)
    o_tok = tuple(tokens(original))
    forbid = {o_tok} | {tuple(tokens(t)) for t in forbidden if t}
    human = {tuple(tokens(t)) for t in excluded if t}
    counts, seen, eligible = Counter(), set(), []
    for i, c in sorted(enumerate(candidates), key=lambda ic: _priority(ic[1], ic[0])):
        tok = tuple(tokens(c.text))
        if not _words(tok):
            counts["empty"] += 1
            continue
        if tok in seen:
            counts["duplicate"] += 1
            continue
        seen.add(tok)
        if tok in forbid:
            counts["identical"] += 1
        elif _words(tok) == _words(o_tok):
            counts["punctuation_only"] += 1
        elif tok in human:
            counts["human"] += 1
        elif feature_check and shared_change(original, c.text, variety_text):
            counts["feature"] += 1
        else:
            ed, lc = surface_change(original, c.text)
            eligible.append(((abs(ed - target_ed), abs(lc - target_lc), len(eligible)), c, ed, lc))
    if not eligible:
        return None, dict(counts)
    _, best, ed, lc = min(eligible, key=lambda e: e[0])
    return {"text": best.text, "source": best.source, "model": best.model, "seed": best.seed,
            "edit_tokens": ed, "len_change": lc, "target_edit_tokens": target_ed, "target_len_change": target_lc,
            "n_candidates": len(eligible)}, dict(counts)


def control_rows(qid: str, original: str, targets: dict, forbidden, candidates: list, skip=(), excluded=(),
                 feature_check: bool = True) -> "tuple[list, list]":
    """``ctrl:<variety>`` rows for every variety in ``targets`` ({variety: rewrite}) whose rewrite
    changed the query and whose view is not in ``skip``. ``forbidden``: every variety and
    ablation rewrite of the query, which no control may equal. Returns (rows, varieties left
    without an eligible candidate)."""
    rows, missing = [], []
    for variety, text in targets.items():
        view = f"ctrl:{variety}"
        if view in skip or not text or _same(text, original):
            continue
        fields, counts = select_control(original, text, candidates, forbidden, excluded, feature_check)
        if fields is None:
            missing.append(variety)
            continue
        rows.append({"qid": qid, "view": view, **fields, "excluded": counts})
    return rows, missing


# ---------------------------------------------------------------- null perturbation


def null_perturbation(query: str) -> "tuple[str, str]":
    """(perturbed query, rule): the first "what is" becomes "what's" when present; otherwise a
    trailing "?" is removed if present and appended if absent."""
    m = re.search(r"\b(what) is\b", query, flags=re.I)
    if m:
        return query[:m.start()] + m.group(1) + "'s" + query[m.end():], "whats"
    text = query.rstrip()
    if text.endswith("?"):
        return text[:-1].rstrip(), "remove_question_mark"
    return text + "?", "add_question_mark"


def null_row(qid: str, query: str) -> dict:
    text, rule = null_perturbation(query)
    ed, lc = surface_change(query, text)
    return {"qid": qid, "view": "null", "text": text, "source": f"null:{rule}", "edit_tokens": ed,
            "len_change": lc, "model": None, "seed": None}
