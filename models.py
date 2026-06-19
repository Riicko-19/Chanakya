"""
models.py — Core data models for the Chanakya learning system.

Defines the Problem dataclass, which is the single unit of knowledge
that every problem module must provide. Keeping models separate from
logic ensures the architecture stays extensible as more problems are added.
"""

from dataclasses import dataclass, field
from typing import List, Dict


@dataclass
class Question:
    """
    Represents a single guided question within a problem.

    Attributes:
        text              : The question shown to the student.
        accepted_keywords : A list of lowercase keywords; any one of them in
                            the student's answer counts as correct.
        hint              : A single hint surfaced when the student gets stuck.
    """
    text: str
    accepted_keywords: List[str]
    hint: str


@dataclass
class Problem:
    """
    The complete definition of a learning problem.

    A Problem is a self-contained learning unit. It carries everything the
    Mentor needs to guide a student through a concept — the statement,
    the ordered list of guided questions, and open-ended reflection prompts
    shown at the very end.

    Attributes:
        problem_id           : Unique slug used to look up the problem
                               (e.g. "largest_element").
        name                 : Human-readable title.
        statement            : Full problem description shown at the start.
        questions            : Ordered list of Question objects the student
                               must work through.
        reflection_questions : Open-ended prompts shown after all questions
                               are answered. No evaluation is performed on
                               these — they are for independent thinking.
    """
    problem_id: str
    name: str
    statement: str
    questions: List[Question]
    reflection_questions: List[str] = field(default_factory=list)
