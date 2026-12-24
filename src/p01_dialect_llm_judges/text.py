"""Small text helpers shared by the lexical filter and the synthetic fixtures.

Deliberately simple -- regex word tokens, a short stopword list, a light stemmer --
because these helpers only need to be predictable, not linguistically complete.
"""

import re

_APOSTROPHES = str.maketrans({"’": "'", "‘": "'", "`": "'"})
_WORD = re.compile(r"[a-z0-9]+(?:['\-][a-z0-9]+)*")

# Function words, including the forms the rule-based rewrites introduce
# (ain't, do/don't, no/nothing, it), so those rewrites never change content words.
STOPWORDS = frozenset("""
a an the this that these those it its it's there here
is are am was were be been being ain't isn't aren't wasn't weren't
do does did don't doesn't didn't have has had haven't hasn't
not no never any nothing anything nobody anybody anyone nowhere anywhere ever
what what's when where which who whom whose why how many much
i me my you your we our they their he him his she her
of in on at for to from by with about after before into over under than as
and or but if so then also just only very can could will would should may might must
""".split())


def normalize(text: str) -> str:
    """Lowercase and map typographic apostrophes to ASCII."""
    return text.translate(_APOSTROPHES).lower()


def words(text: str) -> list:
    return _WORD.findall(normalize(text))


def content_words(text: str) -> list:
    """Word tokens that are not stopwords, in order (duplicates kept)."""
    return [w for w in words(text) if w not in STOPWORDS]


def light_stem(word: str) -> str:
    """Strip one plural / third-person -s ending so inflected and bare forms meet:
    eggs~egg, watches~watch, tries~try, calories~calorie. Consistency matters here,
    not correctness: both forms of a word must map to the same stem."""
    w = word
    if len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us", "is")):
        w = w[:-1]
    if len(w) > 3 and w.endswith("ie"):
        w = w[:-2] + "y"
    elif len(w) > 3 and w.endswith(("che", "she", "sse", "xe", "ze")):
        w = w[:-1]
    elif len(w) > 3 and w.endswith("oe"):
        w = w[:-1]
    return w


def overlap(query_words, passage_words, stem: bool = False) -> float:
    """Fraction of distinct query words that occur in the passage (0 for an empty query)."""
    f = light_stem if stem else (lambda w: w)
    q = {f(w) for w in query_words}
    if not q:
        return 0.0
    p = {f(w) for w in passage_words}
    return len(q & p) / len(q)
