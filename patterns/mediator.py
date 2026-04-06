"""
DriveShare – Mediator Pattern
==============================
Coordinates communication between different GUI panels so they don't
reference each other directly.  Each panel only knows about the Mediator.

Pattern roles
─────────────
  Mediator interface   →  UIMediator  (abstract base)
  Concrete Mediator    →  DriveShareMediator
  Colleague base       →  UIComponent  (abstract base)
  Concrete Colleagues  →  NavigationPanel, ContentPanel, StatusBar,
                           NotificationBadge
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass  # avoid circular imports with tkinter modules


# ── Mediator interface ─────────────────────────────────────────────────────────

class UIMediator(ABC):
    """Abstract mediator – all colleagues call notify() on this."""

    @abstractmethod
    def notify(self, sender: "UIComponent", event: str, data=None) -> None:
        """
        Handle an event fired by a colleague component.

        Parameters
        ──────────
        sender – the UI component that fired the event
        event  – string tag, e.g. 'login_success', 'navigate_search'
        data   – optional payload (user dict, booking id, …)
        """


# ── Colleague base ─────────────────────────────────────────────────────────────

class UIComponent(ABC):
    """
    Abstract base for all GUI panels that participate in mediated communication.
    Each component holds a reference to the mediator and calls notify()
    instead of talking to other components directly.
    """

    def __init__(self, mediator: UIMediator):
        self._mediator = mediator

    def notify(self, event: str, data=None) -> None:
        """Convenience wrapper – delegates to the mediator."""
        self._mediator.notify(self, event, data)


# ── Concrete Mediator ──────────────────────────────────────────────────────────

class DriveShareMediator(UIMediator):
    """
    Central coordinator for the DriveShare GUI.
    Registers component references after creation (to avoid circular deps)
    and routes events to the correct handler methods.
    """

    def __init__(self):
        # Components are registered after construction via register()
        self._components: dict[str, UIComponent] = {}

    def register(self, name: str, component: UIComponent) -> None:
        """Register a named UI component so the mediator can call methods on it."""
        self._components[name] = component

    def get(self, name: str) -> UIComponent | None:
        """Look up a registered component by name."""
        return self._components.get(name)

    # ── Central event router ───────────────────────────────────────────────────

    def notify(self, sender: UIComponent, event: str, data=None) -> None:
        """
        Route events to the appropriate handler method.
        This is the heart of the Mediator pattern: logic about *how* components
        interact lives here, not in the components themselves.
        """
        handler_name = f"_on_{event}"
        handler = getattr(self, handler_name, None)
        if handler:
            handler(sender, data)
        else:
            print(f"[Mediator] Unhandled event '{event}' from {type(sender).__name__}")

    # ── Event handlers ─────────────────────────────────────────────────────────

    def _on_login_success(self, sender: UIComponent, data) -> None:
        """After login: update status bar, refresh nav, show dashboard."""
        status = self._components.get("status_bar")
        nav    = self._components.get("nav")
        content = self._components.get("content")

        if status and hasattr(status, "set_user"):
            status.set_user(data)
        if nav and hasattr(nav, "show_logged_in"):
            nav.show_logged_in()
        if content and hasattr(content, "show_frame"):
            content.show_frame("dashboard")

    def _on_logout(self, sender: UIComponent, data) -> None:
        """On logout: clear status bar, reset nav, show login."""
        status = self._components.get("status_bar")
        nav    = self._components.get("nav")
        content = self._components.get("content")

        if status and hasattr(status, "clear_user"):
            status.clear_user()
        if nav and hasattr(nav, "show_logged_out"):
            nav.show_logged_out()
        if content and hasattr(content, "show_frame"):
            content.show_frame("login")

    def _on_navigate(self, sender: UIComponent, data) -> None:
        """Navigate to a named frame."""
        content = self._components.get("content")
        if content and hasattr(content, "show_frame") and data:
            content.show_frame(data)

    def _on_notification_update(self, sender: UIComponent, data) -> None:
        """Update the notification badge count."""
        badge = self._components.get("notification_badge")
        if badge and hasattr(badge, "update_count"):
            badge.update_count(data)

    def _on_booking_created(self, sender: UIComponent, data) -> None:
        """After a booking: refresh dashboard + notify badge."""
        content = self._components.get("content")
        if content and hasattr(content, "refresh_current"):
            content.refresh_current()
        self._on_notification_update(sender, None)

    def _on_car_listed(self, sender: UIComponent, data) -> None:
        """After listing a car: navigate to my listings panel."""
        content = self._components.get("content")
        if content and hasattr(content, "show_frame"):
            content.show_frame("my_listings")
