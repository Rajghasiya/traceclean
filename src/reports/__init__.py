"""
Reports package.

Responsible for generating ethical, explainable,
and user-facing analysis reports.
"""

from .report_generator import generate_report

__all__ = [
    "generate_report",
]