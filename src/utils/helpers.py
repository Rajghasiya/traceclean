"""
Shared helper utilities for TraceClean to ensure consistent and safe data handling.
"""

from datetime import datetime
from typing import Any


def normalize_text(value: str) -> str:
    """
    Normalize input text by trimming spaces and converting to lowercase.
    Returns empty string for non-string inputs to prevent errors.
    """
    if not isinstance(value, str) or not value:
        return ""
    return value.strip().lower()


def safe_get(data: dict, key: str, default=None) -> Any:
    """
    Safely get a value from a dictionary, returning a default if the key is missing
    or if the input is not a dictionary, to avoid runtime errors.
    """
    if not isinstance(data, dict):
        return default
    return data.get(key, default)


def current_timestamp() -> str:
    """
    Return current UTC timestamp in ISO format.
    Useful for consistent time recording across the application.
    """
    return datetime.utcnow().isoformat()


def format_confidence(label: str) -> str:
    """
    Format confidence labels consistently for clear and uniform output.
    """
    return f"{label.capitalize()} confidence"


def is_non_empty_string(value) -> bool:
    """
    Check if the value is a non-empty string after stripping whitespace.
    Helps validate string inputs before processing.
    """
    return isinstance(value, str) and bool(value.strip())
