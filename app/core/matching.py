"""Boundary-safe skill and keyword matching helpers."""

import re

_SHORT_SKILL_SYMBOLS = frozenset({"c", "r"})
_WHITESPACE_RE = re.compile(r"\s+")
_SPLIT_TARGET_RE = re.compile(r"[/&]")


def normalize_skill(value: str) -> str:
    """Normalize a skill or keyword string by trimming, lowercasing, and collapsing spaces."""
    if not isinstance(value, str):
        return ""
    return _WHITESPACE_RE.sub(" ", value.strip().lower())


def contains_token(haystack: str, needle: str) -> bool:
    """Return True if normalized needle appears as a boundary-delimited token in haystack."""
    norm_haystack = normalize_skill(haystack)
    norm_needle = normalize_skill(needle)
    if not norm_haystack or not norm_needle:
        return False
    pattern = rf"(?<![a-z0-9]){re.escape(norm_needle)}(?![a-z0-9])"
    return re.search(pattern, norm_haystack) is not None


def _is_matchable_part(part: str) -> bool:
    """Return True for non-trivial tokens (length >= 2) or recognized 1-char symbols."""
    return len(part) >= 2 or part in _SHORT_SKILL_SYMBOLS


def skill_matches(candidate: str, target: str) -> bool:
    """Match a candidate skill against a single or multi-part ('/' or '&') target skill."""
    cand = normalize_skill(candidate)
    tgt = normalize_skill(target)
    if not cand or not tgt:
        return False
    if cand == tgt:
        return True

    parts = [normalize_skill(part) for part in _SPLIT_TARGET_RE.split(tgt)]
    for part in parts:
        if not part:
            continue
        if cand == part:
            return True
        if _is_matchable_part(part) and contains_token(cand, part):
            return True
        if _is_matchable_part(cand) and _is_matchable_part(part) and contains_token(part, cand):
            return True
    return False
