"""
mentor.py — The Mentor engine for Chanakya.

The Mentor is the single public-facing class that drives a learning session.
It owns the state machine, evaluation logic, and all text the student sees.

State machine:
    START → QUESTION → EVALUATE → NEXT_QUESTION → REFLECTION → COMPLETE

Design decisions:
- The Mentor holds NO problem-specific logic. All content lives in Problem
  and Question objects, making the Mentor fully generic.
- Evaluation is intentionally primitive (keyword matching). This is a
  deliberate V0.1 constraint — the interface is designed so a smarter
  evaluator can be swapped in later without touching anything else.
- Session state is kept inside the Mentor instance. For Jupyter/Colab use,
  one Mentor instance persists across cells, giving a natural session scope.
"""

from enum import Enum, auto
from typing import Optional, List

from chanakya.models import Problem, Question
from chanakya.problems import load_problem


# ---------------------------------------------------------------------------
# State machine
# ---------------------------------------------------------------------------

class SessionState(Enum):
    """All valid states a Chanakya learning session can be in."""
    START = auto()          # Session created but not yet started
    QUESTION = auto()       # A question has been posed and awaits an answer
    REFLECTION = auto()     # All questions done; reflection prompts are shown
    COMPLETE = auto()       # Session fully finished


# ---------------------------------------------------------------------------
# Response container
# ---------------------------------------------------------------------------

class MentorResponse:
    """
    A structured reply from the Mentor after the student provides an answer.

    Attributes:
        message     : Text to display to the student.
        is_correct  : Whether the answer was accepted.
        is_complete : Whether the full session is now finished.
    """

    def __init__(
        self,
        message: str,
        is_correct: bool = False,
        is_complete: bool = False,
    ) -> None:
        self.message = message
        self.is_correct = is_correct
        self.is_complete = is_complete

    def __repr__(self) -> str:
        return (
            f"MentorResponse("
            f"is_correct={self.is_correct}, "
            f"is_complete={self.is_complete}, "
            f'message="{self.message}")'
        )


# ---------------------------------------------------------------------------
# Mentor engine
# ---------------------------------------------------------------------------

