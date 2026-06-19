"""
basic_demo.py — Demonstrates a complete Chanakya session non-interactively.

Run with:
    python -m chanakya.examples.basic_demo

Or in a Jupyter / Colab cell:
    exec(open("chanakya/examples/basic_demo.py").read())

This script simulates a student working through the 'Largest Element in Array'
problem, including one wrong attempt and one explicit hint request, so you can
see every type of feedback the Mentor produces.
"""

import sys
import os

# Allow running as a standalone script from any working directory
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from chanakya import Mentor


def separator(label: str = "") -> None:
    width = 50
    if label:
        print(f"\n{'─' * 5} {label} {'─' * (width - len(label) - 7)}")
    else:
        print("─" * width)


def demo() -> None:
    mentor = Mentor()

    # ── Start the session ──────────────────────────────────────────────
    separator("Session Start")
    welcome = mentor.start("largest_element")
    print(welcome)

    # ── Question 1: wrong answer first, then correct ───────────────────
    separator("Q1 — Wrong attempt")
    response = mentor.answer("I would look at all of them")
    print(f"Student: 'I would look at all of them'")
    print(f"Mentor : {response.message}")

    separator("Q1 — Asking for a hint")
    print(mentor.hint())

    separator("Q1 — Correct attempt")
    response = mentor.answer("I would compare each number to find the biggest")
    print(f"Student: 'I would compare each number to find the biggest'")
    print(f"Mentor : {response.message}")

    # ── Question 2: correct first try ─────────────────────────────────
    separator("Q2 — Correct attempt")
    response = mentor.answer("I need to remember the current maximum")
    print(f"Student: 'I need to remember the current maximum'")
    print(f"Mentor : {response.message}")

    # ── Question 3: correct first try ─────────────────────────────────
    separator("Q3 — Correct attempt")
    response = mentor.answer("Store it in a variable")
    print(f"Student: 'Store it in a variable'")
    print(f"Mentor : {response.message}")

    # ── Reflection 1 ──────────────────────────────────────────────────
    separator("Reflection 1")
    response = mentor.answer(
        "If the array is empty there is nothing to compare, "
        "so we should return None or raise an error."
    )
    print(f"Student: (reflection on empty array)")
    print(f"Mentor : {response.message}")

    # ── Reflection 2 ──────────────────────────────────────────────────
    separator("Reflection 2")
    response = mentor.answer(
        "If all values are equal the largest is just that repeated value."
    )
    print(f"Student: (reflection on equal values)")
    print(f"Mentor : {response.message}")

    # ── Session Summary ────────────────────────────────────────────────
    separator("Summary")
    print(mentor.get_summary())

    assert mentor.is_complete(), "Session should be complete after all steps."
    print("\n✅ Demo finished — all assertions passed.")


if __name__ == "__main__":
    demo()
