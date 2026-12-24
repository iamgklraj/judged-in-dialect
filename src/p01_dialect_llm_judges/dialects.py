"""English-variety rewrites of queries.

A *transformer* turns a standard-English (SAE) query into a variant and reports which
features fired. Four backends share that interface, ``transform(text, qid=None)``:

* ``identity``    the SAE reference itself
* ``rules``       the small built-in rule set below: deterministic and dependency-free;
                  used by the tests and the smoke run, and for single-feature ablations
* ``multivalue``  Multi-VALUE dialect transformations (Ziems et al., ACL 2023);
                  optional dependency, imported lazily
* ``file``        precomputed variants in JSONL -- Multi-VALUE output produced in its own
                  environment, or a naturalistic query set such as the AAL queries

The built-in rules are crude, documented approximations of a few morphosyntactic
features that dialectology describes for several English varieties (comparable
features are catalogued in eWAVE and implemented in Multi-VALUE). They do NOT model any
variety: the study's varieties come from Multi-VALUE, and the naturalistic AAL queries
check that synthetic rewrites behave like real ones.
"""

import re
from dataclasses import asdict, dataclass, field
from typing import Callable

from researchkit import read_jsonl

from ._optional import require

MULTIVALUE_HINT = ("Install Multi-VALUE following https://github.com/SALT-NLP/multi-value (it also needs "
                   "spaCy/stanza models). If it does not install on this Python, generate variants in "
                   "another environment with scripts/make_variants_multivalue.py and use backend: file.")


@dataclass
class Variant:
    text: str
    features: list = field(default_factory=list)   # names of the features that changed the text


# ---------------------------------------------------------------- tokens

_TOKEN = re.compile(r"[A-Za-z0-9]+(?:['’\-.][A-Za-z0-9]+)*|[^\sA-Za-z0-9]")


def _tokenize(text: str) -> list:
    return _TOKEN.findall(text)


def _detokenize(tokens: list) -> str:
    s = " ".join(tokens)
    s = re.sub(r"\s+([?.!,;:%)\]}])", r"\1", s)
    return re.sub(r"([(\[{$])\s+", r"\1", s)


def _low(token: str) -> str:
    return token.lower().replace("’", "'")


def _case(src: str, new: str) -> str:
    """Give ``new`` the capitalization pattern of ``src``."""
    if len(src) > 1 and src.isupper():
        return new.upper()
    if src[:1].isupper():
        return new[:1].upper() + new[1:]
    return new


def _is_word(token: str) -> bool:
    return token[:1].isalnum()


# ---------------------------------------------------------------- features
# Each feature maps a token list to (new tokens, number of changes).

_NEGATED_BE_HAVE = {"isn't", "aren't", "hasn't", "haven't", "amn't"}


def _aint(toks):
    """Negated *be*/*have* become *ain't*: isn't/aren't/hasn't/haven't, is/are/am/has/have + not.
    Described for AAE and many other varieties."""
    out, n, i = [], 0, 0
    while i < len(toks):
        w = _low(toks[i])
        nxt = _low(toks[i + 1]) if i + 1 < len(toks) else ""
        if w in _NEGATED_BE_HAVE:
            out.append(_case(toks[i], "ain't"))
            n, i = n + 1, i + 1
        elif w in {"is", "are", "am", "has", "have"} and nxt == "not":
            out.append(_case(toks[i], "ain't"))
            n, i = n + 1, i + 2
        else:
            out.append(toks[i])
            i += 1
    return out, n


_NEGATORS = {"not", "never", "ain't", "no", "nobody", "nothing"}
_NPI = {"any": "no", "anything": "nothing", "anybody": "nobody", "anyone": "nobody",
        "anywhere": "nowhere", "ever": "never"}


def _negative_concord(toks):
    """After a negator in the same clause, any/anything/anybody/anyone/anywhere/ever become
    no/nothing/nobody/nobody/nowhere/never ("doesn't have any" -> "doesn't have no").
    Punctuation ends the clause."""
    out, n, negated = [], 0, False
    for t in toks:
        w = _low(t)
        if not _is_word(t):
            negated = False
        elif negated and w in _NPI:
            out.append(_case(t, _NPI[w]))
            n += 1
            continue
        elif w in _NEGATORS or w.endswith("n't"):
            negated = True
        out.append(t)
    return out, n


