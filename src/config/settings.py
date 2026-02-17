"""
Global configuration values for TraceClean.

These settings define default behavior and limits.
They are intentionally static in Phase-1.
"""

# ---------------------------
# Scanner configuration
# ---------------------------

PLATFORMS = [
    "github",
    "linkedin",
    "reddit",
    "instagram",
    "facebook",
    "x",
]

DEFAULT_TIMEOUT = 6  # seconds


# ---------------------------
# Feature toggles
# ---------------------------

ENABLE_USERNAME_SCAN = True
ENABLE_EMAIL_SCAN = True


# ---------------------------
# Risk scoring thresholds
# ---------------------------

LOW_RISK_THRESHOLD = 8
HIGH_RISK_THRESHOLD = 18