"""Optional, question-only lexical scoring with conservative English morphology."""
from __future__ import annotations

from collections import Counter
from functools import lru_cache
import re

import numpy as np

# These terms still contribute to ranking, especially when no topic is named.
# Keep negation, quantities and temporal relations at full weight.
_LIGHT = frozenset("""
    a about an and are as at be been being by can could did do does doing for from
    had has have he her hers him his how i if in is it its just me my of on or our
    please she should tell that the their them there these they this those to was
    we were what when where which who whom whose why will with would you your
""".split())


def _stem(word: str) -> str:
    """Fold common suffixes only in the secondary representation."""
    if word.endswith(("'s", "’s")):
        word = word[:-2]
    if not word.isascii() or not word.isalpha() or len(word) <= 3:
        return word
    if len(word) > 4 and word.endswith(("ies", "ied")):
        return word[:-3] + "y"
    if word.endswith(("ches", "shes", "xes", "sses")):
        return word[:-2]
    if word.endswith("s") and not word.endswith(("ss", "us", "is")):
        word = word[:-1]
    for suffix in ("ing", "ed"):
        if word.endswith(suffix) and len(word) >= len(suffix) + 3:
            word = word[:-len(suffix)]
            if word[-1] == word[-2] and word[-1] in "bdgmnprt":
                word = word[:-1]
            break
    if len(word) >= 4 and word.endswith("e") and not word.endswith("ee"):
        word = word[:-1]
    return word


def lexical_scores(texts: list[str], query: str) -> np.ndarray:
    """One score per original view. Preserve speaker and exact spelling cues.

    Known speaker prefixes get reduced weight only when repeated in a sizable
    share of the collection. No examples, question labels or answer fields
    are used. The small morphology cache is local to this one eligible bank.
    """
    from .retrieval import BM25, tokenize

    stem = lru_cache(maxsize=None)(_stem)
    prefixes = Counter(match[1] for text in texts
                       if (match := re.match(r"^([^:\n]{1,48}): ", text)))
    speakers = {w for p, count in prefixes.items() if count >= max(2, len(texts) / 20)
                for w in tokenize(p)}
    exact = BM25(texts)
    folded = BM25([" ".join(stem(w) for w in tokenize(text)) for text in texts])
    result = np.zeros(len(texts), dtype=float)
    for word, count in Counter(tokenize(query)).items():
        key = word[:-2] if word.endswith(("'s", "’s")) else word
        weight = 0.08 if key in _LIGHT else 0.2 if key in speakers else 1.0
        result += count * weight * (exact.score(word) + 2 * folded.score(stem(word))) / 3
    return result
