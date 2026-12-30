"""三端共享的输出字段白名单。未返回的只读字段保持缺省。"""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, NonNegativeInt, PositiveInt

from app.schemas.announcements import Announcement
from app.schemas.flights import RoutePlan
from app.schemas.support import MessageState


class Session(BaseModel):
    account: str
    role: str
    token: str = Field(description="仅用于当前教学会话的 Bearer 令牌")


class Logout(BaseModel):
    ok: bool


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


class Movement(BaseModel):
    id: PositiveInt
    booking: PositiveInt
    kind: str
    amount: int = Field(description="正数为收款，负数为退款，零表示无差额")
    created: datetime


class LedgerRow(Movement):
    agency: str
    passenger: str
    code: str


class LedgerPage(BaseModel):
    total: int
    income: int
    outflow: int
    net: int
    items: list[LedgerRow]
    page: PositiveInt
    size: PositiveInt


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


class RecentTraveler(BaseModel):
    id: PositiveInt
    passenger: str
    sex: str
    company: str
    last4: str


class Profile(RecentTraveler):
    updated_at: datetime


class News(Announcement):
    id: PositiveInt
    updated_at: datetime


class Route(RoutePlan):
    id: PositiveInt


class RouteSummary(Route):
    scheduled: NonNegativeInt


class BatchResult(BaseModel):
    ids: list[PositiveInt]
    count: NonNegativeInt


class Snapshot(BaseModel):
    report_date: date
    flight: PositiveInt
    capacity: int
    held: int
    sold: int
    boarded: int
    status: str
    departed: bool
    origin: str
    destination: str
    code: str
    departure: datetime