_BE_EXIST = {"is": "is", "are": "is", "was": "was", "were": "was"}


def _existential_it(toks):
    """Dummy *it* for existential *there*: there is/are -> it is, there's -> it's,
    is/are there -> is it ("is there a cure" -> "is it a cure"). Locative *there*
    (not adjacent to a form of be) is left alone."""
    out, n, i = list(toks), 0, 0
    while i < len(out):
        w = _low(out[i])
        nxt = _low(out[i + 1]) if i + 1 < len(out) else ""
        if w == "there" and nxt in _BE_EXIST:
            out[i], out[i + 1] = _case(out[i], "it"), _BE_EXIST[nxt]
            n, i = n + 1, i + 2
        elif w == "there's":
            out[i] = _case(out[i], "it's")
            n, i = n + 1, i + 1
        elif w in _BE_EXIST and nxt == "there":
            out[i], out[i + 1] = _case(out[i], _BE_EXIST[w]), "it"
            n, i = n + 1, i + 2
        else:
            i += 1
    return out, n


_WH_FRONT = {"what", "where", "who", "which"}
_WH_CONTRACTED = {"what's": "what", "where's": "where", "who's": "who"}


def _wh_in_situ(toks):
    """Leave the wh-word in place for a fronted copular question:
    "what is the capital of france" -> "the capital of france is what".
    Only applies when the query starts with what/where/who/which + is/are (or what's)."""
    end = len(toks)
    while end > 0 and not _is_word(toks[end - 1]):
        end -= 1                                   # trailing punctuation such as "?"
    words, trailing = toks[:end], toks[end:]
    if not words or not all(_is_word(t) for t in words):
        return toks, 0                             # punctuation inside the query: leave it alone
    low = [_low(t) for t in words]
    if len(low) >= 3 and low[0] in _WH_FRONT and low[1] in {"is", "are"}:
        rest, wh, be = words[2:], low[0], low[1]
    elif len(low) >= 2 and low[0] in _WH_CONTRACTED:
        rest, wh, be = words[1:], _WH_CONTRACTED[low[0]], "is"
    else:
        return toks, 0
    new = rest + [be, wh]
    if words[0][:1].isupper():                     # keep sentence capitalization
        new[0] = new[0][:1].upper() + new[0][1:]
    return new + trailing, 1


_COPULA_KEEP_AFTER = {"it", "that", "what", "this", "there", "here"}
_WH_ALL = {"what", "where", "who", "when", "why", "how", "which"}


def _copula_deletion(toks):
    """Delete *is*/*are* before a following word ("why is the sky blue" -> "why the sky
    blue"). Kept query-initially and before there/it (so yes/no questions stay
    questions), clause-finally, before a stranded wh-word, and after it/that/what/this/
    there/here, where copula absence is rare in the varieties that have the feature.
    Never deletes *am*."""
    out, n = [], 0
    for i, t in enumerate(toks):
        w = _low(t)
        if w in {"is", "are"}:
            prev = _low(toks[i - 1]) if i > 0 else ""
            has_next = i + 1 < len(toks) and _is_word(toks[i + 1])
            nxt = _low(toks[i + 1]) if has_next else ""
            wh_final = nxt in _WH_ALL and (i + 2 >= len(toks) or not _is_word(toks[i + 2]))
            if (i > 0 and has_next and prev not in _COPULA_KEEP_AFTER and not wh_final
                    and nxt not in {"there", "it"}):
                n += 1
                continue
        out.append(t)
    return out, n


_SUBJ_3SG = {"he", "she", "it"}
_ADVERBS = {"always", "usually", "often", "never", "still", "really", "just", "also", "sometimes", "only"}
_NOT_VERBS = {"is", "was", "has", "does", "this", "his", "its", "us", "yes", "plus", "thus", "less",
              "always", "sometimes", "perhaps", "unless", "across", "as"}


def _strip_verb_s(w: str) -> str:
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"                       # tries -> try
    if w.endswith(("ches", "shes", "sses", "xes", "zes", "oes")):
        return w[:-2]                             # watches -> watch, goes -> go
    return w[:-1]                                 # works -> work