class Mentor:
    """
    Drives a Chanakya learning session from start to completion.

    Typical usage:
        mentor = Mentor()
        mentor.start("largest_element")

        while not mentor.is_complete():
            print(mentor.get_current_question())
            user_input = input("> ")
            response = mentor.answer(user_input)
            print(response.message)

        print(mentor.get_summary())

    The Mentor can also be used non-interactively — call answer() with any
    string and inspect the returned MentorResponse programmatically.
    """

    def __init__(self) -> None:
        self._problem: Optional[Problem] = None
        self._state: SessionState = SessionState.START
        self._current_question_index: int = 0
        self._hint_used: List[bool] = []       # True if student asked for hint
        self._attempts: List[int] = []         # Attempt counts per question
        self._reflection_index: int = 0

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def start(self, problem_id: str) -> str:
        """
        Load a problem and begin the session.

        Args:
            problem_id: Slug of the problem to load (e.g. "largest_element").

        Returns:
            A welcome string containing the problem statement and first question.

        Raises:
            ValueError: If the problem_id is not in the registry.
            RuntimeError: If a session is already active.
        """
        if self._state != SessionState.START:
            raise RuntimeError(
                "A session is already active. "
                "Create a new Mentor() instance to start a fresh session."
            )

        self._problem = load_problem(problem_id)
        self._hint_used = [False] * len(self._problem.questions)
        self._attempts = [0] * len(self._problem.questions)
        self._state = SessionState.QUESTION

        return self._build_welcome()

    def answer(self, user_input: str) -> MentorResponse:
        """
        Process the student's response for the current state.

        In QUESTION state : evaluate the answer against accepted keywords.
        In REFLECTION state: acknowledge the reflection and advance.
        In COMPLETE state  : inform the student the session is over.

        Args:
            user_input: Raw text typed by the student.

        Returns:
            A MentorResponse with feedback text and status flags.

        Raises:
            RuntimeError: If start() has not been called yet.
        """
        self._require_active_session()

        if self._state == SessionState.COMPLETE:
            return MentorResponse(
                message="This session is already complete. "
                        "Start a new Mentor() to try another problem.",
                is_correct=False,
                is_complete=True,
            )

        if self._state == SessionState.REFLECTION:
            return self._handle_reflection(user_input)

        # STATE: QUESTION
        return self._handle_answer(user_input)

    def hint(self) -> str:
        """
        Return the hint for the current question and record that it was used.

        Returns:
            Hint text as a string.

        Raises:
            RuntimeError: If called outside of QUESTION state.
        """
        self._require_active_session()
        if self._state != SessionState.QUESTION:
            raise RuntimeError("Hints are only available during a question.")

        idx = self._current_question_index
        self._hint_used[idx] = True
        return f"💡 Hint: {self._current_question().hint}"

    def get_current_question(self) -> str:
        """
        Return the text of the current question (QUESTION state) or the
        current reflection prompt (REFLECTION state).

        Returns:
            Question or reflection text. Empty string if session is complete.
        """
        if self._state == SessionState.QUESTION:
            q = self._current_question()
            idx = self._current_question_index + 1
            total = len(self._problem.questions)
            return f"[Question {idx}/{total}] {q.text}"

        if self._state == SessionState.REFLECTION:
            r = self._problem.reflection_questions[self._reflection_index]
            idx = self._reflection_index + 1
            total = len(self._problem.reflection_questions)
            return f"[Reflection {idx}/{total}] {r}"

        return ""

    def is_complete(self) -> bool:
        """Return True when the session has reached COMPLETE state."""
        return self._state == SessionState.COMPLETE

    def get_summary(self) -> str:
        """
        Build a human-readable summary of the session.

        Returns:
            A multi-line string summarising attempt counts and hint usage.

        Raises:
            RuntimeError: If the session has not started yet.
        """
        self._require_active_session()

        lines: List[str] = [
            "=" * 50,
            f"📋  Session Summary — {self._problem.name}",
            "=" * 50,
        ]

        for i, question in enumerate(self._problem.questions):
            attempts = self._attempts[i]
            hint_flag = " (hint used)" if self._hint_used[i] else ""
            lines.append(
                f"  Q{i + 1}: {attempts} attempt(s){hint_flag}"
            )

        lines += [
            "-" * 50,
            "✅  All questions and reflections completed!",
            "    Keep practising — understanding the 'why' matters most.",
            "=" * 50,
        ]
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _handle_answer(self, user_input: str) -> MentorResponse:
        """Evaluate the student's answer for the current question."""
        idx = self._current_question_index
        self._attempts[idx] += 1

        if self._evaluate(user_input, self._current_question()):
            return self._advance_after_correct()

        # Wrong answer — give encouraging feedback
        attempts = self._attempts[idx]
        retry_msg = (
            f"Not quite. Think carefully and try again."
            if attempts == 1
            else f"Still not there yet. You can type 'hint' to get a clue."
        )
        return MentorResponse(message=retry_msg, is_correct=False)

    def _handle_reflection(self, user_input: str) -> MentorResponse:
        """Acknowledge a reflection response and advance."""
        reflection = self._problem.reflection_questions[self._reflection_index]
        ack = (
            f"Good thinking on: \"{reflection}\"\n"
            f"Reflecting on edge cases builds deeper understanding."
        )
        self._reflection_index += 1

        if self._reflection_index >= len(self._problem.reflection_questions):
            self._state = SessionState.COMPLETE
            return MentorResponse(
                message=ack + "\n\n🎉 You've completed the session!",
                is_correct=True,
                is_complete=True,
            )

        next_reflection = self.get_current_question()
        return MentorResponse(
            message=f"{ack}\n\n{next_reflection}",
            is_correct=True,
            is_complete=False,
        )

    def _advance_after_correct(self) -> MentorResponse:
        """Move to the next question, reflection phase, or completion."""
        self._current_question_index += 1

        if self._current_question_index < len(self._problem.questions):
            next_q = self.get_current_question()
            return MentorResponse(
                message=f"✅ Correct!\n\n{next_q}",
                is_correct=True,
                is_complete=False,
            )

        # All questions answered — move to reflection
        self._state = SessionState.REFLECTION
        self._reflection_index = 0

        if self._problem.reflection_questions:
            first_reflection = self.get_current_question()
            return MentorResponse(
                message=(
                    "✅ Correct! You've answered all questions.\n\n"
                    "Now take a moment to reflect:\n\n"
                    f"{first_reflection}\n"
                    "(Type your thoughts and press Enter to continue.)"
                ),
                is_correct=True,
                is_complete=False,
            )

        # No reflection questions — go straight to COMPLETE
        self._state = SessionState.COMPLETE
        return MentorResponse(
            message="✅ Correct! 🎉 Session complete!",
            is_correct=True,
            is_complete=True,
        )

    def _evaluate(self, user_input: str, question: Question) -> bool:
        """
        Rule-based keyword evaluator (V0.1).

        Converts input to lowercase and checks whether any accepted keyword
        appears as a substring. This is deliberately simple — future versions
        can replace this function with NLP or embedding-based matching without
        changing any other code.

        Args:
            user_input: Raw string from the student.
            question  : The Question object whose keywords are checked.

        Returns:
            True if at least one accepted keyword is found; False otherwise.
        """
        normalised = user_input.lower().strip()
        return any(kw in normalised for kw in question.accepted_keywords)

    def _current_question(self) -> Question:
        """Return the Question object at the current index."""
        return self._problem.questions[self._current_question_index]

    def _build_welcome(self) -> str:
        """Compose the opening message shown when a session starts."""
        problem = self._problem
        first_q = self.get_current_question()
        return (
            f"\n{'=' * 50}\n"
            f"🎓  Chanakya — {problem.name}\n"
            f"{'=' * 50}\n\n"
            f"Problem:\n  {problem.statement}\n\n"
            f"Let's work through this step by step.\n\n"
            f"{first_q}\n"
        )

    def _require_active_session(self) -> None:
        """Raise RuntimeError if start() has not been called."""
        if self._problem is None:
            raise RuntimeError(
                "No active session. Call mentor.start(problem_id) first."
            )
