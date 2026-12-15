from datetime import date, datetime
from pathlib import Path

from errors import (
    InvalidCouponError,
    CouponExpiredError,
    CouponUsedError,
    MinimumAmountError,
    EligibilityError,
    InvalidBillError,
    CouponDataError,
)

DATA_FILE = Path(__file__).with_name("pharmacy.txt")


def load_coupons():
    """Read coupon records from pharmacy.txt."""
    coupons = []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            header = file.readline()  # Skip the heading line.

            for line_number, line in enumerate(file, start=2):
                line = line.strip()
                if not line:
                    continue

                parts = line.split("|")
                if len(parts) != 7:
                    raise CouponDataError(
                        f"Invalid record format at line {line_number} in pharmacy.txt."
                    )

                code, discount_type, value, minimum, expiry, used, audience = parts

                try:
                    coupon = {
                        "code": code.strip().upper(),
                        "discount_type": discount_type.strip().lower(),
                        "value": float(value),
                        "minimum": float(minimum),
                        "expiry": datetime.strptime(expiry.strip(), "%Y-%m-%d").date(),
                        "used": used.strip().lower() == "yes",
                        "audience": audience.strip().lower(),
                    }
                except ValueError as error:
                    raise CouponDataError(
                        f"Invalid number or date at line {line_number} in pharmacy.txt."
                    ) from error

                if coupon["discount_type"] not in ("percent", "flat"):
                    raise CouponDataError(
                        f"Invalid discount type at line {line_number} in pharmacy.txt."
                    )

                coupons.append(coupon)

        return coupons

    except FileNotFoundError as error:
        raise CouponDataError(
            "pharmacy.txt was not found. Keep it in the same folder as main.py."
        ) from error
    except OSError as error:
        raise CouponDataError(f"Could not read pharmacy.txt: {error}") from error


def save_coupons(coupons):
    """Save all coupon records, including updated one-time-use status."""
    try:
        with DATA_FILE.open("w", encoding="utf-8") as file:
            file.write("code|discount_type|value|minimum|expiry|used|audience\n")

            for coupon in coupons:
                used_status = "yes" if coupon["used"] else "no"
                file.write(
                    f'{coupon["code"]}|{coupon["discount_type"]}|'
                    f'{coupon["value"]:.2f}|{coupon["minimum"]:.2f}|'
                    f'{coupon["expiry"].isoformat()}|{used_status}|'
                    f'{coupon["audience"]}\n'
                )
    except OSError as error:
        raise CouponDataError(f"Could not save coupon data: {error}") from error


def get_available_coupons():
    """Return all coupons for displaying the offer list."""
    return load_coupons()


def apply_coupon(code, bill_amount, customer_age):
    """Validate a coupon, calculate the discount and mark it as used."""
    code = code.strip().upper()

    if not code:
        raise InvalidCouponError("Coupon code cannot be empty.")

    try:
        bill_amount = float(bill_amount)
        customer_age = int(customer_age)
    except (TypeError, ValueError) as error:
        raise InvalidBillError("Enter a valid bill amount and whole-number age.") from error

    if bill_amount <= 0:
        raise InvalidBillError("Bill amount must be greater than zero.")

    if customer_age <= 0 or customer_age > 120:
        raise InvalidBillError("Enter a valid customer age between 1 and 120.")

    coupons = load_coupons()
    coupon = next((item for item in coupons if item["code"] == code), None)

    if coupon is None:
        raise InvalidCouponError(f"Coupon '{code}' does not exist.")

    if coupon["used"]:
        raise CouponUsedError("This coupon has already been used. It is valid only once.")

    if date.today() > coupon["expiry"]:
        raise CouponExpiredError(
            f"This coupon expired on {coupon['expiry'].strftime('%d-%m-%Y')}."
        )

    if bill_amount < coupon["minimum"]:
        raise MinimumAmountError(
            f"Minimum bill amount is Rs. {coupon['minimum']:.2f}. "
            f"Your bill is Rs. {bill_amount:.2f}."
        )

    if coupon["audience"] == "senior" and customer_age < 60:
        raise EligibilityError(
            "This is a senior-citizen offer. The customer must be at least 60 years old."
        )

    if coupon["discount_type"] == "percent":
        discount = bill_amount * coupon["value"] / 100
        discount_description = f'{coupon["value"]:g}%'
    else:
        discount = coupon["value"]
        discount_description = f'Rs. {coupon["value"]:.2f}'

    # A discount must never exceed the bill amount.
    discount = min(discount, bill_amount)
    final_amount = bill_amount - discount

    # Mark as used only after all checks have passed.
    coupon["used"] = True
    save_coupons(coupons)

    return {
        "code": coupon["code"],
        "discount_description": discount_description,
        "bill_amount": bill_amount,
        "discount": discount,
        "final_amount": final_amount,
    }