def _third_person_s_drop(toks):
    """Verbal -s absence with third-person singular subjects: does -> do, doesn't -> don't,
    and he/she/it (+ one frequency adverb) + verb-s -> bare verb ("it rains" -> "it rain",
    "what does it mean" -> "what do it mean"); has -> have after he/she/it."""
    out, n = list(toks), 0
    for i, t in enumerate(toks):
        w = _low(t)
        if w == "does":
            out[i], n = _case(t, "do"), n + 1
            continue
        if w == "doesn't":
            out[i], n = _case(t, "don't"), n + 1
            continue
        j = i - 1
        if j >= 0 and _low(toks[j]) in _ADVERBS:
            j -= 1
        if j < 0 or _low(toks[j]) not in _SUBJ_3SG:
            continue
        if w == "has":
            out[i], n = _case(t, "have"), n + 1
        elif (len(w) > 3 and w.isalpha() and w.endswith("s") and w not in _NOT_VERBS
              and not w.endswith(("ss", "us", "is"))):
            out[i], n = _case(t, _strip_verb_s(w)), n + 1
    return out, n


_NUMBER_WORDS = {"two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
                 "twelve", "fifteen", "twenty", "thirty", "forty", "fifty", "hundred", "thousand",
                 "million", "billion"}
_IE_PLURALS = {"calories", "cookies", "movies", "pies", "ties", "lies", "zombies", "smoothies",
               "brownies", "selfies", "rookies", "hippies", "calorie"}
_OES_PLURALS = {"potatoes", "tomatoes", "heroes", "echoes", "vetoes", "torpedoes", "volcanoes", "mosquitoes"}
_INVARIANT = {"series", "species", "means", "news", "headquarters", "physics", "mathematics", "is", "was",
              "this", "its", "his", "us", "plus", "yes", "less", "gas", "bus", "lens", "chaos"}


def _is_numeral(w: str) -> bool:
    if w in _NUMBER_WORDS:
        return True
    try:
        return float(w.replace(",", "")) != 1.0
    except ValueError:
        return False


def _strip_noun_s(w: str):
    """Singular of a regular plural, or None when ``w`` does not look like one."""
    if w in _INVARIANT or len(w) < 3 or not w.endswith("s") or w.endswith(("ss", "us")):
        return None
    if w.endswith("ies"):
        return w[:-1] if w in _IE_PLURALS else w[:-3] + "y"     # calories -> calorie, cities -> city
    if w.endswith(("sses", "ches", "shes", "xes", "zes")):
        return w[:-2]                                            # boxes -> box
    if w in _OES_PLURALS:
        return w[:-2]                                            # potatoes -> potato
    return w[:-1]                                                # eggs -> egg


def _zero_plural_numeral(toks):
    """Plural -s absence after a numeral other than one ("2 eggs" -> "2 egg",
    "five years" -> "five year")."""
    out, n = list(toks), 0
    for i in range(1, len(toks)):
        if not toks[i][:1].isalpha() or not _is_numeral(_low(toks[i - 1])):
            continue
        singular = _strip_noun_s(_low(toks[i]))
        if singular:
            out[i], n = _case(toks[i], singular), n + 1
    return out, n


_A_IDIOMS = {"lot", "lots", "few", "little", "bit", "couple"}


def _article_omission(toks):
    """Zero article: drop the/a/an, except in quantifier idioms (a lot, a few, a little,
    a bit, a couple); never when nothing else would remain."""
    kept = [t for i, t in enumerate(toks)
            if _low(t) not in {"the", "a", "an"}
            or (_low(t) == "a" and i + 1 < len(toks) and _low(toks[i + 1]) in _A_IDIOMS)]
    if not any(_is_word(t) for t in kept):
        return toks, 0
    return kept, len(toks) - len(kept)


@dataclass(frozen=True)
class Feature:
    name: str
    apply: Callable
    summary: str


# Canonical application order: earlier features can bleed later ones (e.g. ain't removes
# the "is" that copula deletion would otherwise delete).
FEATURES = {f.name: f for f in [
    Feature("aint", _aint, "negated be/have -> ain't"),
    Feature("negative_concord", _negative_concord, "any/anything/... -> no/nothing/... after a negator"),
    Feature("existential_it", _existential_it, "existential there -> it"),
    Feature("wh_in_situ", _wh_in_situ, "what is X -> X is what"),
    Feature("copula_deletion", _copula_deletion, "drop is/are before a predicate"),
    Feature("third_person_s_drop", _third_person_s_drop, "does -> do; he/she/it + verb-s -> bare verb"),
    Feature("zero_plural_numeral", _zero_plural_numeral, "numeral + plural -> numeral + singular"),
    Feature("article_omission", _article_omission, "drop the/a/an"),
]}
ORDER = list(FEATURES)


