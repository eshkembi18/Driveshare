"""
DriveShare – Authentication Service
Handles user registration, login, and session management.
Uses the Singleton SessionManager and Chain-of-Responsibility for recovery.
"""

import hashlib
from typing import Optional, Tuple
from db.database import get_connection
from patterns.singleton import SessionManager


def _hash(password: str) -> str:
    """SHA-256 hash of a plain-text password."""
    return hashlib.sha256(password.encode()).hexdigest()


class AuthService:
    """Stateless service – all state lives in the DB or the Singleton session."""

    # ── Registration ───────────────────────────────────────────────────────────

    @staticmethod
    def register(
        username:  str,
        email:     str,
        password:  str,
        question1: str, answer1: str,
        question2: str, answer2: str,
        question3: str, answer3: str,
    ) -> Tuple[bool, str]:
        """
        Create a new user + security questions row.
        Returns (success, message).
        """
        if not username or not email or not password:
            return False, "Username, email and password are required."

        conn = get_connection()
        try:
            cursor = conn.execute(
                "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                (username.strip(), email.strip().lower(), _hash(password))
            )
            user_id = cursor.lastrowid
            conn.execute(
                """INSERT INTO security_questions
                       (user_id, question1, answer1, question2, answer2, question3, answer3)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (user_id,
                 question1, answer1.strip().lower(),
                 question2, answer2.strip().lower(),
                 question3, answer3.strip().lower())
            )
            conn.commit()
            return True, "Registration successful!"
        except Exception as exc:
            conn.rollback()
            if "UNIQUE" in str(exc):
                return False, "Username or email already exists."
            return False, f"Registration failed: {exc}"
        finally:
            conn.close()

    # ── Login ──────────────────────────────────────────────────────────────────

    @staticmethod
    def login(email: str, password: str) -> Tuple[bool, str]:
        """
        Verify credentials and store user in SessionManager on success.
        Returns (success, message).
        """
        conn = get_connection()
        row = conn.execute(
            "SELECT * FROM users WHERE email = ? AND password = ?",
            (email.strip().lower(), _hash(password))
        ).fetchone()
        conn.close()

        if not row:
            return False, "Invalid email or password."

        SessionManager().login(dict(row))
        return True, f"Welcome back, {row['username']}!"

    # ── Logout ─────────────────────────────────────────────────────────────────

    @staticmethod
    def logout() -> None:
        SessionManager().logout()

    # ── Profile / balance helpers ──────────────────────────────────────────────

    @staticmethod
    def get_current_user() -> Optional[dict]:
        return SessionManager().current_user

    @staticmethod
    def refresh_session() -> None:
        """Re-read the current user from the DB (e.g. after balance change)."""
        session = SessionManager()
        if session.user_id:
            conn = get_connection()
            row = conn.execute(
                "SELECT * FROM users WHERE id = ?", (session.user_id,)
            ).fetchone()
            conn.close()
            if row:
                session.login(dict(row))
