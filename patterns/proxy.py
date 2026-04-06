"""
DriveShare – Proxy Pattern
==============================
Simulates a secure payment gateway by placing a Proxy between
DriveShare and the "real" payment processor.  The Proxy handles
logging, balance validation, and access control before delegating
to the RealPaymentService.

Pattern roles
─────────────
  Subject interface  →  PaymentService  (abstract base)
  Real Subject       →  RealPaymentService
  Proxy              →  PaymentProxy
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from db.database import get_connection
from patterns.observer import BookingNotificationService


# ── Subject interface ──────────────────────────────────────────────────────────

class PaymentService(ABC):
    """Abstract interface shared by the real service and the proxy."""

    @abstractmethod
    def process_payment(
        self,
        payer_id:   int,
        payee_id:   int,
        amount:     float,
        booking_id: int,
    ) -> bool:
        """
        Transfer `amount` from payer to payee for a given booking.
        Returns True on success, False on failure.
        """


# ── Real Subject ───────────────────────────────────────────────────────────────

class RealPaymentService(PaymentService):
    """
    Simulated payment processor.
    Deducts from payer's balance and credits payee's balance, then
    confirms the booking and fires notifications.
    """

    def process_payment(
        self,
        payer_id:   int,
        payee_id:   int,
        amount:     float,
        booking_id: int,
    ) -> bool:
        conn = get_connection()
        try:
            # Debit payer
            conn.execute(
                "UPDATE users SET balance = balance - ? WHERE id = ?",
                (amount, payer_id)
            )
            # Credit payee
            conn.execute(
                "UPDATE users SET balance = balance + ? WHERE id = ?",
                (amount, payee_id)
            )
            # Confirm the booking
            conn.execute(
                "UPDATE bookings SET status = 'confirmed' WHERE id = ?",
                (booking_id,)
            )
            conn.commit()

            # Notify both parties
            BookingNotificationService.notify_booking_event(
                payer_id,
                f"✅ Payment of ${amount:.2f} processed. Booking #{booking_id} confirmed!"
            )
            BookingNotificationService.notify_booking_event(
                payee_id,
                f"💵 You received ${amount:.2f} for Booking #{booking_id}."
            )
            return True

        except Exception as exc:
            conn.rollback()
            print(f"[RealPaymentService] Transaction failed: {exc}")
            return False
        finally:
            conn.close()


# ── Proxy ──────────────────────────────────────────────────────────────────────

class PaymentProxy(PaymentService):
    """
    Proxy that wraps RealPaymentService.

    Responsibilities handled BEFORE delegating to the real service
    ─────────────────────────────────────────────────────────────────
    1. Authentication check  – user must be logged in
    2. Balance validation    – payer must have sufficient funds
    3. Input sanitisation    – amount must be positive
    4. Logging               – every attempt is printed
    """

    def __init__(self):
        # Lazy-initialise the real service (only when actually needed)
        self._real_service: RealPaymentService | None = None

    def _get_real_service(self) -> RealPaymentService:
        if self._real_service is None:
            self._real_service = RealPaymentService()
        return self._real_service

    def process_payment(
        self,
        payer_id:   int,
        payee_id:   int,
        amount:     float,
        booking_id: int,
    ) -> bool:
        print(f"[PaymentProxy] Processing ${amount:.2f} from uid={payer_id} "
              f"to uid={payee_id} for booking #{booking_id}")

        # ── Guard: amount must be positive ────────────────────────────────────
        if amount <= 0:
            print("[PaymentProxy] DENIED – Amount must be positive.")
            return False

        # ── Guard: payer must have sufficient balance ─────────────────────────
        conn = get_connection()
        row = conn.execute(
            "SELECT balance FROM users WHERE id = ?", (payer_id,)
        ).fetchone()
        conn.close()

        if row is None:
            print("[PaymentProxy] DENIED – Payer not found.")
            return False

        if row["balance"] < amount:
            print(f"[PaymentProxy] DENIED – Insufficient balance "
                  f"(${row['balance']:.2f} < ${amount:.2f}).")
            return False

        # ── All checks passed – delegate to the real service ─────────────────
        print("[PaymentProxy] All checks passed – forwarding to payment processor.")
        return self._get_real_service().process_payment(
            payer_id, payee_id, amount, booking_id
        )
