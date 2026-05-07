"""Basic deduplication: articles sharing the same content_hash are already
blocked at fetch time; this module handles near-duplicate detection by
comparing normalised titles."""
import re
from difflib import SequenceMatcher


def normalise(text: str) -> str:
    return re.sub(r"\W+", " ", text.lower()).strip()

def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, normalise(a), normalise(b)).ratio()

def is_duplicate(title_a: str, title_b: str, threshold: float = 0.85) -> bool:
    return similarity(title_a, title_b) >= threshold
