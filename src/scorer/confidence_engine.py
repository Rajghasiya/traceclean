"""
Confidence Engine
-----------------
This module provides the skeleton for the Confidence Engine, which estimates an agreement-based confidence score (not risk)
for structured findings. The engine analyzes the presence, consistency, reinforcement, and contradictions among findings
to produce a normalized confidence score and level, along with explanatory factors and caveats. This is a foundation for
future, more sophisticated logic.
"""

# ===================
# Phase-2: Pattern Engine Import
from scorer.username_pattern_engine import analyze_username_patterns
from scorer.email_username_correlation import correlate_email_username
# Confidence Constants
# ===================

# Base confidence (starting point)
BASE_CONFIDENCE = 50

# Penalty to apply when contradictions are detected
CONTRADICTION_PENALTY = 20

# Confidence level thresholds (inclusive lower bounds)
CONFIDENCE_THRESHOLDS = {
    "LOW": 0,
    "MODERATE": 40,
    "HIGH": 65,
    "VERY_HIGH": 85,
    "EXTREME": 97,
}

# ===================
# Public API
# ===================

def calculate_confidence(findings: dict) -> dict:
    """
    Calculate agreement-based confidence for the provided findings.
    Defensive: returns lowest confidence if input is invalid.
    Args:
        findings (dict): Structured findings to evaluate.
    Returns:
        dict: {
            "confidence_score": int (0-100),
            "confidence_level": str,
            "confidence_factors": list of str,
            "confidence_caveats": list of str
        }
    """
    # Defensive input validation
    if not isinstance(findings, dict):
        return {
            "confidence_score": CONFIDENCE_THRESHOLDS["LOW"],
            "confidence_level": "LOW",
            "confidence_factors": [],
            "confidence_caveats": ["Input is not a dictionary; cannot assess confidence."],
        }

    confidence = BASE_CONFIDENCE
    factors = []
    caveats = []

    # Presence signals (e.g., how much evidence is present)
    presence_score, presence_factors = _presence_signals(findings)
    confidence += presence_score
    factors.extend(presence_factors)

    # Consistency signals (e.g., do findings agree)
    consistency_score, consistency_factors = _consistency_signals(findings)
    confidence += consistency_score
    factors.extend(consistency_factors)

    # Reinforcement signals (e.g., repeated evidence)
    reinforcement_score, reinforcement_factors = _reinforcement_signals(findings)
    # Apply diminishing returns: simple placeholder logic
    confidence += int(reinforcement_score * 0.6)
    factors.extend(reinforcement_factors)

    # Phase-2: Username pattern reinforcement
    # This boosts confidence only when multiple username variants
    # show consistent structural patterns across platforms.
    usernames = []

    username_data = findings.get("username")
    if isinstance(username_data, dict):
        platforms = username_data.get("platforms", {})
        if isinstance(platforms, dict):
            for pdata in platforms.values():
                if isinstance(pdata, dict) and "username" in pdata:
                    usernames.append(pdata["username"])

    if usernames:
        pattern_result = analyze_username_patterns(usernames)
        pattern_score = pattern_result.get("pattern_similarity_score", 0.0)

        # Apply diminishing reinforcement: early agreement matters more
        if pattern_score >= 0.6:
            confidence = confidence + int(pattern_score * (100 - confidence) * 0.25)
            factors.append(
                "Consistent username patterns observed across multiple platforms"
            )
        else:
            caveats.append(
                "Username patterns vary across observed platforms"
            )

    # Phase-2: Email ↔ Username correlation reinforcement
    # Correlation strengthens confidence when email structure
    # aligns with observed username patterns (without ownership claims).
    email = findings.get("email")
    usernames_for_correlation = []

    username_data = findings.get("username")
    if isinstance(username_data, dict):
        platforms = username_data.get("platforms", {})
        if isinstance(platforms, dict):
            for pdata in platforms.values():
                if isinstance(pdata, dict) and "username" in pdata:
                    usernames_for_correlation.append(pdata["username"])

    if email and usernames_for_correlation:
        corr_result = correlate_email_username(email, usernames_for_correlation)
        corr_score = corr_result.get("correlation_score", 0.0)
        corr_type = corr_result.get("correlation_type", "UNKNOWN")

        # Apply conservative reinforcement with diminishing returns
        if corr_score >= 0.6:
            confidence = confidence + int(corr_score * (100 - confidence) * 0.2)
            factors.extend(corr_result.get("correlation_factors", []))
        else:
            caveats.extend(corr_result.get("correlation_caveats", []))

    # Contradictions (penalize confidence)
    contradiction_penalty, contradiction_caveats = _contradiction_penalty(findings)
    confidence -= contradiction_penalty
    caveats.extend(contradiction_caveats)

    # Clamp confidence to [0, 100]
    confidence = max(0, min(100, confidence))

    # Select confidence level based on thresholds
    confidence_level = _confidence_level_from_score(confidence)

    return {
        "confidence_score": confidence,
        "confidence_level": confidence_level,
        "confidence_factors": factors,
        "confidence_caveats": caveats,
    }

# ===================
# Internal Helpers
# ===================

def _presence_signals(findings):
    """
    Analyze presence/coverage of findings.
    Returns: (score: int, factors: list of str)
    """
    # TODO: Replace with real logic (e.g., count populated fields, sources)
    if findings:
        return (5, ["Findings present."])
    return (0, ["No findings detected."])

def _consistency_signals(findings):
    """
    Analyze consistency/agreement among findings.
    Returns: (score: int, factors: list of str)
    """
    # TODO: Replace with real logic (e.g., check for field agreement)
    return (3, ["No obvious inconsistencies."])

def _reinforcement_signals(findings):
    """
    Analyze reinforcement (e.g., multiple sources supporting same finding).
    Returns: (score: int, factors: list of str)
    """
    # TODO: Replace with real logic (e.g., count matching evidence)
    return (4, ["Some reinforcement detected."])

def _contradiction_penalty(findings):
    """
    Analyze contradictions and apply penalty if needed.
    Returns: (penalty: int, caveats: list of str)
    """
    # TODO: Replace with real logic (e.g., detect conflicting values)
    # For now, assume no contradictions
    return (0, [])

def _confidence_level_from_score(score: int) -> str:
    """
    Map a numeric score to a confidence level string.
    """
    if score >= CONFIDENCE_THRESHOLDS["EXTREME"]:
        return "EXTREME"
    elif score >= CONFIDENCE_THRESHOLDS["VERY_HIGH"]:
        return "VERY_HIGH"
    elif score >= CONFIDENCE_THRESHOLDS["HIGH"]:
        return "HIGH"
    elif score >= CONFIDENCE_THRESHOLDS["MODERATE"]:
        return "MODERATE"
    else:
        return "LOW"