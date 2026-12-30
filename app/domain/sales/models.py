from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from app.domain.shared import Aggregate


class OrderState(StrEnum):
    NEW = "NEW"
    HELD = "HELD"
    ISSUED = "ISSUED"
    BOARDED = "BOARDED"
    CLOSED = "CLOSED"
    EXPIRED = "EXPIRED"
    REFUND_DUE = "REFUND_DUE"
    REFUNDED = "REFUNDED"
    DISRUPTED = "DISRUPTED"
    CHANGED = "CHANGED"


@dataclass(frozen=True, kw_only=True)
class Order(Aggregate):
    flight: int
    account: str
    request_id: UUID
    amount: int
    deadline: datetime
    paid: int = 0
    state: OrderState = OrderState.NEW
    previous_id: int | None = None

    def __post_init__(self):
        if self.amount <= 0 or not 0 <= self.paid <= self.amount:
            raise ValueError("订单实付金额越界")


@dataclass(frozen=True, kw_only=True)
class Ticket(Aggregate):
    booking: int
    number: str
    invoice: str
    issued_at: datetime
    valid: bool = True


@dataclass(frozen=True, kw_only=True)
class SeatChoice(Aggregate):
    booking: int
    flight: int
    position_no: int


@dataclass(frozen=True, kw_only=True)
class OrderEvent(Aggregate):
    booking: int
    actor: str
    action: str
    state: OrderState
    created: datetime
