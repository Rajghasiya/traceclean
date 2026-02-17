"""
Username Pattern Similarity Engine
---------------------------------
Analyzes structural similarities between username variants
to infer shared naming intent (not identity).

This engine focuses on patterns and mutations rather than
exact string matches.
"""

import re
from typing import List, Dict


def analyze_username_patterns(usernames: List[str]) -> Dict:
    """
    Analyze pattern similarity across a list of usernames.

    Args:
        usernames (List[str]): Observed username variants.

    Returns:
        dict: {
            "pattern_similarity_score": float (0.0 - 1.0),
            "dominant_pattern": str,
            "variants_detected": list[str],
            "analysis_notes": list[str]
        }
    """
    if not usernames or not isinstance(usernames, list):
        return _empty_result("No usernames provided for pattern analysis.")

    normalized = [_normalize_username(u) for u in usernames if isinstance(u, str)]

    if not normalized:
        return _empty_result("No valid usernames after normalization.")

    pattern_counts = {}
    variant_types = set()

    for item in normalized:
        pattern = item["pattern"]
        pattern_counts[pattern] = pattern_counts.get(pattern, 0) + 1
        variant_types.update(item["variants"])

    dominant_pattern = max(pattern_counts, key=pattern_counts.get)
    dominant_count = pattern_counts[dominant_pattern]

    similarity_score = round(dominant_count / len(normalized), 2)

    notes = [
        "Majority of usernames share a common structural pattern."
        if similarity_score >= 0.6
        else "Username patterns show moderate variation."
    ]

    return {
        "pattern_similarity_score": similarity_score,
        "dominant_pattern": dominant_pattern,
        "variants_detected": sorted(list(variant_types)),
        "analysis_notes": notes,
    }


# -----------------------
# Internal helpers
# -----------------------

def _normalize_username(username: str) -> Dict:
    """
    Normalize a username into base pattern and detected variants.
    """
    u = username.lower().strip()

    variants = []

    # Numeric suffix (e.g., name123)
    if re.search(r"\d+$", u):
        variants.append("numeric_suffix")

    # Dot or underscore usage
    if "." in u or "_" in u:
        variants.append("separator_usage")

    # Leetspeak detection (basic)
    if re.search(r"[0-9]", u) and re.search(r"[a-z]", u):
        variants.append("leetspeak")

    # Long concatenation
    if len(u) > 12:
        variants.append("concatenation")

    base_pattern = "base"
    if variants:
        base_pattern += " + " + "_".join(sorted(set(variants)))

    return {
        "original": username,
        "pattern": base_pattern,
        "variants": variants,
    }


def _empty_result(reason: str) -> Dict:
    return {
        "pattern_similarity_score": 0.0,
        "dominant_pattern": "unknown",
        "variants_detected": [],
        "analysis_notes": [reason],
    }