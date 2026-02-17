"""
Input validation utilities for TraceClean.

This module ensures that user inputs are well-formed,
safe to process, and meaningful before analysis begins.
"""

import re
from typing import Tuple


def validate_username(username: str) -> Tuple[bool, str]:
    """
    Validate a username input.

    Returns:
        (is_valid, message)
    """
    if not isinstance(username, str):
        return False, "Username must be a string"

    username = username.strip()

    if not username:
        return False, "Username cannot be empty"

    if len(username) < 3:
        return False, "Username is too short"

    if len(username) > 30:
        return False, "Username is too long"

    # Allow common username characters only
    if not re.match(r"^[a-zA-Z0-9_.-]+$", username):
        return False, "Username contains invalid characters"

    return True, "Valid username"


def validate_email(email: str) -> Tuple[bool, str]:
    """
    Validate an email address input.

    Returns:
        (is_valid, message)
    """
    if not isinstance(email, str):
        return False, "Email must be a string"

    email = email.strip().lower()

    if not email:
        return False, "Email cannot be empty"

    # Basic email format check (not RFC-complete by design)
    email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"

    if not re.match(email_pattern, email):
        return False, "Invalid email format"

    return True, "Valid email"