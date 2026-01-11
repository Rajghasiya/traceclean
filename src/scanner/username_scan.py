"""
username_scan.py

Responsible for checking the existence of a username
across selected public social platforms.

Important:
- This module DOES NOT scrape content.
- It only checks whether a public profile URL exists.
- Ethical and rate-limited by design.
"""

try:
    import requests
except ImportError:
    raise ImportError(
        "The 'requests' package is required. "
        "Install it using: pip install requests"
    )
from typing import List, Dict
import re


# Standard profile URL patterns for supported platforms
PLATFORM_URL_PATTERNS = {
    "x": "https://x.com/{}",
    "linkedin": "https://www.linkedin.com/in/{}",
    "instagram": "https://www.instagram.com/{}/",
    "facebook": "https://www.facebook.com/{}",
    "github": "https://github.com/{}",
    "reddit": "https://www.reddit.com/user/{}/"
}

PLATFORM_RISK_WEIGHT = {
    "x": 3,
    "linkedin": 5,
    "instagram": 4,
    "facebook": 4,
    "github": 6,
    "reddit": 2
}

DEFAULT_TIMEOUT = 6  # Standard timeout for HTTP requests to avoid hanging


def analyze_username_pattern(username: str) -> list:
    """
    Analyze the username for risky patterns.

    Checks for:
    - Presence of a 4-digit year between 1950 and 2010
    - Presence of full name-like patterns (alphabetic substrings longer than 6)

    Args:
        username (str): Username to analyze

    Returns:
        list: Detected pattern risk strings
    """
    risks = []

    # Check for 4-digit year between 1950 and 2010
    year_matches = re.findall(r'\b(19[5-9]\d|20(0\d|10))\b', username)
    if year_matches:
        risks.append("year_1950_2010")

    # Check for alphabetic substrings longer than 6 (possible full name)
    alpha_substrings = re.findall(r'[A-Za-z]{7,}', username)
    if alpha_substrings:
        risks.append("full_name_like_pattern")

    return risks


def check_profile_exists(url: str) -> Dict:
    """
    Check whether a public profile exists using HTTP status codes.

    Args:
        url (str): Profile URL

    Returns:
        dict: status_code and existence flag
    """
    try:
        response = requests.get(
            url,
            timeout=DEFAULT_TIMEOUT,
            headers={
                "User-Agent": "traceclean/1.0 (public-profile-check)"
            }
        )

        # 200 usually means profile exists
        if response.status_code == 200:
            return {"exists": True, "status_code": 200, "note": None}

        # 404 usually means profile does not exist
        if response.status_code == 404:
            return {"exists": False, "status_code": 404, "note": None}

        # Handle rate limiting or blocking explicitly to inform caller
        if response.status_code in {429, 403}:
            return {"exists": False, "status_code": response.status_code, "note": "rate_limited_or_blocked"}

        # Any other response is treated as uncertain, note added for clarity
        return {"exists": False, "status_code": response.status_code, "note": "uncertain_response"}

    except requests.RequestException:
        # Network issues, rate limiting, or blocked requests
        return {"exists": False, "status_code": None, "note": None}


def scan_username(username: str, platforms: List[str]) -> Dict:
    """
    Scan a username across selected platforms.

    Args:
        username (str): Username to analyze
        platforms (List[str]): Platforms to check against

    Returns:
        dict: Platform-wise scan results and overall metadata
    """
    # Normalize input to handle common user input issues
    username = username.strip().lower()

    # Return empty structured result if username is empty after normalization
    if not username:
        return {
            "results": {},
            "reuse_count": 0,
            "username_pattern_risk": []
        }

    results = {}
    reuse_count = 0

    for platform in platforms:
        pattern = PLATFORM_URL_PATTERNS.get(platform)

        if not pattern:
            # Skip unsupported platforms safely to avoid errors
            continue

        profile_url = pattern.format(username)
        check_result = check_profile_exists(profile_url)

        exists = check_result["exists"]
        if exists:
            reuse_count += 1

        # Assign confidence levels based on platform reputation
        if platform == "github":
            confidence = "high"
        elif platform in {"linkedin", "instagram"}:
            confidence = "medium"
        else:
            confidence = "low"

        # Ensure 'note' field is always present for consistency
        note = check_result.get("note", None)

        results[platform] = {
            "profile_url": profile_url,
            "exists": exists,
            "status_code": check_result["status_code"],
            "platform_risk_weight": PLATFORM_RISK_WEIGHT.get(platform, 1),
            "confidence": confidence,
            "note": note
        }

    username_pattern_risk = analyze_username_pattern(username)

    return {
        "results": results,
        "reuse_count": reuse_count,
        "username_pattern_risk": username_pattern_risk
    }
