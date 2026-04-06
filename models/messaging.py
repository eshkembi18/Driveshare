"""
DriveShare – Messaging & Notification Service
Handles in-app messages between users and notification retrieval.
"""

from typing import List, Tuple
from db.database import get_connection
from patterns.singleton import SessionManager


class MessageService:
    """Send and retrieve messages between users."""

    @staticmethod
    def send_message(receiver_id: int, content: str) -> Tuple[bool, str]:
        session = SessionManager()
        if not session.is_logged_in:
            return False, "Must be logged in."
        if not content.strip():
            return False, "Message cannot be empty."
        if receiver_id == session.user_id:
            return False, "Cannot message yourself."

        conn = get_connection()
        conn.execute(
            "INSERT INTO messages (sender_id, receiver_id, content) VALUES (?,?,?)",
            (session.user_id, receiver_id, content.strip())
        )
        conn.commit()
        conn.close()
        return True, "Message sent."

    @staticmethod
    def get_inbox(user_id: int) -> List[dict]:
        conn  = get_connection()
        rows  = conn.execute(
            """SELECT m.*, u.username AS sender_name
               FROM messages m
               JOIN users u ON u.id = m.sender_id
               WHERE m.receiver_id = ?
               ORDER BY m.sent_at DESC""",
            (user_id,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_conversation(user_a: int, user_b: int) -> List[dict]:
        conn = get_connection()
        rows = conn.execute(
            """SELECT m.*, u.username AS sender_name
               FROM messages m
               JOIN users u ON u.id = m.sender_id
               WHERE (m.sender_id = ? AND m.receiver_id = ?)
                  OR (m.sender_id = ? AND m.receiver_id = ?)
               ORDER BY m.sent_at ASC""",
            (user_a, user_b, user_b, user_a)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def mark_read(message_id: int) -> None:
        conn = get_connection()
        conn.execute("UPDATE messages SET is_read = 1 WHERE id = ?", (message_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def unread_count(user_id: int) -> int:
        conn = get_connection()
        row  = conn.execute(
            "SELECT COUNT(*) AS cnt FROM messages WHERE receiver_id = ? AND is_read = 0",
            (user_id,)
        ).fetchone()
        conn.close()
        return row["cnt"] if row else 0


class NotificationService:
    """Retrieve and manage in-app notifications."""

    @staticmethod
    def get_notifications(user_id: int) -> List[dict]:
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def unread_count(user_id: int) -> int:
        conn = get_connection()
        row  = conn.execute(
            "SELECT COUNT(*) AS cnt FROM notifications WHERE user_id = ? AND is_read = 0",
            (user_id,)
        ).fetchone()
        conn.close()
        return row["cnt"] if row else 0

    @staticmethod
    def mark_all_read(user_id: int) -> None:
        conn = get_connection()
        conn.execute(
            "UPDATE notifications SET is_read = 1 WHERE user_id = ?", (user_id,)
        )
        conn.commit()
        conn.close()


class ReviewService:
    """Leave and retrieve reviews."""

    @staticmethod
    def leave_review(
        booking_id: int, reviewee_id: int, rating: int, comment: str
    ) -> Tuple[bool, str]:
        session = SessionManager()
        if not session.is_logged_in:
            return False, "Must be logged in."
        if not (1 <= rating <= 5):
            return False, "Rating must be between 1 and 5."

        conn = get_connection()
        try:
            conn.execute(
                """INSERT INTO reviews
                       (booking_id, reviewer_id, reviewee_id, rating, comment)
                   VALUES (?, ?, ?, ?, ?)""",
                (booking_id, session.user_id, reviewee_id, rating, comment.strip())
            )
            conn.commit()
            return True, "Review submitted."
        except Exception as exc:
            if "UNIQUE" in str(exc):
                return False, "You already reviewed this booking."
            return False, str(exc)
        finally:
            conn.close()

    @staticmethod
    def get_reviews_for_user(user_id: int) -> List[dict]:
        conn = get_connection()
        rows = conn.execute(
            """SELECT r.*, u.username AS reviewer_name
               FROM reviews r
               JOIN users u ON u.id = r.reviewer_id
               WHERE r.reviewee_id = ?
               ORDER BY r.created_at DESC""",
            (user_id,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]
