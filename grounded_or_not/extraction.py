"""Simple, deterministic extraction of sentence-sized candidate claims."""

import re


def extract_claims(answer: str) -> list[str]:
    """Split answer text into candidate claims, preserving useful punctuation.

    Sentence boundaries and semicolons are handled; commas and conjunctions are
    kept intact because splitting them can destroy qualifications and numbers.
    """
    if not answer or not answer.strip():
        return []
    parts = re.split(r"(?<=[.!?])\s+|\s*;\s*", answer.strip())
    return [part.strip() for part in parts if part.strip()]
