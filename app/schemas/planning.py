from datetime import date, datetime, time
from typing import Literal, Self

from pydantic import BaseModel, Field, PositiveInt, model_validator

from app.schemas.forms import Form

Sort = Literal["departure", "price", "arrival", "duration"]
TaskType = Literal["PAY", "PICKUP", "REFUND", "REBOOK", "BOARD"]
Urgency = Literal["OVERDUE", "TODAY", "UPCOMING", "ACTION"]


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


class Offer(BaseModel):
    flight: int
    code: str
    origin: str
    destination: str
    departure: datetime
    arrival: datetime | None
    duration_minutes: int | None
    price: int
    deposit: int
    balance: int
    available: int
    quote: str
    dispatch_known: bool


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


class Task(BaseModel):
    booking: int
    flight: int
    passenger: str
    code: str
    origin: str
    destination: str
    departure: datetime
    action: TaskType
    urgency: Urgency
    due_at: datetime | None
    opens_at: datetime | None
    amount: int
    can_handle: bool


class TaskList(BaseModel):
    generated: datetime
    items: list[Task]
    total: int
    overdue: int
    due_today: int
    by_action: dict[TaskType, int]
    page: int
    size: int


class StoreCustomer(BaseModel):
    profile_id: int
    passenger: str
    last4: str
    company: str
    trips: int
    active: int
    next_departure: datetime | None
    boarded: int
    paid: int
    refundable: int
    destinations: list[str]


class CustomerSummary(BaseModel):
    customers: list[StoreCustomer]
    total: int
    page: int
    size: int
