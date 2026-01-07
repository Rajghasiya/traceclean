"""
Utility helpers package.

Contains small, reusable helper functions that support
the core scanner, scorer, and report modules.

These utilities do not contain business logic.
"""

from .helpers import (
    normalize_text,
    safe_get,
    current_timestamp,
    format_confidence,
)

__all__ = [
    "normalize_text",
    "safe_get",
    "current_timestamp",
    "format_confidence",
]