# ---------------------------------------------------------------- transformers

class IdentityTransformer:
    name = "sae"

    def transform(self, text: str, qid=None) -> Variant:
        return Variant(text, [])


class RuleTransformer:
    """Applies a subset of the built-in features in canonical order."""

    def __init__(self, features, name: str = "rules"):
        unknown = [f for f in features if f not in FEATURES]
        if unknown:
            raise ValueError(f"unknown rule feature(s) {unknown}; known: {ORDER}")
        if not features:
            raise ValueError("a rules transformer needs at least one feature")
        self.name = name
        wanted = set(features)
        self.features = [f for f in ORDER if f in wanted]

    def transform(self, text: str, qid=None) -> Variant:
        toks, fired = _tokenize(text), []
        for name in self.features:
            toks, n = FEATURES[name].apply(toks)
            if n:
                fired.append(name)
        return Variant(_detokenize(toks) if fired else text, fired)


class MultiValueTransformer:
    """Multi-VALUE, either a named dialect (a class in ``multivalue.Dialects``, e.g.
    ``AfricanAmericanVernacular``) or an explicit feature list. Class and feature names
    differ between releases -- check them against the installed package. Fired features
    are read from the dialect's ``executed_rules`` when the release exposes it."""

    def __init__(self, dialect: "str | None" = None, features: "list | None" = None, name: str = "multivalue"):
        mv = require("multivalue", MULTIVALUE_HINT)
        dialects = getattr(mv, "Dialects", mv)
        self.name = name
        if features:
            ctor = getattr(dialects, "DialectFromFeatureList", None)
            if ctor is None:
                raise RuntimeError("this multivalue release has no DialectFromFeatureList; run single-feature "
                                   "ablations with backend: rules or precompute them into a file")
            self._dialect = ctor(feature_list=list(features))
        else:
            cls = getattr(dialects, dialect or "", None)
            if cls is None:
                known = sorted(n for n in dir(dialects) if n.endswith(("Dialect", "Vernacular")))
                raise ValueError(f"multivalue has no dialect '{dialect}'; available: {known[:60]}")
            self._dialect = cls()

    def transform(self, text: str, qid=None) -> Variant:
        out = self._dialect.transform(text)
        rules = getattr(self._dialect, "executed_rules", None) or {}
        fired = sorted({str(r.get("type", "?")) for r in rules.values()}) if isinstance(rules, dict) else []
        return Variant(out, fired)


class FileVariants:
    """Variants read from JSONL rows ``{"qid", "view", "text", "features"?}``; rows for other
    views are ignored. A query without a row has no variant (reported, not judged)."""

    def __init__(self, path, view: str):
        self.name = view
        self.rows = {str(r["qid"]): r for r in read_jsonl(path) if r.get("view", view) == view}
        if not self.rows:
            raise ValueError(f"{path} has no rows for view '{view}'")

    def transform(self, text: str, qid=None) -> "Variant | None":
        row = self.rows.get(str(qid))
        return None if row is None else Variant(row["text"], list(row.get("features") or []))


def build_transformer(spec: dict):
    """``spec`` is one entry of ``varieties`` in the config."""
    backend = spec.get("backend", "rules")
    name = spec.get("name", backend)
    if backend == "identity":
        return IdentityTransformer()
    if backend == "rules":
        return RuleTransformer(spec.get("features") or [], name=name)
    if backend == "multivalue":
        return MultiValueTransformer(dialect=spec.get("dialect"), features=spec.get("features"), name=name)
    if backend == "file":
        return FileVariants(spec["path"], view=spec.get("view", name))
    raise ValueError(f"unknown variety backend '{backend}' (identity, rules, multivalue, file)")


# ---------------------------------------------------------------- variant sets

@dataclass
class VariantRecord:
    qid: str
    view: str            # "sae", a variety name, "feat:<feature>" for an ablation, or a control view
    kind: str            # reference | variety | ablation | control
    text: str
    features: list = field(default_factory=list)
    changed: bool = False
    kept: bool = True
    filter_score: "float | None" = None
    filter_reason: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def _same(a: str, b: str) -> bool:
    return " ".join(a.split()).lower() == " ".join(b.split()).lower()


