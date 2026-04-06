"""
DriveShare – Observer Pattern
==============================
Notifies renters when a watched car becomes available or when its
rental price drops to meet the renter's defined threshold.

Pattern roles
─────────────
  Subject (Observable)  →  CarListingSubject
  Observer interface    →  CarObserver  (abstract base)
  Concrete Observer     →  RenterObserver
  Client glue           →  BookingNotificationService (used by the rest of
                            the app to fire notifications)
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List
from db.database import get_connection


# ── Observer interface ─────────────────────────────────────────────────────────

class CarObserver(ABC):
    """Abstract base for all observers that watch a car listing."""

    @abstractmethod
    def update(self, car: dict, event: str) -> None:
        """
        Called by the subject when a relevant change occurs.

        Parameters
        ──────────
        car   – dict representing the updated car row
        event – human-readable event string, e.g. 'available', 'price_drop'
        """


# ── Concrete Observer ──────────────────────────────────────────────────────────

class RenterObserver(CarObserver):
    """
    Concrete observer tied to one renter.
    Writes an in-app notification row and optionally prints to stdout
    (simulating an email / push notification).
    """

    def __init__(self, user_id: int, username: str, max_price: float | None = None):
        self.user_id   = user_id
        self.username  = username
        self.max_price = max_price   # price threshold set by the watcher

    def update(self, car: dict, event: str) -> None:
        """Persist a notification and log the simulated alert."""

        # Build a human-friendly message
        if event == "available":
            msg = (f"🚗 Good news, {self.username}! "
                   f"{car['year']} {car['make']} {car['model']} in "
                   f"{car['location']} is now available at "
                   f"${car['price_per_day']:.2f}/day.")
        elif event == "price_drop":
            msg = (f"💰 Price drop alert, {self.username}! "
                   f"{car['year']} {car['make']} {car['model']} is now "
                   f"${car['price_per_day']:.2f}/day – within your budget!")
        else:
            msg = f"Update on {car['make']} {car['model']}: {event}"

        # Check price threshold before notifying
        if event == "price_drop" and self.max_price is not None:
            if car["price_per_day"] > self.max_price:
                return   # price still above threshold – skip

        # Persist to the notifications table
        conn = get_connection()
        conn.execute(
            "INSERT INTO notifications (user_id, message) VALUES (?, ?)",
            (self.user_id, msg)
        )
        conn.commit()
        conn.close()

        print(f"[NOTIFY → {self.username}] {msg}")


# ── Subject (Observable) ───────────────────────────────────────────────────────

class CarListingSubject:
    """
    Subject that maintains a list of observers for one car listing.
    Observers are loaded fresh from the database each time notify() is
    called so that new watchers registered in the same session are included.
    """

    def __init__(self, car_id: int):
        self.car_id: int = car_id
        self._observers: List[CarObserver] = []

    # ── Observer registration ──────────────────────────────────────────────────

    def attach(self, observer: CarObserver) -> None:
        """Add an observer if not already present."""
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: CarObserver) -> None:
        """Remove an observer."""
        self._observers = [o for o in self._observers if o is not observer]

    def _load_observers_from_db(self) -> List[RenterObserver]:
        """
        Reload watchers for this car from the database.
        This ensures we always notify the latest set of watchers.
        """
        conn = get_connection()
        rows = conn.execute(
            """SELECT wc.user_id, u.username, wc.max_price
               FROM watched_cars wc
               JOIN users u ON u.id = wc.user_id
               WHERE wc.car_id = ?""",
            (self.car_id,)
        ).fetchall()
        conn.close()
        return [RenterObserver(r["user_id"], r["username"], r["max_price"])
                for r in rows]

    # ── Notification dispatch ──────────────────────────────────────────────────

    def notify(self, car: dict, event: str) -> None:
        """
        Notify all registered (and DB-loaded) observers about a car event.
        """
        db_observers = self._load_observers_from_db()
        all_observers = self._observers + db_observers
        for observer in all_observers:
            observer.update(car, event)


# ── Service façade used by the rest of the application ────────────────────────

class BookingNotificationService:
    """
    Façade that the GUI / booking logic calls to fire Observer notifications.
    Decouples the caller from the Subject/Observer wiring.
    """

    @staticmethod
    def notify_car_available(car_id: int) -> None:
        """Called when an owner marks a car as available again."""
        conn = get_connection()
        row = conn.execute("SELECT * FROM cars WHERE id = ?", (car_id,)).fetchone()
        conn.close()
        if row:
            subject = CarListingSubject(car_id)
            subject.notify(dict(row), "available")

    @staticmethod
    def notify_price_drop(car_id: int) -> None:
        """Called when an owner lowers the price of a car."""
        conn = get_connection()
        row = conn.execute("SELECT * FROM cars WHERE id = ?", (car_id,)).fetchone()
        conn.close()
        if row:
            subject = CarListingSubject(car_id)
            subject.notify(dict(row), "price_drop")

    @staticmethod
    def notify_booking_event(user_id: int, message: str) -> None:
        """Generic notification for booking confirmations / cancellations."""
        conn = get_connection()
        conn.execute(
            "INSERT INTO notifications (user_id, message) VALUES (?, ?)",
            (user_id, message)
        )
        conn.commit()
        conn.close()
        print(f"[BOOKING NOTIFY → uid={user_id}] {message}")
