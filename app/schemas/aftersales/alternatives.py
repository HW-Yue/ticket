from datetime import datetime

from pydantic import (
    BaseModel,
)

from app.schemas.sales.contracts import Offer


class ChangeOption(BaseModel):
    target: Offer
    new_amount: int
    credited: int
    pay_now: int
    refund_now: int
    due_at_pickup: int
    pickup_deadline: datetime
    waived: bool


class Options(BaseModel):
    booking: int
    current_flight: int
    previous_fare: int
    previous_paid: int
    issued: bool
    options: list[ChangeOption]