def generate_variants(queries: dict, varieties: list, ablations: "dict | None" = None,
                      controls: "dict | None" = None) -> list:
    """SAE reference + one record per (query, variety) + one per (query, ablated feature) + one
    per (query, control view).

    ``controls`` is the config section ``{backend: file, path, views: [...]}``: precomputed
    control rewrites (``scripts/make_controls.py``), e.g. ``ctrl:<variety>`` (the matched
    standard-English control of that variety's rewrite) and ``null`` (the null perturbation).
    Control views are judged on the RQ1 pairs only (they are not varieties) and the meaning
    filter never drops them: their validity comes from the human meaning check."""
    names = [v.get("name") for v in varieties]
    if any(not n for n in names) or len(set(names)) != len(names) or "sae" in names:
        raise ValueError(f"variety names must be unique, non-empty, and not 'sae': {names}")
    control_views = list((controls or {}).get("views") or [])
    if not all(isinstance(v, str) and v for v in control_views):
        raise ValueError(f"control view names must be non-empty strings (in YAML, quote \"null\"): {control_views}")
    clash = sorted(set(control_views) & ({"sae"} | set(names)) | {v for v in control_views if v.startswith("feat:")})
    if clash or len(set(control_views)) != len(control_views):
        raise ValueError("control views must be unique and differ from 'sae', the varieties and feat:*: "
                         f"{control_views}")
    records = [VariantRecord(qid, "sae", "reference", text) for qid, text in queries.items()]

    def add(transformer, view: str, kind: str):
        for qid, text in queries.items():
            v = transformer.transform(text, qid=qid)
            if v is None:
                records.append(VariantRecord(qid, view, kind, "", kept=False, filter_reason="no variant"))
            else:
                records.append(VariantRecord(qid, view, kind, v.text, list(v.features), changed=not _same(v.text, text)))

    for spec in varieties:
        add(build_transformer(spec), spec["name"], "variety")
    if ablations:
        backend = ablations.get("backend", "rules")
        for feat in ablations.get("features") or []:
            if backend == "rules":
                tr = RuleTransformer([feat])
            elif backend == "file":            # rows with view "feat:<feature>" (make_variants_multivalue.py --feature)
                tr = FileVariants(ablations["path"], view=f"feat:{feat}")
            else:
                tr = MultiValueTransformer(features=[feat])
            add(tr, f"feat:{feat}", "ablation")
    if control_views:
        if controls.get("backend", "file") != "file":
            raise ValueError("controls need backend: file (rows written by scripts/make_controls.py)")
        for view in control_views:
            add(FileVariants(controls["path"], view=view), view, "control")
    return records


def apply_filter(records: list, filt) -> None:
    """Run the meaning-preservation filter on every changed variety and ablation rewrite (in
    place). Control rewrites are never filtered (amendment A2: the human check validates them)."""
    sae = {r.qid: r.text for r in records if r.view == "sae"}
    for r in records:
        if r.kind in ("reference", "control") or not r.kept or not r.changed:
            continue
        res = filt.check(sae[r.qid], r.text)
        r.kept, r.filter_score, r.filter_reason = res.keep, res.score, res.reason


class Views:
    """Kept query texts by (qid, view), plus which views were actually rewritten."""

    def __init__(self, records: list):
        self.text = {(r.qid, r.view): r.text for r in records if r.kept}
        self.changed = {(r.qid, r.view) for r in records if r.kept and r.changed}
        self.kind = {}
        for r in records:
            self.kind.setdefault(r.view, r.kind)
        self.names = list(self.kind)           # sae first, then varieties, ablations, controls

    def get(self, qid: str, view: str) -> "str | None":
        return self.text.get((qid, view))

    def varieties(self) -> list:
        """'sae' followed by the variety views (no ablations, no controls)."""
        return [v for v in self.names if self.kind[v] in ("reference", "variety")]

    def controls(self) -> list:
        """The control views (``ctrl:<variety>``, ``null``), which only RQ1 judges."""
        return [v for v in self.names if self.kind[v] == "control"]

    def queries(self, view: str) -> dict:
        return {q: t for (q, v), t in self.text.items() if v == view}
