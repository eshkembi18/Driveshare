"""
DriveShare – Singleton Pattern
==============================
SessionManager is a Singleton that holds the currently logged-in user
for the lifetime of the application.  Only one instance can ever exist;
every import that calls SessionManager() gets the same object.

Pattern roles
─────────────
  Singleton class  →  SessionManager
  Controlled resource  →  current_user (the logged-in User dict)
"""

from __future__ import annotations
from typing import Optional


class SessionManager:
    """
    Singleton session manager.

    Usage
    ─────
        session = SessionManager()
        session.login(user_dict)
        user = session.current_user
        session.logout()
    """

    _instance: Optional["SessionManager"] = None   # class-level single instance

    # ── Singleton constructor ──────────────────────────────────────────────────
    def __new__(cls) -> "SessionManager":
        """
        Override __new__ so that the class returns the same instance every time.
        On first call the instance is created and stored in _instance; subsequent
        calls return that stored reference.
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._current_user = None   # initialise state once
        return cls._instance

    # ── Public API ─────────────────────────────────────────────────────────────
    def login(self, user: dict) -> None:
        """Store a user dict as the active session."""
        self._current_user = user

    def logout(self) -> None:
        """Clear the active session."""
        self._current_user = None

    @property
    def current_user(self) -> Optional[dict]:
        """Return the currently logged-in user dict, or None."""
        return self._current_user

    @property
    def is_logged_in(self) -> bool:
        """Convenience check."""
        return self._current_user is not None

    @property
    def user_id(self) -> Optional[int]:
        """Shortcut to the current user's id."""
        return self._current_user["id"] if self._current_user else None

    @property
    def username(self) -> Optional[str]:
        """Shortcut to the current user's username."""
        return self._current_user["username"] if self._current_user else None
