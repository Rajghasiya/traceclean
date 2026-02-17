"""
Configuration package for TraceClean.

Centralized, read-only configuration values used across
scanner, scorer, and reporting modules.

This layer intentionally contains no logic.
"""

from .settings import (
    PLATFORMS,
    DEFAULT_TIMEOUT,
    LOW_RISK_THRESHOLD,
    HIGH_RISK_THRESHOLD,
    ENABLE_USERNAME_SCAN,
    ENABLE_EMAIL_SCAN,
)

__all__ = [
    "PLATFORMS",
    "DEFAULT_TIMEOUT",
    "LOW_RISK_THRESHOLD",
    "HIGH_RISK_THRESHOLD",
    "ENABLE_USERNAME_SCAN",
    "ENABLE_EMAIL_SCAN",
]