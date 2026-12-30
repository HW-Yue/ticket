from datetime import date, datetime, time
from typing import Literal, Self

from pydantic import (
    BaseModel,
    Field,
    PositiveInt,
    model_validator,
)

from app.schemas.aviation.contracts import DispatchInfo
from app.schemas.sales.contracts import Offer
from app.schemas.shared import Form


class Transfer(Form):
    first: DispatchInfo
    second: DispatchInfo
    via: str
    wait_minutes: int
    travel_minutes: int
    total_price: int
    available: int


Sort = Literal["departure", "price", "arrival", "duration"]


class JourneySearch(Form):
    origin: str = Field(min_length=1, max_length=30)
    destination: str = Field(min_length=1, max_length=30)
    start: date
    end: date
    earliest: time | None = None
    latest: time | None = None
    max_price: PositiveInt | None = None
    seats: int = Field(1, ge=1, le=1000)
    sort: Sort = "departure"
    page: int = Field(1, ge=1, le=10000)
    size: int = Field(20, ge=1, le=100)

    @model_validator(mode="after")
    def validate_search(self) -> Self:
        if self.origin == self.destination:
            raise ValueError("起降城市不能相同")
        if not 0 <= (self.end - self.start).days <= 30 or self.end == date.max:
            raise ValueError("查询须在连续 31 天以内")
        for value in (self.earliest, self.latest):
            if value and value.tzinfo is not None:
                raise ValueError("请按北京时间输入时刻，不带时区")
        return self


class OfferPage(BaseModel):
    items: list[Offer]
    total: int
    page: int
    size: int
    cheapest: int | None
    earliest: datetime | None


class FareDay(BaseModel):
    day: date
    scheduled: int
    matching: int
    seats: int
    lowest: int | None
    highest: int | None
    recommended: Offer | None


class FareCalendar(BaseModel):
    origin: str
    destination: str
    days: list[FareDay]
    best_days: list[date]
