from datetime import date, datetime
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
)

from app.schemas.shared import MessageState

Channel = Literal["guest", "agency", "agency2"]

Group = Literal["day", "channel", "kind", "route"]

Severity = Literal["ERROR", "WARNING"]


class CashFlow(BaseModel):
    group: str
    receipts: int
    refunds: int
    net: int
    movements: int
    orders: int
    zero_amount: int


class Statement(BaseModel):
    start: date
    end: date
    dimension: Group
    items: list[CashFlow]
    totals: CashFlow


class RouteMetrics(BaseModel):
    origin: str
    destination: str
    flights: int
    cancelled: int
    capacity: int
    held: int
    sold: int
    boarded: int
    departed_capacity: int
    remaining: int
    occupancy: float | None = Field(
        description="已起飞班次实际乘机人数占可售总容量的百分比"
    )
    commitment: float | None = Field(description="有效班次已锁定及已售座位占比")


class FlightAudit(BaseModel):
    flight: int
    code: str
    departure: datetime
    status: str
    capacity: int
    available: int
    held: int
    sold: int
    expected_held: int
    expected_sold: int
    assigned_seats: int
    issues: list[str]


class AuditIssue(BaseModel):
    booking: int
    flight: int
    state: MessageState
    severity: Severity
    rule: str
    message: str
    expected: int | str
    actual: int | str


class AuditSummary(BaseModel):
    as_of: datetime
    orders_checked: int
    flights_checked: int
    error_count: int
    warning_count: int
    inconsistent_flights: list[FlightAudit]
    issues: list[AuditIssue]


class SettlementLine(BaseModel):
    booking: int
    code: str
    amount: int
    state: MessageState
    previous_balance: int
    receipts: int
    refunds: int
    balance: int
    recorded_paid: int
    transfers_to: int | None


class Settlement(BaseModel):
    original: int
    current: int
    total_received: int
    total_returned: int
    net: int
    recorded_paid: int
    balanced: bool
    items: list[SettlementLine]


class ManifestRow(BaseModel):
    booking: int
    passenger: str
    last4: str
    channel: Channel
    state: MessageState
    seat: int | None
    paid: int
    due: int
    deadline: datetime


class Manifest(BaseModel):
    flight: int
    code: str
    departure: datetime
    capacity: int
    held: int
    issued: int
    boarded: int
    awaiting_boarding: int
    items: list[ManifestRow]


class RefundTask(BaseModel):
    booking: int
    code: str
    channel: Channel
    reason: MessageState
    amount: int
    since: datetime
    age_minutes: int


class RefundQueue(BaseModel):
    pending: int
    amount: int
    oldest: datetime | None
    items: list[RefundTask]
    page: int
    size: int


class ChannelMetrics(BaseModel):
    channel: Channel
    orders: int
    active: int
    issued: int
    boarded: int
    changed: int
    disrupted: int
    cancelled: int
    unpaid: int
    collected: int
    outstanding: int
    refund_due: int


class Activity(BaseModel):
    event: int
    booking: int
    actor: str
    action: str
    state: MessageState
    created: datetime
    flight: int
    code: str


class ActivityPage(BaseModel):
    items: list[Activity]
    next_before: int | None
