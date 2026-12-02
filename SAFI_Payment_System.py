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