from datetime import datetime

from pydantic import (
    BaseModel,
    Field,
    NonNegativeInt,
    PositiveInt,
)

from app.schemas.shared import MessageState, Movement


class History(BaseModel):
    id: PositiveInt
    code: str
    departure: datetime
    amount: int
    credit: int = Field(description="改签时可结转的累计付款")


class Event(BaseModel):
    booking: PositiveInt
    actor: str
    action: str
    state: MessageState
    created: datetime


class Journey(BaseModel):
    id: PositiveInt
    agency: str
    flight: PositiveInt
    passenger: str
    last4: str | None = None
    state: MessageState
    amount: PositiveInt
    paid: NonNegativeInt
    deadline: datetime
    notice: str | None = None
    bill: str | None = None
    invoice: str | None = None
    ticket: str | None = None
    previous_id: int | None
    code: str
    departure: datetime
    origin: str
    destination: str
    arrival: datetime | None
    history: list[History]
    settled: int = Field(description="沿改签链累计的支付额，不扣除最终退款")
    readonly: bool
    guidance: str | None = None


class JourneyDetails(Journey):
    events: list[Event] | None = None
    payments: list[Movement] | None = None
