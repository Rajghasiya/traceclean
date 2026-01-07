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
from datetime import datetime
from typing import Dict


def _explain_risk(risk_level: str) -> str:
    """
    Provide a human-readable explanation for the risk level.
    """
    explanations = {
        "LOW": (
            "Your digital footprint exposure appears limited. "
            "Minimal correlation was found across public platforms."
        ),
        "MEDIUM": (
            "Your username is publicly visible across multiple platforms. "
            "Some correlation and pattern-based exposure risks were detected."
        ),
        "HIGH": (
            "Your username shows significant public exposure across diverse platforms. "
            "This may increase the risk of profiling or social engineering."
        )
    }
    return explanations.get(risk_level, "Risk level could not be determined.")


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


def generate_report(results: Dict, format: str = "text") -> None:
    """
    Generate and display the final report.

    Args:
        results (dict): Aggregated scan and scoring results
        format (str): 'text' or 'json'
    """

    timestamp = results.get("timestamp", datetime.utcnow().isoformat())
    username_data = results.get("findings", {}).get("username", {})
    risk_info = results.get("risk_level", {})

    risk_level = risk_info.get("risk_level", "UNKNOWN")
    ethical_assessment = risk_info.get("ethical_assessment", "public_data_only")

    if format == "json":
        report = {
            "timestamp": timestamp,
            "risk_level": risk_level,
            "ethical_assessment": ethical_assessment,
            "username_analysis": username_data,
            "recommendations": _generate_cleanup_tips(username_data)
        }

        print(json.dumps(report, indent=2))
        return

    # ---- TEXT REPORT ----
    print("\n" + "=" * 60)
    print("TRACE CLEAN – DIGITAL FOOTPRINT REPORT")
    print("=" * 60)
    print(f"Scan Time        : {timestamp}")
    print(f"Risk Level       : {risk_level}")
    print(f"Assessment Scope : {ethical_assessment}")
    print("\nOverview:")
    print(_explain_risk(risk_level))

    print("\nUsername Exposure Summary:")
    print(f"- Detected Public Profiles : {username_data.get('reuse_count', 0)}")

    platform_summaries = _summarize_platforms(username_data)
    for summary in platform_summaries:
        print(f"- {summary}")

    # Advanced risk-aware cleanup recommendations
    cleanup_recs = _risk_aware_cleanup(username_data, risk_level)

    if cleanup_recs.get("priority_actions"):
        print("\nPriority Actions:")
        for action in cleanup_recs["priority_actions"]:
            print(f"- {action}")

    if cleanup_recs.get("recommended_actions"):
        print("\nRecommended Actions:")
        for action in cleanup_recs["recommended_actions"]:
            print(f"- {action}")

    if cleanup_recs.get("monitoring_actions"):
        print("\nMonitoring Actions:")
        for action in cleanup_recs["monitoring_actions"]:
            print(f"- {action}")

    print("\nNote:")
    print(
        "This assessment is based only on publicly accessible information. "
        "No private data, logins, or restricted content were accessed."
    )
    print("=" * 60)
