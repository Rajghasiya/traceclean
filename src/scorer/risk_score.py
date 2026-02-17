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

# Numeric risk score bands (interpretation only)
LOW_MAX = 30
MODERATE_MAX = 60
DEFAULT_ETHICAL_TAG = "public_data_only"

# Raw score normalization ceiling
MAX_RAW_SCORE = 80  # prevents over-saturation


def calculate_risk(findings: Dict) -> Dict[str, str]:
    """
    Calculate overall digital footprint risk level.

    Args:
        findings (dict): Aggregated findings from scanners

    Returns:
        dict: Dictionary containing:
            - "risk_score" (int): Numeric risk score (0-100)
            - "risk_band" (str): Risk band (LOW, MODERATE, HIGH)
            - "ethical_assessment" (str): Fixed string "public_data_only"
    """

    if not isinstance(findings, dict):
        # Defensive check: if findings is malformed, return lowest risk
        return {
            "risk_score": 0,
            "risk_band": "LOW",
            "ethical_assessment": DEFAULT_ETHICAL_TAG,
        }

    raw_score = 0

    username_data = findings.get("username")
    if not isinstance(username_data, dict) or not username_data:
        # No valid username data means insufficient signals; assume low risk conservatively
        return {
            "risk_score": 0,
            "risk_band": "LOW",
            "ethical_assessment": DEFAULT_ETHICAL_TAG,
        }

    # --- 1. Username reuse across platforms ---
    # More reuse indicates higher exposure, increasing risk score accordingly
    reuse_count = username_data.get("reuse_count", 0)

    # Diminishing returns for username reuse
    if reuse_count >= 1:
        raw_score += min(reuse_count, 3) * 2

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

            raw_score += platform_risk_weight

            # Confidence amplification (capped)
            if confidence == "high":
                raw_score += 1
            elif confidence == "medium":
                raw_score += 0.5

            # Track platform categories for diversity bonus
            category = category_map.get(platform_name)
            if category:
                categories_present.add(category)

    # --- Platform diversity bonus ---
    # Presence on multiple platform categories suggests broader exposure, increasing risk
    # Platform diversity bonus (one-time, capped)
    if len(categories_present) >= 2:
        raw_score += 1.5

    # --- 3. Username pattern risks ---
    # Patterns in usernames that may be risky add to the score
    pattern_risks = username_data.get("username_pattern_risk", [])
    if not isinstance(pattern_risks, list):
        pattern_risks = []
    # Username pattern risks (capped to avoid runaway scores)
    raw_score += min(len(pattern_risks), 3) * 2

    # --- Normalize raw score to 0–100 with saturation control ---
    # Max theoretical raw score capped by MAX_RAW_SCORE
    normalized = min(int((raw_score / MAX_RAW_SCORE) * 100), 100)

    # Final safety clamp
    normalized = max(0, min(normalized, 100))

    # --- Final risk decision ---
    if normalized <= LOW_MAX:
        risk_band = "LOW"
    elif normalized <= MODERATE_MAX:
        risk_band = "MODERATE"
    else:
        risk_band = "HIGH"

    return {
        "risk_score": normalized,
        "risk_band": risk_band,
        "ethical_assessment": DEFAULT_ETHICAL_TAG,
    }
