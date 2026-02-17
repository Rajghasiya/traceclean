"""
report_generator.py

Generates human-readable and machine-readable reports
based on OSINT findings and calculated risk.

Design goals:
- Clear explanations
- Ethical, non-alarmist language
- Useful cleanup guidance
"""

import json
import os
from datetime import datetime
from typing import Dict


def _explain_risk(risk_score: int, risk_band: str, confidence_level: str = None) -> str:
    """
    Provide a confidence-aware, human-readable explanation for the numeric risk score.
    """
    confidence_level = confidence_level or "UNKNOWN"

    if risk_score >= 61:
        if confidence_level in ("HIGH", "VERY_HIGH"):
            return (
                "Consistent public indicators suggest significant digital exposure. "
                "The observed footprint may increase susceptibility to profiling or targeted attacks."
            )
        else:
            return (
                "Indicators point to elevated digital exposure, but confidence is limited. "
                "These findings should be interpreted cautiously."
            )

    if 31 <= risk_score <= 60:
        if confidence_level in ("HIGH", "VERY_HIGH"):
            return (
                "Moderate digital exposure was observed with reasonably consistent indicators. "
                "Targeted cleanup actions may help reduce overall visibility."
            )
        else:
            return (
                "Some moderate exposure indicators were detected, though signal consistency is limited. "
                "Continued monitoring is recommended."
            )

    if risk_score <= 30:
        return (
            "Your digital footprint exposure appears limited based on available public information. "
            "No immediate risks were identified."
        )

    return "Risk could not be determined based on the available data."


def _explain_confidence(confidence_level: str) -> str:
    explanations = {
        "LOW": "Confidence is limited due to weak or inconsistent signals.",
        "MODERATE": "Confidence is moderate, based on partial signal agreement.",
        "HIGH": "High confidence supported by consistent cross-platform indicators.",
        "VERY_HIGH": "Very high confidence due to strong and repeated signal alignment.",
    }
    return explanations.get(confidence_level, "Confidence level could not be determined.")


def _generate_cleanup_tips(username_data: Dict) -> list:
    """
    Generate generic, ethical cleanup recommendations.
    """
    tips = []

    reuse_count = username_data.get("reuse_count", 0)
    if reuse_count >= 3:
        tips.append(
            "Consider using different usernames for professional, social, and forum platforms."
        )

    pattern_risks = username_data.get("username_pattern_risk", [])
    if "year_1950_2010" in pattern_risks:
        tips.append(
            "Avoid including birth years in usernames to reduce personal data leakage."
        )

    if "full_name_like_pattern" in pattern_risks:
        tips.append(
            "Avoid using real names in usernames where anonymity is preferred."
        )

    if not tips:
        tips.append(
            "No immediate action required. Maintain current privacy practices."
        )

    return tips


def _risk_aware_cleanup(username_data: Dict, risk_level: str) -> Dict[str, list]:
    """
    Generate advanced, risk-aware cleanup recommendations categorized into:
    priority_actions, recommended_actions, and monitoring_actions.
    """
    priority_actions = []
    recommended_actions = []
    monitoring_actions = []

    platforms = username_data.get("results", {})

    # Define platform presence flags
    github_exists = platforms.get("GitHub", {}).get("exists", False)
    linkedin_exists = platforms.get("LinkedIn", {}).get("exists", False)
    facebook_exists = platforms.get("Facebook", {}).get("exists", False)
    instagram_exists = platforms.get("Instagram", {}).get("exists", False)
    reddit_exists = platforms.get("Reddit", {}).get("exists", False)

    if risk_level == "HIGH":
        priority_actions.append(
            "Immediately diversify usernames across different platforms to reduce linkability."
        )
        high_risk_platforms = []
        if github_exists:
            high_risk_platforms.append("GitHub")
        if linkedin_exists:
            high_risk_platforms.append("LinkedIn")
        if facebook_exists:
            high_risk_platforms.append("Facebook")
        if high_risk_platforms:
            priority_actions.append(
                f"Lock down privacy settings on high-risk platforms: {', '.join(high_risk_platforms)}."
            )
    elif risk_level == "MEDIUM":
        priority_actions.append(
            "Remove personal identifiers such as real names or birth years from usernames."
        )
        recommended_actions.append(
            "Tighten privacy controls on all social and professional platforms."
        )
    elif risk_level == "LOW":
        monitoring_actions.append(
            "Regularly monitor your digital footprint for any unexpected changes."
        )

    # Platform-aware suggestions
    if github_exists:
        recommended_actions.append(
            "On GitHub, consider removing your public email address and audit repositories for sensitive data."
        )
    if linkedin_exists:
        recommended_actions.append(
            "On LinkedIn, limit profile visibility and hide your connections to reduce exposure."
        )
    if instagram_exists or facebook_exists:
        recommended_actions.append(
            "For Instagram and Facebook, consider setting profiles to private and review usernames for anonymity."
        )
    if reddit_exists:
        recommended_actions.append(
            "On Reddit, maintain separation between your pseudonymous identity and real identity."
        )

    return {
        "priority_actions": priority_actions,
        "recommended_actions": recommended_actions,
        "monitoring_actions": monitoring_actions,
    }


