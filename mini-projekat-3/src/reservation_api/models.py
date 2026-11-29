"""Validated request and response models for the reservation API."""

from datetime import date
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt

RoomType = Literal["standard", "deluxe", "suite"]
GuestCount = Annotated[StrictInt, Field(ge=1, le=4)]


class ReservationRequest(BaseModel):
    """Requested stay. Extra keys are rejected instead of silently ignored."""

    model_config = ConfigDict(extra="forbid")

    check_in: date
    check_out: date
    guests: GuestCount
    room_type: RoomType


class ReservationValidation(BaseModel):
    valid: bool
    nights: int
    room_type: RoomType
    guests: int


class ReservationQuote(ReservationValidation):
    nightly_rate_eur: Decimal
    extra_guest_fee_per_night_eur: Decimal
    total_eur: Decimal
    currency: Literal["EUR"] = "EUR"
