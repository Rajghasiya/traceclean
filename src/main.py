"""
traceclean
==========

Main entry point for the TraceClean CLI application.

Purpose:
- Orchestrates input handling
- Calls scanning modules
- Calculates overall risk
- Generates final reports

Note:
This file intentionally contains no OSINT logic.
All heavy lifting is delegated to dedicated modules.
"""

import argparse
import sys
from datetime import datetime

# Optional imports.
# Modules may be implemented incrementally without breaking execution.
try:
    from scanner.email_scan import scan_email
    from scanner.username_scan import scan_username
    from scorer.risk_score import calculate_risk
    from reports.report_generator import generate_report
except ImportError:
    scan_email = None
    scan_username = None
    calculate_risk = None
    generate_report = None

# Defines default social platforms for username footprint checks.
DEFAULT_USERNAME_PLATFORMS = ["x", "linkedin", "instagram", "facebook", "github", "reddit"]


def display_banner():
    """
    Display application banner.
    Keeps branding separate from logic.
    """
    print("=" * 60)
    print("TRACE CLEAN")
    print("Ethical Digital Footprint Analyzer")
    print("=" * 60)

def parse_cli_arguments():
    """
    Parse command-line arguments.
    """
    parser = argparse.ArgumentParser(
        description="Analyze and reduce your public digital footprint using ethical OSINT."
    )

    parser.add_argument(
        "--email",
        type=str,
        help="Email address to analyze"
    )

    parser.add_argument(
        "--username",
        type=str,
        help="Username to analyze across public platforms"
    )

    parser.add_argument(
        "--report",
        choices=["text", "json"],
        default="text",
        help="Output report format (text or json)"
    )

    parser.add_argument(
        "--save-report",
        action="store_true",
        help="Save the generated report to a local file"
    )

    return parser.parse_args()


def validate_inputs(args):
    """
    Validate user inputs.

    Exits program if no valid input is provided.
    """
    if not args.email and not args.username:
        print("[ERROR] At least one of --email or --username must be provided.")
        sys.exit(1)


def main():
    """
    Main execution flow.
    """
    display_banner()

    args = parse_cli_arguments()
    validate_inputs(args)

    # Central results container.
    # This structure is intentionally generic for future extensions.
    results = {
        "timestamp": datetime.utcnow().isoformat(),
        "email": None,
        "username": None,
        "findings": {},
        "risk_level": "UNKNOWN"
    }

    # Perform email-based footprint analysis
    if args.email:
        print(f"[INFO] Analyzing email: {args.email}")
        results["email"] = args.email

        if scan_email:
            results["findings"]["email"] = scan_email(args.email)
        else:
            print("[WARNING] Email scanning module not implemented yet.")

    # Perform username-based footprint analysis
    if args.username:
        print(f"[INFO] Analyzing username: {args.username}")
        results["username"] = args.username

        # Delegate platform-specific checks to the scanner module.
        if scan_username:
            results["findings"]["username"] = scan_username(args.username, DEFAULT_USERNAME_PLATFORMS)
        else:
            print("[WARNING] Username scanning module not implemented yet.")

    # Calculate overall risk score
    if calculate_risk:
        results["risk_level"] = calculate_risk(results["findings"])
    else:
        print("[WARNING] Risk scoring module not implemented yet.")

    # Generate output report
    if generate_report:
        generate_report(results, format=args.report)
    else:
        print("\n[INFO] Scan completed successfully.")
        print("Calculated Risk Level:", results["risk_level"])


if __name__ == "__main__":
    main()