def _summarize_platforms(username_data: Dict) -> list:
    """
    Generate a detailed summary of platform findings.
    """
    summaries = []
    results = username_data.get("results", {})
    for platform, data in results.items():
        exists = data.get("exists", False)
        confidence = data.get("confidence", "").lower()
        if exists:
            confidence_str = f", {confidence} confidence" if confidence else ""
            summaries.append(f"{platform} (exists{confidence_str})")
        else:
            summaries.append(f"{platform} (not found)")
    return summaries


def _extract_similar_usernames(username_data: Dict, limit: int = 5) -> list:
    """
    Extract a short list of observed or derived usernames
    from username scan results.
    """
    if not isinstance(username_data, dict):
        return []

    collected = []

    # 1. From per-platform results (if available)
    results = username_data.get("results", {})
    if isinstance(results, dict):
        for platform_data in results.values():
            uname = platform_data.get("username")
            if uname and uname not in collected:
                collected.append(uname)
            if len(collected) >= limit:
                return collected

    # 2. Fallback: derived / candidate usernames
    candidates = username_data.get("username_candidates", [])
    for uname in candidates:
        if uname not in collected:
            collected.append(uname)
        if len(collected) >= limit:
            break

    return collected


def _section(title: str, format: str = "text") -> list:
    """
    Create a section header compatible with text or markdown output.
    """
    if format == "markdown":
        return [f"## {title}"]

    return [
        "",
        title.upper(),
        "-" * len(title),
    ]

def _bullet(text: str, level: int = 0) -> str:
    """Consistent bullet formatting with indentation."""
    indent = "  " * level
    return f"{indent}- {text}"


