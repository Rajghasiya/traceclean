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

from config import ENABLE_USERNAME_SCAN, ENABLE_EMAIL_SCAN

from validators import validate_username, validate_email

# Supported platforms for username scanning
# Centralized here so scanners remain stateless
USERNAME_PLATFORMS = {
    "github": "https://github.com/{username}",
    "linkedin": "https://www.linkedin.com/in/{username}",
    "instagram": "https://www.instagram.com/{username}",
    "facebook": "https://www.facebook.com/{username}",
    "reddit": "https://www.reddit.com/user/{username}",
}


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
        choices=["text", "json", "markdown", "pdf"],
        default="text",
        help="Report output format"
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

    # Phase-1: centralized input validation (fail fast)
    if args.username:
        is_valid, message = validate_username(args.username)
        if not is_valid:
            print(f"[ERROR] Invalid username: {message}")
            return

    if args.email:
        is_valid, message = validate_email(args.email)
        if not is_valid:
            print(f"[ERROR] Invalid email: {message}")
            return

    # Central results container.
    # This structure is intentionally generic for future extensions.
    results = {
        "timestamp": datetime.utcnow().isoformat(),
        "email": None,
        "username": None,
        "findings": {},
        "risk_score": 0,
        "risk_band": "LOW",
        "ethical_assessment": "public_data_only",
    }

    # Perform email-based footprint analysis
    if args.email and ENABLE_EMAIL_SCAN:
        print(f"[INFO] Analyzing email: {args.email}")
        results["email"] = args.email

        if scan_email:
            results["findings"]["email"] = scan_email(args.email)
        else:
            print("[WARNING] Email scanning module not implemented yet.")

    # Perform username-based footprint analysis
    if args.username and ENABLE_USERNAME_SCAN:
        print(f"[INFO] Analyzing username: {args.username}")
        results["username"] = args.username

        if scan_username:
            results["findings"]["username"] = scan_username(
                args.username,
                USERNAME_PLATFORMS
            )
        else:
            print("[WARNING] Username scanning module not implemented yet.")

    # Calculate overall risk score (numeric 0–100)
    if calculate_risk:
        risk_result = calculate_risk(results["findings"])

        results["risk_score"] = risk_result.get("risk_score", 0)
        results["risk_band"] = risk_result.get("risk_band", "LOW")
        results["ethical_assessment"] = risk_result.get(
            "ethical_assessment", "public_data_only"
        )
    else:
        print("[WARNING] Risk scoring module not implemented yet.")

    # Generate output report
    output_format = args.report.lower()

    if output_format == "pdf":
        # Step 1: Generate Markdown report and capture its path
        md_path = generate_report(
            results,
            format="markdown",
            save_to_file=True
        )

        if not md_path:
            print("[ERROR] Failed to generate Markdown report for PDF conversion.")
            return

        # Step 2: Convert Markdown to PDF using pandoc
        try:
            import subprocess
            import os

            pdf_file = md_path.replace(".md", ".pdf")

            subprocess.run(
                [
                    "pandoc",
                    md_path,
                    "-o",
                    pdf_file,
                    "--pdf-engine=weasyprint"
                ],
                check=True
            )

            print(f"[INFO] PDF report generated: {pdf_file}")

        except FileNotFoundError:
            print("[ERROR] Pandoc is not installed or not found in PATH.")
        except subprocess.CalledProcessError:
            print("[ERROR] Pandoc failed to generate the PDF.")
            print("[HINT] Ensure 'weasyprint' is installed: pip install weasyprint")

    else:
        generate_report(
            results,
            format=output_format,
            save_to_file=args.save_report
        )  


if __name__ == "__main__":
    main()
