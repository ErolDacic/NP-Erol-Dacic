"""Pure booking rules; no persistence, arbitrary code execution or user data storage."""

from dataclasses import dataclass
from decimal import Decimal

from .models import ReservationRequest, RoomType

# Fixed demo rates expressed exactly as Decimal to avoid float rounding.
ROOM_RATES: dict[RoomType, Decimal] = {
    "standard": Decimal("75.00"),
    "deluxe": Decimal("110.00"),
    "suite": Decimal("160.00"),
}
ROOM_CAPACITY: dict[RoomType, int] = {"standard": 2, "deluxe": 3, "suite": 4}
EXTRA_GUEST_FEE = Decimal("15.00")
MAX_NIGHTS = 30


class BookingValidationError(ValueError):
    """A safe, user-facing business validation failure."""


@dataclass(frozen=True)
class BookingRulesResult:
    nights: int
    nightly_rate_eur: Decimal
    extra_guest_fee_per_night_eur: Decimal
    total_eur: Decimal


def evaluate_reservation(request: ReservationRequest) -> BookingRulesResult:
    """Validate stay rules, then calculate a deterministic final price."""
    nights = (request.check_out - request.check_in).days
    if nights <= 0:
        raise BookingValidationError("check_out must be after check_in")
    if nights > MAX_NIGHTS:
        raise BookingValidationError(f"Stay must not exceed {MAX_NIGHTS} nights")
    if request.guests > ROOM_CAPACITY[request.room_type]:
        raise BookingValidationError("Too many guests for the selected room")

    rate = ROOM_RATES[request.room_type]
    fee = EXTRA_GUEST_FEE if request.guests > 2 else Decimal("0.00")
    total = (rate + fee) * nights
    return BookingRulesResult(
        nights=nights,
        nightly_rate_eur=rate,
        extra_guest_fee_per_night_eur=fee,
        total_eur=total,
    )
