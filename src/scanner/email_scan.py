"""
report_generator.py

Generates reports based on email and username scan results,
including advanced ethical enhancements for advisory and user-assisted analysis.
"""


from typing import Dict


# --- Email scanning implementation ---
def scan_email(email: str) -> Dict:
    """
    Basic email scanning implementation that validates format,
    extracts provider info, and produces simple risk heuristics.
    """

    result: Dict = {
        "valid_format": False,
        "email_provider": "Unknown",
        "provider_type": "Unknown",
        "role_based_address": False,
        "email_sensitivity": "Unknown",
        "local_part_risks": [],
        "username_candidates": [],
        "likely_used_on": []
    }

    if "@" not in email or email.count("@") != 1:
        return result

    local, domain = email.split("@", 1)
    result["valid_format"] = True
    result["email_provider"] = domain

    # provider classification
    common_providers = {
        "gmail.com": ("Consumer", ["google_services"]),
        "yahoo.com": ("Consumer", []),
        "outlook.com": ("Consumer", []),
        "icloud.com": ("Consumer", ["apple_services"]),
        "proton.me": ("Privacy-focused", [])
    }

    if domain in common_providers:
        provider_type, ecosystems = common_providers[domain]
        result["provider_type"] = provider_type
        result["likely_used_on"] = ecosystems

    # role-based emails
    role_keywords = ["admin", "support", "info", "contact", "help"]
    if any(local.lower().startswith(k) for k in role_keywords):
        result["role_based_address"] = True

    # risk heuristics on local part
    if any(ch.isdigit() for ch in local):
        result["local_part_risks"].append("Contains identifiable numbers")

    if len(local) < 4:
        result["local_part_risks"].append("Very short local-part, easier to guess")

    if "." in local:
        result["username_candidates"].append(local.replace(".", ""))

    result["email_sensitivity"] = "MEDIUM"
    return result


def _ecosystem_inference(email_data: Dict, username_data: Dict) -> list:
    """
    Provides advisory ecosystem hints based on likely platforms
    associated with the email address.
    """
    platform_map = {
        "google_services": "Google ecosystem (Search, Maps, YouTube)",
        "apple_services": "Apple ecosystem (iCloud, App Store)",
        "spotify": "Media and streaming platforms",
        "reddit": "Community and discussion platforms",
        "forums": "Community and discussion platforms"
    }

    ecosystems = []
    likely_platforms = email_data.get("likely_used_on", [])
    for platform in likely_platforms:
        hint = platform_map.get(platform)
        if hint and hint not in ecosystems:
            ecosystems.append(f"May indicate association with {hint}.")
    return ecosystems


def _user_assisted_analysis_note() -> list:
    """
    Returns bullet points explaining the user-assisted analysis approach.
    """
    return [
        "Users can optionally provide public profile links for deeper analysis.",
        "This tool does not fetch private or authenticated data.",
        "Analysis remains fully user-controlled and privacy-respecting."
    ]


def _self_assessment_checklist() -> list:
    """
    Returns a checklist for users to self-assess their online presence.
    """
    return [
        "Have you posted public Google Maps reviews?",
        "Is your profile photo publicly visible on any platform?",
        "Do you reuse the same email for social, professional, and financial services?",
        "Have you reviewed privacy settings recently?"
    ]


def generate_text_report(email_data: Dict, username_data: Dict) -> str:
    """
    Generates a text report from email and username scan data,
    including advanced ethical enhancements.
    """
    lines = []

    if not email_data.get("valid_format"):
        lines.append("Invalid email format detected. No analysis performed.")
        return "\n".join(lines)

    lines.append(f"Email Provider: {email_data.get('email_provider', 'Unknown')}")
    lines.append(f"Provider Type: {email_data.get('provider_type', 'Unknown')}")
    lines.append(f"Role-Based Address: {'Yes' if email_data.get('role_based_address') else 'No'}")
    lines.append(f"Email Sensitivity: {email_data.get('email_sensitivity', 'Unknown')}")
    lines.append("Local Part Risks:")
    for risk in email_data.get("local_part_risks", []):
        lines.append(f" - {risk}")
    lines.append("Username Candidates:")
    for uname in email_data.get("username_candidates", []):
        lines.append(f" - {uname}")

    # Add Potential Ecosystem Presence section if data exists
    ecosystems = _ecosystem_inference(email_data, username_data)
    if ecosystems:
        lines.append("\nPotential Ecosystem Presence (Advisory):")
        for eco in ecosystems:
            lines.append(f" - {eco}")

    # Add Optional User-Assisted Analysis section
    user_notes = _user_assisted_analysis_note()
    if user_notes:
        lines.append("\nOptional User-Assisted Analysis:")
        for note in user_notes:
            lines.append(f" - {note}")

    # Add Self-Assessment Checklist section
    checklist = _self_assessment_checklist()
    if checklist:
        lines.append("\nSelf-Assessment Checklist:")
        for item in checklist:
            lines.append(f" - {item}")

    return "\n".join(lines)