def generate_report(results: Dict, format: str = "text", save_to_file: bool = False):
    """
    Generate and display the final report.

    Args:
        results (dict): Aggregated scan and scoring results
        format (str): 'text' or 'json'
        save_to_file (bool): Whether to save the TEXT report to a file (default False)
    """
    if not isinstance(results, dict):
        print("Error: Invalid results data provided. Expected a dictionary.")
        return

    timestamp = results.get("timestamp", datetime.utcnow().isoformat())
    username_data = results.get("findings", {}).get("username", {})

    risk_score = results.get("risk_score", 0)
    risk_band = results.get("risk_band", "LOW")
    ethical_assessment = results.get("ethical_assessment", "public_data_only")

    confidence_data = results.get("confidence", {})
    confidence_score = confidence_data.get("confidence_score")
    confidence_level = confidence_data.get("confidence_level")
    confidence_factors = confidence_data.get("confidence_factors", [])
    confidence_caveats = confidence_data.get("confidence_caveats", [])

    if format == "json":
        report = {
            "timestamp": timestamp,
            "risk_score": risk_score,
            "risk_band": risk_band,
            "confidence": confidence_data,
            "ethical_assessment": ethical_assessment,
            "username_analysis": username_data,
            "recommendations": _generate_cleanup_tips(username_data)
        }

        print(json.dumps(report, indent=2))
        return

    # ---- TEXT REPORT ----
    lines = []

    # Header
    lines.extend([
        "",
        "=" * 60,
        "TRACE CLEAN – DIGITAL FOOTPRINT REPORT",
        "=" * 60,
        f"Scan Time        : {timestamp}",
        f"Risk Score       : {risk_score} / 100",
        f"Risk Band        : {risk_band}",
        f"Assessment Scope : {ethical_assessment}",
    ])

    # Overview
    lines.extend(_section("Overview", format))
    lines.append(_explain_risk(risk_score, risk_band, confidence_level))

    # Findings Summary
    lines.extend(_section("Findings Summary", format))
    detected_profiles = username_data.get("reuse_count", 0)
    lines.append(_bullet(f"Detected public profiles: {detected_profiles}"))

    platform_summaries = _summarize_platforms(username_data)
    if platform_summaries:
        lines.append(_bullet("Platforms checked:", 0))
        for summary in platform_summaries:
            lines.append(_bullet(summary, 1))

    # Username Pattern Insight
    lines.extend(_section("Username Pattern Insight", format))

    reuse_count = username_data.get("reuse_count", 0)

    if reuse_count >= 2:
        lines.append(
            _bullet(
                "The same username pattern was observed across multiple platforms."
            )
        )
        lines.append(
            _bullet(
                "Consistent reuse may increase cross-platform linkability of public activity."
            )
        )
    else:
        lines.append(
            _bullet(
                "Limited username reuse was observed, reducing cross-platform linkability."
            )
        )

    # Observed Similar Usernames
    similar_usernames = _extract_similar_usernames(username_data)

    if similar_usernames:
        lines.extend(_section("Observed Similar Usernames", format))
        for uname in similar_usernames:
            lines.append(_bullet(uname))

    # Confidence Assessment
    if confidence_level:
        lines.extend(_section("Confidence Assessment", format))
        lines.append(_bullet(f"Confidence Level: {confidence_level}"))
        lines.append(_bullet(f"Confidence Score: {confidence_score}"))

        if confidence_factors:
            lines.append(_bullet("Supporting factors:", 0))
            for factor in confidence_factors:
                lines.append(_bullet(factor, 1))

        if confidence_caveats:
            lines.append(_bullet("Caveats:", 0))
            for caveat in confidence_caveats:
                lines.append(_bullet(caveat, 1))

    # Email Footprint Summary
    email_data = results.get("findings", {}).get("email")

    if isinstance(email_data, dict):
        lines.extend(_section("Email Footprint Summary", format))

        provider = (
            email_data.get("provider")
            or email_data.get("email_provider")
            or "Unknown"
        )

        role_based = (
            email_data.get("role_based")
            or email_data.get("role_based_address")
            or False
        )

        derived = (
            email_data.get("derived_usernames")
            or email_data.get("username_candidates")
            or []
        )

        lines.append(_bullet(f"Email provider: {provider}"))
        lines.append(_bullet(f"Role-based address: {'Yes' if role_based else 'No'}"))

        if derived:
            lines.append(_bullet("Derived username candidates:"))
            for name in derived[:3]:
                lines.append(_bullet(name, 1))

    # Cleanup Recommendations
    cleanup_recs = _risk_aware_cleanup(username_data, risk_band)

    if cleanup_recs.get("priority_actions"):
        lines.extend(_section("Priority Actions", format))
        for action in cleanup_recs["priority_actions"]:
            lines.append(_bullet(action))

    if cleanup_recs.get("recommended_actions"):
        lines.extend(_section("Recommended Actions", format))
        for action in cleanup_recs["recommended_actions"]:
            lines.append(_bullet(action))

    if cleanup_recs.get("monitoring_actions"):
        lines.extend(_section("Monitoring & Monitoring", format))
        for action in cleanup_recs["monitoring_actions"]:
            lines.append(_bullet(action))

    # Notes
    lines.extend(_section("Notes", format))
    lines.append(
        "This assessment is based only on publicly accessible information. "
        "No private data, logins, or restricted content were accessed."
    )

    lines.append("=" * 60)

    # Print the report to stdout
    for line in lines:
        print(line)

    # Optional save to file (text or markdown)
    if save_to_file:
        try:
            os.makedirs("reports", exist_ok=True)
            safe_timestamp = timestamp.replace(":", "-").replace("T", "_").split(".")[0]

            ext = "md" if format == "markdown" else "txt"
            filename = f"reports/traceclean_report_{safe_timestamp}.{ext}"

            with open(filename, "w", encoding="utf-8") as f:
                for line in lines:
                    f.write(line + "\n")

            return filename  # Return path for PDF conversion

        except Exception:
            return None

    return None
