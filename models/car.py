"""
DriveShare – Car & Booking Service
Handles car searches, booking creation, overlap prevention,
watch-list management, and rental history.
"""

from __future__ import annotations
from datetime import date, datetime
from typing import List, Optional, Tuple
from db.database import get_connection
from patterns.builder import StandardCarListingBuilder, CarListingDirector
from patterns.observer import BookingNotificationService
from patterns.proxy import PaymentProxy
from patterns.singleton import SessionManager


# ── Car Service ────────────────────────────────────────────────────────────────

class CarService:
    """CRUD operations and search for car listings."""

    # ── Create (uses Builder) ──────────────────────────────────────────────────

    @staticmethod
    def create_listing(
        make: str, model: str, year: int, mileage: int,
        location: str, price_per_day: float, description: str = ""
    ) -> Tuple[bool, str]:
        """Build and save a car listing for the currently logged-in owner."""
        session = SessionManager()
        if not session.is_logged_in:
            return False, "You must be logged in to list a car."

        try:
            director = CarListingDirector(StandardCarListingBuilder())
            listing  = director.build_from_form(
                owner_id      = session.user_id,
                make          = make,
                model         = model,
                year          = int(year),
                mileage       = int(mileage),
                location      = location,
                price_per_day = float(price_per_day),
                description   = description,
            )
            car_id = listing.save()
            return True, f"Car listed successfully (ID #{car_id})."
        except ValueError as exc:
            return False, str(exc)

    # ── Read / Search ──────────────────────────────────────────────────────────

    @staticmethod
    def search_cars(
        location: str = "",
        start_date: str = "",
        end_date: str = "",
        max_price: float = 0.0,
    ) -> List[dict]:
        """
        Return available cars matching the given filters.
        Overlap check: exclude cars already booked for the requested dates.
        """
        conn   = get_connection()
        params = []
        query  = "SELECT c.*, u.username AS owner_name FROM cars c JOIN users u ON u.id = c.owner_id WHERE c.available = 1"

        if location:
            query += " AND LOWER(c.location) LIKE ?"
            params.append(f"%{location.lower()}%")

        if max_price > 0:
            query += " AND c.price_per_day <= ?"
            params.append(max_price)

        if start_date and end_date:
            # Exclude cars with any confirmed/pending booking that overlaps
            query += """
                AND c.id NOT IN (
                    SELECT car_id FROM bookings
                    WHERE status IN ('pending', 'confirmed')
                      AND NOT (end_date < ? OR start_date > ?)
                )
            """
            params.extend([start_date, end_date])

        rows = conn.execute(query, params).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_owner_cars(owner_id: int) -> List[dict]:
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM cars WHERE owner_id = ?", (owner_id,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_car(car_id: int) -> Optional[dict]:
        conn = get_connection()
        row  = conn.execute("SELECT * FROM cars WHERE id = ?", (car_id,)).fetchone()
        conn.close()
        return dict(row) if row else None

    # ── Update ─────────────────────────────────────────────────────────────────

    @staticmethod
    def update_listing(
        car_id: int,
        price_per_day: float,
        available: bool,
        description: str,
    ) -> Tuple[bool, str]:
        """Update price / availability for an owner's listing."""
        session = SessionManager()
        conn    = get_connection()
        car     = conn.execute("SELECT * FROM cars WHERE id = ?", (car_id,)).fetchone()

        if not car or car["owner_id"] != session.user_id:
            conn.close()
            return False, "Car not found or access denied."

        old_price     = car["price_per_day"]
        old_available = car["available"]

        conn.execute(
            "UPDATE cars SET price_per_day=?, available=?, description=? WHERE id=?",
            (price_per_day, 1 if available else 0, description, car_id)
        )
        conn.commit()
        conn.close()

        # Observer notifications
        if available and not old_available:
            BookingNotificationService.notify_car_available(car_id)
        elif price_per_day < old_price:
            BookingNotificationService.notify_price_drop(car_id)

        return True, "Listing updated."

    # ── Watch list ─────────────────────────────────────────────────────────────

    @staticmethod
    def watch_car(car_id: int, max_price: float = 0.0) -> Tuple[bool, str]:
        session = SessionManager()
        if not session.is_logged_in:
            return False, "Must be logged in."
        conn = get_connection()
        try:
            conn.execute(
                "INSERT OR REPLACE INTO watched_cars (user_id, car_id, max_price) VALUES (?,?,?)",
                (session.user_id, car_id, max_price if max_price > 0 else None)
            )
            conn.commit()
            return True, "Car added to watch list."
        except Exception as exc:
            return False, str(exc)
        finally:
            conn.close()

    @staticmethod
    def get_watched_cars(user_id: int) -> List[dict]:
        conn = get_connection()
        rows = conn.execute(
            """SELECT c.*, wc.max_price AS watch_price
               FROM watched_cars wc
               JOIN cars c ON c.id = wc.car_id
               WHERE wc.user_id = ?""",
            (user_id,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]


# ── Booking Service ────────────────────────────────────────────────────────────

class BookingService:
    """Handles booking creation, payment, history, and cancellation."""

    # ── Create booking ─────────────────────────────────────────────────────────

    @staticmethod
    def create_booking(car_id: int, start_date: str, end_date: str) -> Tuple[bool, str, int]:
        """
        Reserve a car.  Returns (success, message, booking_id).
        Does NOT process payment yet – payment is a separate step.
        """
        session = SessionManager()
        if not session.is_logged_in:
            return False, "Must be logged in.", 0

        # Parse dates
        try:
            sd = datetime.strptime(start_date, "%Y-%m-%d").date()
            ed = datetime.strptime(end_date,   "%Y-%m-%d").date()
        except ValueError:
            return False, "Invalid date format. Use YYYY-MM-DD.", 0

        if sd >= ed:
            return False, "End date must be after start date.", 0
        if sd < date.today():
            return False, "Start date cannot be in the past.", 0

        conn = get_connection()

        # Check car exists and is available
        car = conn.execute("SELECT * FROM cars WHERE id = ?", (car_id,)).fetchone()
        if not car or not car["available"]:
            conn.close()
            return False, "Car is not available.", 0

        if car["owner_id"] == session.user_id:
            conn.close()
            return False, "You cannot rent your own car.", 0

        # Overlap check – prevent double-booking
        overlap = conn.execute(
            """SELECT id FROM bookings
               WHERE car_id = ? AND status IN ('pending','confirmed')
                 AND NOT (end_date < ? OR start_date > ?)""",
            (car_id, start_date, end_date)
        ).fetchone()

        if overlap:
            conn.close()
            return False, "Car is already booked for those dates.", 0

        # Calculate total
        days        = (ed - sd).days
        total_price = days * car["price_per_day"]

        cursor = conn.execute(
            """INSERT INTO bookings (car_id, renter_id, start_date, end_date, total_price)
               VALUES (?, ?, ?, ?, ?)""",
            (car_id, session.user_id, start_date, end_date, total_price)
        )
        booking_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return True, f"Booking created (${total_price:.2f} for {days} days).", booking_id

    # ── Pay ────────────────────────────────────────────────────────────────────

    @staticmethod
    def pay_booking(booking_id: int) -> Tuple[bool, str]:
        """
        Process payment for an existing booking using the PaymentProxy.
        """
        session = SessionManager()
        conn    = get_connection()

        booking = conn.execute(
            "SELECT b.*, c.owner_id FROM bookings b JOIN cars c ON c.id = b.car_id WHERE b.id = ?",
            (booking_id,)
        ).fetchone()
        conn.close()

        if not booking:
            return False, "Booking not found."
        if booking["status"] == "confirmed":
            return False, "Already paid."
        if booking["renter_id"] != session.user_id:
            return False, "Access denied."

        proxy   = PaymentProxy()
        success = proxy.process_payment(
            payer_id   = booking["renter_id"],
            payee_id   = booking["owner_id"],
            amount     = booking["total_price"],
            booking_id = booking_id,
        )
        if success:
            from models.auth import AuthService
            AuthService.refresh_session()
            return True, "Payment successful! Booking confirmed."
        return False, "Payment failed. Check your balance."

    # ── History ────────────────────────────────────────────────────────────────

    @staticmethod
    def get_user_bookings(user_id: int) -> List[dict]:
        conn  = get_connection()
        rows  = conn.execute(
            """SELECT b.*, c.make, c.model, c.year, c.location,
                      u.username AS renter_name
               FROM bookings b
               JOIN cars c ON c.id = b.car_id
               JOIN users u ON u.id = b.renter_id
               WHERE b.renter_id = ?
               ORDER BY b.created_at DESC""",
            (user_id,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_owner_bookings(owner_id: int) -> List[dict]:
        conn = get_connection()
        rows = conn.execute(
            """SELECT b.*, c.make, c.model, c.year,
                      u.username AS renter_name
               FROM bookings b
               JOIN cars c ON c.id = b.car_id
               JOIN users u ON u.id = b.renter_id
               WHERE c.owner_id = ?
               ORDER BY b.created_at DESC""",
            (owner_id,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    # ── Cancel ─────────────────────────────────────────────────────────────────

    @staticmethod
    def cancel_booking(booking_id: int) -> Tuple[bool, str]:
        session = SessionManager()
        conn    = get_connection()
        booking = conn.execute(
            "SELECT * FROM bookings WHERE id = ?", (booking_id,)
        ).fetchone()

        if not booking or booking["renter_id"] != session.user_id:
            conn.close()
            return False, "Booking not found or access denied."

        if booking["status"] == "confirmed":
            conn.close()
            return False, "Cannot cancel a confirmed (paid) booking."

        conn.execute(
            "UPDATE bookings SET status = 'cancelled' WHERE id = ?", (booking_id,)
        )
        conn.commit()
        conn.close()
        return True, "Booking cancelled."
