class CouponError(Exception):
    """Base class for all coupon-related errors."""


class InvalidCouponError(CouponError):
    """Raised when the entered coupon code does not exist."""


class CouponExpiredError(CouponError):
    """Raised when a coupon has passed its expiry date."""


class CouponUsedError(CouponError):
    """Raised when a one-time coupon has already been used."""


class MinimumAmountError(CouponError):
    """Raised when the bill is below the coupon's minimum amount."""


class EligibilityError(CouponError):
    """Raised when the customer does not meet the coupon conditions."""


class InvalidBillError(CouponError):
    """Raised when the bill amount or customer age is invalid."""


class CouponDataError(CouponError):
    """Raised when the coupon data file cannot be read or saved."""
