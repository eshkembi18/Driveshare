"""
DriveShare – Chain of Responsibility Pattern
=============================================
Implements password recovery via three security questions.
Each question is a separate handler in the chain; the user must answer
all three correctly before they are allowed to reset their password.

Pattern roles
─────────────
  Handler interface    →  SecurityHandler  (abstract base)
  Concrete Handlers    →  Question1Handler, Question2Handler, Question3Handler
  Client               →  PasswordRecoveryService
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional
import hashlib
from db.database import get_connection


# ── Utility ────────────────────────────────────────────────────────────────────

def _hash(password: str) -> str:
    """Return the SHA-256 hex digest of a plain-text password."""
    return hashlib.sha256(password.encode()).hexdigest()


# ── Handler interface ──────────────────────────────────────────────────────────

class SecurityHandler(ABC):
    """
    Abstract base for every link in the security-question chain.
    Subclasses implement _verify_answer(); the chain logic lives here.
    """

    def __init__(self):
        self._next_handler: Optional["SecurityHandler"] = None

    # ── Chain wiring ───────────────────────────────────────────────────────────

    def set_next(self, handler: "SecurityHandler") -> "SecurityHandler":
        """
        Attach the next handler and return it so calls can be chained:
            h1.set_next(h2).set_next(h3)
        """
        self._next_handler = handler
        return handler

    # ── Chain execution ────────────────────────────────────────────────────────

    def handle(self, request: dict) -> bool:
        """
        Try to verify this handler's answer.
        On success pass the request to the next handler (if any).
        Returns True only when the entire chain succeeds.
        """
        if not self._verify_answer(request):
            return False                         # wrong answer – chain breaks

        if self._next_handler:
            return self._next_handler.handle(request)

        return True                              # end of chain – all passed

    # ── Abstract step ──────────────────────────────────────────────────────────

    @abstractmethod
    def _verify_answer(self, request: dict) -> bool:
        """Check this handler's specific question against the DB."""


# ── Concrete Handlers ──────────────────────────────────────────────────────────

class Question1Handler(SecurityHandler):
    """Verifies the answer to security question #1."""

    def _verify_answer(self, request: dict) -> bool:
        row = request.get("_sq_row")
        if not row:
            return False
        correct = row["answer1"].strip().lower()
        given   = request.get("answer1", "").strip().lower()
        result  = correct == given
        print(f"[Chain] Question 1 – {'✓ PASS' if result else '✗ FAIL'}")
        return result


class Question2Handler(SecurityHandler):
    """Verifies the answer to security question #2."""

    def _verify_answer(self, request: dict) -> bool:
        row = request.get("_sq_row")
        if not row:
            return False
        correct = row["answer2"].strip().lower()
        given   = request.get("answer2", "").strip().lower()
        result  = correct == given
        print(f"[Chain] Question 2 – {'✓ PASS' if result else '✗ FAIL'}")
        return result


class Question3Handler(SecurityHandler):
    """Verifies the answer to security question #3."""

    def _verify_answer(self, request: dict) -> bool:
        row = request.get("_sq_row")
        if not row:
            return False
        correct = row["answer3"].strip().lower()
        given   = request.get("answer3", "").strip().lower()
        result  = correct == given
        print(f"[Chain] Question 3 – {'✓ PASS' if result else '✗ FAIL'}")
        return result


# ── Service façade ─────────────────────────────────────────────────────────────

class PasswordRecoveryService:
    """
    Builds and runs the three-handler chain.
    Returns (success: bool, message: str).
    """

    def __init__(self):
        # Build the chain: Q1 → Q2 → Q3
        self._q1 = Question1Handler()
        self._q2 = Question2Handler()
        self._q3 = Question3Handler()
        self._q1.set_next(self._q2).set_next(self._q3)

    def get_security_questions(self, email: str) -> Optional[dict]:
        """
        Look up the security questions for the given e-mail address.
        Returns a dict with question1/2/3 keys, or None if not found.
        """
        conn = get_connection()
        row = conn.execute(
            """SELECT sq.question1, sq.question2, sq.question3
               FROM security_questions sq
               JOIN users u ON u.id = sq.user_id
               WHERE u.email = ?""",
            (email,)
        ).fetchone()
        conn.close()
        return dict(row) if row else None

    def verify_and_reset(
        self,
        email:       str,
        answer1:     str,
        answer2:     str,
        answer3:     str,
        new_password: str,
    ) -> tuple[bool, str]:
        """
        Run the chain.  If all three answers are correct, reset the password.

        Returns
        ───────
        (True,  "Password reset successfully.")  on full chain success
        (False, "Incorrect answer(s).")           on any chain failure
        (False, "User not found.")                if email doesn't exist
        """
        conn = get_connection()
        user_row = conn.execute(
            "SELECT id FROM users WHERE email = ?", (email,)
        ).fetchone()
        sq_row = conn.execute(
            """SELECT sq.* FROM security_questions sq
               JOIN users u ON u.id = sq.user_id
               WHERE u.email = ?""",
            (email,)
        ).fetchone()
        conn.close()

        if not user_row or not sq_row:
            return False, "User not found."

        request = {
            "_sq_row": sq_row,
            "answer1": answer1,
            "answer2": answer2,
            "answer3": answer3,
        }

        if self._q1.handle(request):
            # All three handlers passed – update the password
            conn = get_connection()
            conn.execute(
                "UPDATE users SET password = ? WHERE id = ?",
                (_hash(new_password), user_row["id"])
            )
            conn.commit()
            conn.close()
            return True, "Password reset successfully."
        else:
            return False, "One or more security answers were incorrect."
