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