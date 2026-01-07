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

    score = 0

    username_data = findings.get("username")
    if not username_data:
        # No username data means insufficient signals
        return {"risk_level": "LOW", "ethical_assessment": "public_data_only"}

    # --- 1. Username reuse across platforms ---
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
        if data.get("exists"):
            score += data.get("platform_risk_weight", 0)

            # Confidence adjustment
            confidence = data.get("confidence")
            if confidence == "high":
                score += 2
            elif confidence == "medium":
                score += 1

            # Track platform categories for diversity bonus
            category = category_map.get(platform_name)
            if category:
                categories_present.add(category)

    # --- Platform diversity bonus ---
    if len(categories_present) >= 2:
        score += 2

    # --- 3. Username pattern risks ---
    pattern_risks = username_data.get("username_pattern_risk", [])
    score += len(pattern_risks) * 2

    # --- Final risk decision ---
    if score >= 18:
        risk_level = "HIGH"
    elif score >= 8:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {"risk_level": risk_level, "ethical_assessment": "public_data_only"}
