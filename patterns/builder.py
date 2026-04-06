"""
DriveShare – Builder Pattern
==============================
Constructs a CarListing object with required and optional attributes
in a fluent, readable way without a sprawling constructor.

Pattern roles
─────────────
  Product           →  CarListing
  Builder interface →  CarListingBuilder  (abstract base)
  Concrete Builder  →  StandardCarListingBuilder
  Director          →  CarListingDirector  (optional helper)
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional
from db.database import get_connection


# ── Product ────────────────────────────────────────────────────────────────────

@dataclass
class CarListing:
    """
    Represents a fully constructed car listing ready to be saved to the DB.
    Required fields are set during builder construction; optional fields
    default to sensible values.
    """
    owner_id:      int
    make:          str
    model:         str
    year:          int
    mileage:       int
    location:      str
    price_per_day: float

    # Optional attributes assembled by the builder
    description:   str  = ""
    available:     bool = True

    def save(self) -> int:
        """
        Persist this listing to the database and return the new row id.
        """
        conn = get_connection()
        cursor = conn.execute(
            """INSERT INTO cars
                   (owner_id, make, model, year, mileage, location,
                    price_per_day, description, available)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (self.owner_id, self.make, self.model, self.year, self.mileage,
             self.location, self.price_per_day, self.description,
             1 if self.available else 0)
        )
        conn.commit()
        car_id = cursor.lastrowid
        conn.close()
        return car_id

    def __str__(self) -> str:
        avail = "Available" if self.available else "Unavailable"
        return (f"{self.year} {self.make} {self.model} | {self.location} | "
                f"${self.price_per_day:.2f}/day | {self.mileage} mi | {avail}")


# ── Builder interface ──────────────────────────────────────────────────────────

class CarListingBuilder(ABC):
    """Abstract builder declaring all construction steps."""

    @abstractmethod
    def set_owner(self, owner_id: int) -> "CarListingBuilder": ...

    @abstractmethod
    def set_make(self, make: str) -> "CarListingBuilder": ...

    @abstractmethod
    def set_model(self, model: str) -> "CarListingBuilder": ...

    @abstractmethod
    def set_year(self, year: int) -> "CarListingBuilder": ...

    @abstractmethod
    def set_mileage(self, mileage: int) -> "CarListingBuilder": ...

    @abstractmethod
    def set_location(self, location: str) -> "CarListingBuilder": ...

    @abstractmethod
    def set_price_per_day(self, price: float) -> "CarListingBuilder": ...

    @abstractmethod
    def set_description(self, desc: str) -> "CarListingBuilder": ...

    @abstractmethod
    def set_available(self, available: bool) -> "CarListingBuilder": ...

    @abstractmethod
    def build(self) -> CarListing: ...


# ── Concrete Builder ───────────────────────────────────────────────────────────

class StandardCarListingBuilder(CarListingBuilder):
    """
    Concrete builder for a standard DriveShare car listing.
    Each setter returns self for fluent chaining.
    """

    def __init__(self):
        self._reset()

    def _reset(self):
        """Initialise / reset the internal state dict."""
        self._data: dict = {
            "owner_id":      None,
            "make":          "",
            "model":         "",
            "year":          2020,
            "mileage":       0,
            "location":      "",
            "price_per_day": 0.0,
            "description":   "",
            "available":     True,
        }

    # ── Fluent setters ─────────────────────────────────────────────────────────

    def set_owner(self, owner_id: int) -> "StandardCarListingBuilder":
        self._data["owner_id"] = owner_id
        return self

    def set_make(self, make: str) -> "StandardCarListingBuilder":
        self._data["make"] = make.strip()
        return self

    def set_model(self, model: str) -> "StandardCarListingBuilder":
        self._data["model"] = model.strip()
        return self

    def set_year(self, year: int) -> "StandardCarListingBuilder":
        if year < 1900 or year > 2100:
            raise ValueError(f"Invalid year: {year}")
        self._data["year"] = year
        return self

    def set_mileage(self, mileage: int) -> "StandardCarListingBuilder":
        if mileage < 0:
            raise ValueError("Mileage cannot be negative.")
        self._data["mileage"] = mileage
        return self

    def set_location(self, location: str) -> "StandardCarListingBuilder":
        self._data["location"] = location.strip()
        return self

    def set_price_per_day(self, price: float) -> "StandardCarListingBuilder":
        if price <= 0:
            raise ValueError("Price per day must be positive.")
        self._data["price_per_day"] = price
        return self

    def set_description(self, desc: str) -> "StandardCarListingBuilder":
        self._data["description"] = desc.strip()
        return self

    def set_available(self, available: bool) -> "StandardCarListingBuilder":
        self._data["available"] = available
        return self

    # ── Build ──────────────────────────────────────────────────────────────────

    def build(self) -> CarListing:
        """
        Validate required fields and return the finished CarListing product.
        Resets internal state so the builder can be reused.
        """
        required = ["owner_id", "make", "model", "location", "price_per_day"]
        for field_name in required:
            if not self._data[field_name]:
                raise ValueError(f"Required field missing: {field_name}")

        listing = CarListing(**self._data)
        self._reset()   # ready for next build
        return listing


# ── Director (optional convenience) ───────────────────────────────────────────

class CarListingDirector:
    """
    Director that orchestrates common build sequences.
    The Director is optional; the builder can also be used directly.
    """

    def __init__(self, builder: CarListingBuilder):
        self._builder = builder

    def build_from_form(
        self,
        owner_id: int,
        make: str,
        model: str,
        year: int,
        mileage: int,
        location: str,
        price_per_day: float,
        description: str = "",
        available: bool = True,
    ) -> CarListing:
        """Build a complete listing from form data in one call."""
        return (
            self._builder
            .set_owner(owner_id)
            .set_make(make)
            .set_model(model)
            .set_year(year)
            .set_mileage(mileage)
            .set_location(location)
            .set_price_per_day(price_per_day)
            .set_description(description)
            .set_available(available)
            .build()
        )
