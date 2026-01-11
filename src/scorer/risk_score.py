"""
risk_score.py

Responsible for calculating an explainable overall risk level
based on collected OSINT signals.

Design principles:
- Rule-based (no black-box ML)
- Explainable scoring
- Conservative defaults
"""

from typing import Dict

LOW_THRESHOLD = 8
HIGH_THRESHOLD = 18
DEFAULT_ETHICAL_TAG = "public_data_only"


def calculate_risk(findings: Dict) -> Dict[str, str]:
    """
    Calculate overall digital footprint risk level.

    Args:
        findings (dict): Aggregated findings from scanners

    Returns:
        dict: Dictionary containing:
            - "risk_level" (str): Risk level (LOW, MEDIUM, HIGH)
            - "ethical_assessment" (str): Fixed string "public_data_only"
    """

    if not isinstance(findings, dict):
        # Defensive check: if findings is malformed, return lowest risk
        return {"risk_level": "LOW", "ethical_assessment": DEFAULT_ETHICAL_TAG}

    score = 0

    username_data = findings.get("username")
    if not isinstance(username_data, dict) or not username_data:
        # No valid username data means insufficient signals; assume low risk conservatively
        return {"risk_level": "LOW", "ethical_assessment": DEFAULT_ETHICAL_TAG}

    # --- 1. Username reuse across platforms ---
    # More reuse indicates higher exposure, increasing risk score accordingly
    reuse_count = username_data.get("reuse_count", 0)

    if reuse_count >= 5:
        score += 5
    elif reuse_count >= 3:
        score += 3
    elif reuse_count >= 1:
        score += 1

    # --- 2. Platform risk weighting ---
    platforms = username_data.get("results", {})
    categories_present = set()
    category_map = {
        "github": "professional",
        "linkedin": "professional",
        "facebook": "social",
        "instagram": "social",
        "x": "social",
        "reddit": "forum",
    }
    for platform_name, data in platforms.items():
        exists = data.get("exists")
        if exists:
            platform_risk_weight = data.get("platform_risk_weight", 0)
            confidence = data.get("confidence")

            score += platform_risk_weight

            # Confidence adjustment reflects certainty about the platform presence
            if confidence == "high":
                score += 2
            elif confidence == "medium":
                score += 1

            # Track platform categories for diversity bonus
            category = category_map.get(platform_name)
            if category:
                categories_present.add(category)

    # --- Platform diversity bonus ---
    # Presence on multiple platform categories suggests broader exposure, increasing risk
    if len(categories_present) >= 2:
        score += 2

    # --- 3. Username pattern risks ---
    # Patterns in usernames that may be risky add to the score
    pattern_risks = username_data.get("username_pattern_risk", [])
    if not isinstance(pattern_risks, list):
        pattern_risks = []
    score += len(pattern_risks) * 2

    # --- Final risk decision ---
    # Conservative thresholds to avoid false positives while capturing high risk cases
    if score >= HIGH_THRESHOLD:
        risk_level = "HIGH"
    elif score >= LOW_THRESHOLD:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {"risk_level": risk_level, "ethical_assessment": DEFAULT_ETHICAL_TAG}
