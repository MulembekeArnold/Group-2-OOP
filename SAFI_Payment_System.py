from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal, InvalidOperation
from uuid import uuid4


def money(value):
    """Convert a value to Decimal and reject invalid monetary values."""
    try:
        amount = Decimal(str(value)).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        raise ValueError("Enter a valid monetary amount.")
    if amount < 0:
        raise ValueError("Amount cannot be negative.")
    return amount


class Passenger:
    """Stores passenger information."""

    def __init__(self, passenger_id, full_name, phone_number):
        if not str(full_name).strip():
            raise ValueError("Passenger name cannot be empty.")
        if not str(phone_number).strip():
            raise ValueError("Passenger phone number cannot be empty.")

        self.__passenger_id = str(passenger_id)
        self.__full_name = str(full_name).strip()
        self.__phone_number = str(phone_number).strip()

    @property
    def passenger_id(self):
        return self.__passenger_id

    @property
    def full_name(self):
        return self.__full_name

    @property
    def phone_number(self):
        return self.__phone_number

    def __str__(self):
        return f"{self.full_name} ({self.passenger_id})"