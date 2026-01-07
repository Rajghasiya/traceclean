"""
Scorer package.

Responsible for analyzing collected signals
and calculating explainable risk levels.
"""

from .risk_score import calculate_risk

__all__ = [
    "calculate_risk",
]
