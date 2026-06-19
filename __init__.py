"""
chanakya/__init__.py — Public API surface for the Chanakya package.

Importing `from chanakya import Mentor` is all a user needs.
Everything else is an internal implementation detail.
"""

from chanakya.mentor import Mentor, MentorResponse, SessionState
from chanakya.models import Problem, Question

__version__ = "0.1.0"
__author__ = "Chanakya Project"

__all__ = [
    "Mentor",
    "MentorResponse",
    "SessionState",
    "Problem",
    "Question",
]
