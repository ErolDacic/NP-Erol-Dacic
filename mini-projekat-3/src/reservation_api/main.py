"""Two-endpoint FastAPI application for booking validation and quotes."""

from fastapi import FastAPI, HTTPException

from .models import ReservationQuote, ReservationRequest, ReservationValidation
from .service import BookingRulesResult, BookingValidationError, evaluate_reservation

app = FastAPI(
    title="Mini projekat 3 — Tested Reservation API",
    version="1.0.0",
    description="Demo API; it validates and quotes reservations but does not make bookings.",
)


def _evaluate_or_422(request: ReservationRequest) -> BookingRulesResult:
    """Convert known, controlled business errors into HTTP 422 responses."""
    try:
        return evaluate_reservation(request)
    except BookingValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/reservations/validate", response_model=ReservationValidation)
def validate_reservation(request: ReservationRequest) -> ReservationValidation:
    """Check requested dates, occupancy and room capacity."""
    result = _evaluate_or_422(request)
    return ReservationValidation(
        valid=True,
        nights=result.nights,
        room_type=request.room_type,
        guests=request.guests,
    )


@app.post("/reservations/quote", response_model=ReservationQuote)
def quote_reservation(request: ReservationRequest) -> ReservationQuote:
    """Return an exact EUR quote without storing any booking or personal data."""
    result = _evaluate_or_422(request)
    return ReservationQuote(
        valid=True,
        nights=result.nights,
        room_type=request.room_type,
        guests=request.guests,
        nightly_rate_eur=result.nightly_rate_eur,
        extra_guest_fee_per_night_eur=result.extra_guest_fee_per_night_eur,
        total_eur=result.total_eur,
    )
