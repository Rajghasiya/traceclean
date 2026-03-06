# TraceClean

Version: v1.1.0

TraceClean is a command-line tool for analyzing publicly observable
digital identity signals associated with usernames and email addresses.

It helps users understand potential exposure patterns and make
informed decisions to improve their online hygiene.

---

## Overview

TraceClean performs pattern-based analysis on:

- Username presence and reuse across common platforms  
- Email address structure, provider characteristics, and derived signals  

The tool focuses on:
- Correlation awareness  
- Conservative risk scoring  
- Clear, human-readable output  
- Practical cleanup guidance  

---

## Modules

- scanner: Collects and processes data from various sources.  
- scorer: Evaluates risk levels based on analysis results.  
- reports: Generates output in different formats for user interpretation.  
- utils: Provides helper functions and utilities for core operations.  

---

## Installation

### Prerequisites
- Python 3.9 or later
- Git
- Internet connection (for public availability checks)

### Clone the Repository
```bash
git clone https://github.com/Rajghasiya/traceclean.git
cd traceclean
```

### Install Dependencies
```bash
pip install -r requirements.txt
```

---

## Usage

### Analyze a Username
```bash
python3 src/main.py --username name --report text
```

Example with PDF export:
```bash
python3 src/main.py --username name --report pdf
```

---

### Analyze an Email Address
```bash
python3 src/main.py --email example@gmail.com
```

This performs:
- Email structure analysis  
- Provider classification  
- Sensitivity estimation  
- Username derivation for correlation  

---

### Select Report Format
```bash
python3 src/main.py --email example@gmail.com --report markdown
```

Available formats:
- text (default)
- json
- markdown
- pdf

Examples:

Generate Markdown report:
```bash
python3 src/main.py --email example@gmail.com --report markdown --save-report
```

Generate PDF report:
```bash
python3 src/main.py --email example@gmail.com --report pdf
```

---

### Save Report Locally
```bash
python3 src/main.py --email example@gmail.com --save-report
```

Reports are saved to:
```
reports/traceclean_report_<timestamp>.txt
```

---

## Output Summary

TraceClean produces:
- A numeric risk score (1–100)
- A calibrated risk band (LOW / MEDIUM / HIGH)
- Confidence-labeled insights
- Priority, recommended, and monitoring actions

Example summary:
```
Overall Risk Score: 62 (MEDIUM)

Inference Confidence:
- Username correlation: Medium confidence
- Email usage inference: Awareness level

Priority Actions:
- Review username reuse across platforms
- Limit exposure on professional profiles
```

---

## Limitations

TraceClean does not:
- Access private or authenticated data
- Verify account ownership
- Scrape platform content
- Query breach databases

All results are pattern-based and advisory.

---

## What’s New in v1.1.0

This release focuses on stability, reporting clarity, and export enhancements.

### Improvements
- Numeric risk scoring (1–100) with calibrated scaling
- Improved username pattern insight reporting
- Added observed similar username display
- Enhanced email footprint summary accuracy
- Confidence-aware output refinement

### Export Enhancements
- Markdown (.md) export support
- PDF export via Pandoc with lightweight rendering engine
- Deterministic report file generation
- Improved save-to-file behavior

### Stability Fixes
- Resolved reporting key mismatches
- Fixed missing section rendering issues
- Improved PDF conversion flow reliability

This version prioritizes reliability, clarity, and professional output formatting.

---

## Disclaimer

This tool is intended for educational and self-assessment purposes.
Users are responsible for ensuring compliance with applicable laws
and platform terms of service.

---

## Author

**Rohit Verma**  
Cybersecurity Researcher focusing on Threat Analysis, OSINT.

---

## Contributions

Contributions, reviews, and improvements are welcome.  
Please use issues for bug reports and pull requests for enhancements.

Meaningful contributions may include:
- Improvements to code quality and structure  
- Enhancements to documentation and clarity  
- Discussion of design trade-offs and edge cases  
- Suggestions that improve reliability and maintainability  

Please use issues for discussion and pull requests for
proposed changes, following standard open-source practices.

---