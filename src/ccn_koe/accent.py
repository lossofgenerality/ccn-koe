"""Japanese accent at the level of sounds.

A voice blend gives the timbre; these rules change the English sounds the way
a Japanese speaker of English often does. Level 0 changes nothing; each level
adds rules to the one before. The rules are our own, written from the general
phonology of Japanese (no "th" sounds, one liquid ɾ, no v, no ʌ).
"""
from __future__ import annotations

import re

LEVELS: list[list[tuple[str, str]]] = [
    [],
    # 1: "th" becomes s/z; English r becomes the Japanese flap.
    [("θ", "s"), ("ð", "z"), ("ɹ", "ɾ")],
    # 2: also v becomes b, ʌ becomes a, and l becomes the flap.
    [("v", "b"), ("ʌ", "a"), ("l", "ɾ")],
]
MAX_LEVEL = len(LEVELS) - 1


def apply(phonemes: str, level: int) -> str:
    if not 0 <= level <= MAX_LEVEL:
        raise ValueError(f"accent level {level} out of 0-{MAX_LEVEL}")
    for rules in LEVELS[1 : level + 1]:
        for a, b in rules:
            phonemes = re.sub(a, b, phonemes)
    return phonemes
