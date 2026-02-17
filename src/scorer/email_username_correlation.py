

"""
Email ↔ Username Correlation Engine
----------------------------------
Analyzes structural and pattern-based relationships between
email local-parts and observed username variants.

This engine infers correlation signals only. It does NOT
assert identity ownership.
"""

import re
from typing import List, Dict


def correlate_email_username(email: str, usernames: List[str]) -> Dict:
    """
    Correlate an email address with observed username variants.

    Args:
        email (str): Email address under analysis.
        usernames (List[str]): Observed usernames across platforms.

    Returns:
        dict: {
            "correlation_score": float (0.0 - 1.0),
            "correlation_type": str,
            "correlation_factors": list[str],
            "correlation_caveats": list[str]
        }
    """
    if not email or not isinstance(email, str):
        return _empty_result("No valid email provided for correlation.")

    if not usernames or not isinstance(usernames, list):
        return _empty_result("No usernames provided for correlation.")

    local_part = _extract_local_part(email)
    if not local_part:
        return _empty_result("Unable to extract email local-part.")

    normalized_usernames = [
        _normalize_token(u) for u in usernames if isinstance(u, str)
    ]

    if not normalized_usernames:
        return _empty_result("No valid usernames after normalization.")

    factors = []
    caveats = ["Correlation does not imply account ownership."]

    # Strong structural overlap
    if any(local_part == u for u in normalized_usernames):
        factors.append("Email local-part directly matches observed username.")
        return {
            "correlation_score": 0.8,
            "correlation_type": "STRUCTURAL_MATCH",
            "correlation_factors": factors,
            "correlation_caveats": caveats,
        }

    # Token-based overlap (moderate)
    token_overlap = _token_overlap(local_part, normalized_usernames)
    if token_overlap >= 0.5:
        factors.append("Email local-part shares common tokens with usernames.")
        return {
            "correlation_score": round(0.5 + token_overlap * 0.3, 2),
            "correlation_type": "PATTERN_OVERLAP",
            "correlation_factors": factors,
            "correlation_caveats": caveats,
        }

    return {
        "correlation_score": 0.2,
        "correlation_type": "NO_STRONG_CORRELATION",
        "correlation_factors": ["No meaningful structural overlap detected."],
        "correlation_caveats": caveats,
    }


# -----------------------
# Internal helpers
# -----------------------

def _extract_local_part(email: str) -> str:
    """
    Extract and normalize the local-part of an email address.
    """
    if "@" not in email:
        return ""

    return _normalize_token(email.split("@", 1)[0])


def _normalize_token(value: str) -> str:
    """
    Normalize a string by lowercasing and removing separators.
    """
    value = value.lower()
    value = re.sub(r"[._-]", "", value)
    return value


def _token_overlap(base: str, usernames: List[str]) -> float:
    """
    Compute a simple token overlap ratio between base token
    and username variants.
    """
    if not base:
        return 0.0

    matches = sum(1 for u in usernames if base in u or u in base)
    return round(matches / len(usernames), 2)


def _empty_result(reason: str) -> Dict:
    return {
        "correlation_score": 0.0,
        "correlation_type": "UNKNOWN",
        "correlation_factors": [],
        "correlation_caveats": [reason],
    }