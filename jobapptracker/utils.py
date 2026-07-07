"""Utility functions for the job-posting parser."""

import logging
import re
import sys

logger = logging.getLogger("jobapptracker")

# Minimum text length considered "useful" after extraction
MIN_TEXT_LENGTH = 200


def setup_logging(level: int = logging.INFO) -> None:
    """Configure simple console logging for the package."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(level)


def clean_text(text: str) -> str:
    """Collapse whitespace and strip leading/trailing whitespace."""
    text = re.sub(r"\s+", " ", text).strip()
    return text


def split_list(text: str) -> list[str]:
    """Split a semicolon-separated string into a deduplicated list."""
    if not text:
        return []
    items = [item.strip() for item in text.split(";")]
    return list(dict.fromkeys(item for item in items if item))


def join_list(items: list[str]) -> str:
    """Join a list of items with semicolons."""
    return ";".join(item for item in items if item)


def is_low_quality(text: str) -> bool:
    """Return True if extracted text looks too short or low quality."""
    if not text:
        return True
    if len(text) < MIN_TEXT_LENGTH:
        return True
    # Check ratio of actual words to whitespace-heavy content
    words = text.split()
    if len(words) < 20:
        return True
    return False
