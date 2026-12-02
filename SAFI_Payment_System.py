"""
SAFI Transport Company - Payment Processing System
CSC2105 Object Oriented Programming Project
Python 3.x

Academic simulation only: no real mobile-money or bank-card transactions occur.
"""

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


class Booking:
    """Represents one passenger's transport booking and its payment balance."""

    VALID_STATUSES = {"UNPAID", "PARTIALLY_PAID", "PAID"}

    def __init__(self, booking_id, passenger, route, travel_date, fare):
        if not isinstance(passenger, Passenger):
            raise TypeError("A booking must belong to a Passenger.")
        if not str(route).strip():
            raise ValueError("Route cannot be empty.")
        if not str(travel_date).strip():
            raise ValueError("Travel date cannot be empty.")

        self.__booking_id = str(booking_id)
        self.__passenger = passenger
        self.__route = str(route).strip()
        self.__travel_date = str(travel_date).strip()
        self.__fare = money(fare)
        if self.__fare <= 0:
            raise ValueError("Booking fare must be greater than zero.")

        self.__amount_paid = Decimal("0.00")
        self.__status = "UNPAID"

    @property
    def booking_id(self):
        return self.__booking_id

    @property
    def passenger(self):
        return self.__passenger

    @property
    def route(self):
        return self.__route

    @property
    def travel_date(self):
        return self.__travel_date

    @property
    def fare(self):
        return self.__fare

    @property
    def amount_paid(self):
        return self.__amount_paid

    @property
    def balance(self):
        return self.__fare - self.__amount_paid

    @property
    def status(self):
        return self.__status

    def record_payment(self, amount):
        """Update the booking only after a payment method succeeds."""
        amount = money(amount)
        if amount <= 0:
            raise ValueError("Payment must be greater than zero.")
        if amount > self.balance:
            raise ValueError("Payment exceeds the outstanding booking balance.")

        self.__amount_paid += amount
        if self.__amount_paid == self.__fare:
            self.__status = "PAID"
        else:
            self.__status = "PARTIALLY_PAID"


class PaymentMethod(ABC):
    """Abstract parent class defining the common payment interface."""

    @abstractmethod
    def process_payment(self, amount, payer_reference):
        """Return True when the simulated payment is successful."""
        pass

    @abstractmethod
    def method_name(self):
        pass


class MobileMoneyPayment(PaymentMethod):
    """Simulates an MTN MoMo or Airtel Money payment."""

    def __init__(self, network):
        if network not in {"MTN", "AIRTEL"}:
            raise ValueError("Network must be MTN or AIRTEL.")
        self.__network = network

    def method_name(self):
        return f"{self.__network} Mobile Money"

    def process_payment(self, amount, payer_reference):
        # Basic academic validation; no real mobile-money API is called.
        return str(payer_reference).strip().isdigit() and len(str(payer_reference).strip()) >= 9


class CashPayment(PaymentMethod):
    """Records a cash payment received by an authorised SAFI staff member."""

    def method_name(self):
        return "Cash"

    def process_payment(self, amount, payer_reference):
        return str(payer_reference).strip() != ""  # staff/cash receipt reference


class CardPayment(PaymentMethod):
    """Simulates a bank-card payment without storing card details."""

    def method_name(self):
        return "Bank Card"

    def process_payment(self, amount, payer_reference):
        # Use a simulated authorisation reference, never a real card number.
        return str(payer_reference).strip().upper().startswith("CARD-")


class Payment:
    """A record of one payment attempt."""

    def __init__(self, booking, amount, payment_method):
        self.__payment_id = "PAY-" + uuid4().hex[:8].upper()
        self.__booking = booking
        self.__amount = money(amount)
        self.__payment_method = payment_method
        self.__status = "PENDING"
        self.__timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @property
    def payment_id(self):
        return self.__payment_id

    @property
    def booking(self):
        return self.__booking

    @property
    def amount(self):
        return self.__amount

    @property
    def payment_method(self):
        return self.__payment_method

    @property
    def status(self):
        return self.__status

    @property
    def timestamp(self):
        return self.__timestamp

    def set_status(self, status):
        if status not in {"PENDING", "SUCCESSFUL", "FAILED"}:
            raise ValueError("Invalid payment status.")
        self.__status = status

    def receipt(self):
        return (
            "\n========== SAFI TRANSPORT RECEIPT ==========\n"
            f"Payment ID : {self.payment_id}\n"
            f"Booking ID : {self.booking.booking_id}\n"
            f"Passenger  : {self.booking.passenger.full_name}\n"
            f"Route      : {self.booking.route}\n"
            f"Travel date: {self.booking.travel_date}\n"
            f"Amount     : UGX {self.amount:,.2f}\n"
            f"Method     : {self.payment_method.method_name()}\n"
            f"Status     : {self.status}\n"
            f"Date/time  : {self.timestamp}\n"
            f"Balance    : UGX {self.booking.balance:,.2f}\n"
            "============================================"
        )


class PaymentProcessor:
    """Coordinates payment attempts and stores transaction records."""

    def __init__(self):
        self.__transactions = []

    @property
    def transactions(self):
        # Return a copy so outside code cannot directly alter the transaction list.
        return tuple(self.__transactions)

    def make_payment(self, booking, amount, payment_method, payer_reference):
        if not isinstance(booking, Booking):
            raise TypeError("A valid Booking is required.")
        if not isinstance(payment_method, PaymentMethod):
            raise TypeError("A valid PaymentMethod is required.")

        amount = money(amount)
        if amount <= 0:
            raise ValueError("Payment must be greater than zero.")
        if amount > booking.balance:
            raise ValueError("Overpayment rejected: amount exceeds booking balance.")

        payment = Payment(booking, amount, payment_method)

        # POLYMORPHISM: the same call works with Cash, Mobile Money or Card.
        successful = payment_method.process_payment(amount, payer_reference)

        if successful:
            booking.record_payment(amount)
            payment.set_status("SUCCESSFUL")
        else:
            payment.set_status("FAILED")

        self.__transactions.append(payment)
        return payment

    def print_transaction_history(self):
        if not self.__transactions:
            print("No transactions have been recorded.")
            return

        print("\nSAFI TRANSACTION HISTORY")
        for transaction in self.__transactions:
            print(
                f"{transaction.payment_id} | "
                f"{transaction.booking.booking_id} | "
                f"UGX {transaction.amount:,.2f} | "
                f"{transaction.payment_method.method_name()} | "
                f"{transaction.status}"
            )


def demonstration():
    """Run a short example demonstrating the main system features."""
    print("SAFI TRANSPORT PAYMENT PROCESSING SYSTEM")

    passenger = Passenger("P001", "Arnold Mulembeke", "0772000000")
    booking = Booking("B001", passenger, "Kampala - Mukono", "2026-12-10", 15000)

    processor = PaymentProcessor()

    # First instalment using Mobile Money.
    payment_one = processor.make_payment(
        booking, 5000, MobileMoneyPayment("MTN"), "0772000000"
    )
    print(payment_one.receipt())

    # Remaining balance using cash.
    payment_two = processor.make_payment(
        booking, 10000, CashPayment(), "CASH-001"
    )
    print(payment_two.receipt())

    print(f"\nFinal booking status: {booking.status}")
    processor.print_transaction_history()


if __name__ == "__main__":
    demonstration()
