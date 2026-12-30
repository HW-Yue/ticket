from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    NonNegativeInt,
    PositiveInt,
)

from app.schemas.aviation.flights import RoutePlan


class FlightView(BaseModel):
    id: PositiveInt
    code: str
    origin: str
    destination: str
    departure: datetime
    arrival: datetime | None
    plan_id: int | None
    price: PositiveInt
    capacity: PositiveInt
    available: NonNegativeInt
    held: NonNegativeInt
    sold: NonNegativeInt
    status: Literal["OPEN", "CANCELLED"]
    boarded: bool
    has_orders: bool
    dispatched: bool
    quote: str = Field(description="预订及改签确认时回传的班次版本")
    adjustable: bool
    upcoming: bool
    cancellable: bool
    bookable: bool
    editable: bool
    deletable: bool


class Route(RoutePlan):
    id: PositiveInt


class RouteSummary(Route):
    scheduled: NonNegativeInt


class BatchResult(BaseModel):
    ids: list[PositiveInt]
    count: NonNegativeInt
