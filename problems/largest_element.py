"""
largest_element.py — Problem definition for "Largest Element in Array".

This module exports a single factory function `get_problem()` that returns
a fully configured Problem instance. Every problem module must follow this
same contract: one public function, one Problem returned.

This pattern lets the Mentor engine discover and load any problem by its ID
without needing to know anything about the module's internals.
"""

from chanakya.models import Problem, Question


def get_problem() -> Problem:
    """
    Build and return the 'Largest Element in Array' problem.

    The problem guides students through three conceptual layers:
      1. The physical intuition (scanning a list on paper).
      2. The key insight (what must be remembered — the running maximum).
      3. The implementation primitive (a variable to hold that value).

    Returns:
        A fully configured Problem instance ready for the Mentor engine.
    """
    questions = [
        Question(
            text=(
                "How would you find the largest number if the array "
                "were written on paper?"
            ),
            accepted_keywords=["compare", "comparison", "check"],
            hint="Think about how you would compare numbers manually.",
        ),
        Question(
            text=(
                "What information must be remembered while comparing numbers?"
            ),
            accepted_keywords=["largest", "maximum", "max"],
            hint="What value changes as you inspect the array?",
        ),
        Question(
            text="Where should that information be stored?",
            accepted_keywords=["variable"],
            hint="Where can a program store a value for later use?",
        ),
    ]

    reflection_questions = [
        "What happens if the array is empty?",
        "What happens if all values are equal?",
    ]

    return Problem(
        problem_id="largest_element",
        name="Largest Element in Array",
        statement="Find the largest element in an array.",
        questions=questions,
        reflection_questions=reflection_questions,
    )
