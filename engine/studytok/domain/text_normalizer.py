"""Pure text normalization for TTS spoken text using pronunciation dictionaries."""

from __future__ import annotations

import re
from collections.abc import Iterable

_PROTECTED_PATTERN = r"https?://\S+|`[^`]+`"


def normalize_spoken_text(
    text: str,
    replacements: dict[str, str],
    case_sensitive: Iterable[str] = (),
) -> str:
    """Replace technical terms with TTS-friendly pronunciations while preserving URLs and code.

    Matches whole-word boundaries only and applies replacements in a single pass so
    longer terms win (e.g. 'NoSQL' before 'SQL') and replacements never re-trigger.
    """
    if not text or not replacements:
        return text

    cs_set = set(case_sensitive)
    exact_map: dict[str, str] = {}
    lower_map: dict[str, str] = {}

    for term, spoken in replacements.items():
        if not term:
            continue
        if term in cs_set:
            exact_map[term] = spoken
        else:
            lower_map[term.lower()] = spoken

    sorted_terms = sorted((t for t in replacements if t), key=len, reverse=True)
    if not sorted_terms:
        return text

    terms_pattern = "|".join(re.escape(term) for term in sorted_terms)
    combined = re.compile(
        rf"(?P<protected>{_PROTECTED_PATTERN})|(?<!\w)(?P<term>{terms_pattern})(?!\w)",
        flags=re.IGNORECASE,
    )

    def _replace(match: re.Match[str]) -> str:
        if match.group("protected") is not None:
            return match.group(0)
        matched = match.group("term")
        if matched in exact_map:
            return exact_map[matched]
        return lower_map.get(matched.lower(), matched)

    return combined.sub(_replace, text)
