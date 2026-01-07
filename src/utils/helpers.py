"""
Shared helper utilities for TraceClean.
"""

from datetime import datetime


def normalize_text(value: str) -> str:
    """
    Normalize input text by trimming spaces
    and converting to lowercase.
    """
    if not value:
        return ""
    return value.strip().lower()


def safe_get(data: dict, key: str, default=None):
    """
    Safely get a value from a dictionary.
    """
    if not isinstance(data, dict):
        return default
    return data.get(key, default)


def current_timestamp() -> str:
    """
    Return current UTC timestamp in ISO format.
    """
    return datetime.utcnow().isoformat()


def format_confidence(label: str) -> str:
    """
    Format confidence labels consistently.
    """
    return f"{label.capitalize()} confidence"
