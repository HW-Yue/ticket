from datetime import datetime
from typing import Literal

from pydantic import Field, PositiveInt

from app.schemas.forms import Form

Topic = Literal["BOOKING", "PAYMENT", "CHANGE", "REFUND", "OTHER"]
Status = Literal["OPEN", "WAITING", "RESOLVED", "CLOSED"]
Priority = Literal["NORMAL", "URGENT"]
MessageState = Literal[
    "NEW",
    "HELD",
    "ISSUED",
    "BOARDED",
    "CLOSED",
    "EXPIRED",
    "REFUND_DUE",
    "REFUNDED",
    "DISRUPTED",
    "CHANGED",
]


class NewCase(Form):
    booking: PositiveInt
    topic: Topic
    subject: str = Field(min_length=2, max_length=80)
    content: str = Field(
        min_length=2, max_length=1500, description="请勿填写证件号、密码或银行信息"
    )


class Reply(Form):
    revision: PositiveInt
    content: str = Field(min_length=1, max_length=1500)


class Triage(Form):
    revision: PositiveInt
    priority: Priority


class Case(Form):
    id: PositiveInt
    booking: PositiveInt
    owner: str
    topic: Topic
    subject: str
    priority: Priority
    state: Status
    created: datetime
    updated: datetime
    revision: PositiveInt


class Entry(Form):
    id: PositiveInt
    actor: str
    content: str
    state: Status
    created: datetime


class CaseDetails(Case):
    entries: list[Entry]


class CasePage(Form):
    items: list[Case]
    total: int
    page: int
    size: int


class QueueStats(Form):
    topic: Topic
    new_count: int
    waiting_for_customer: int
    urgent_open: int
    resolved: int
    closed: int
    oldest_open: datetime | None


class Notification(Form):
    id: PositiveInt
    booking: PositiveInt
    code: str
    departure: datetime
    action: str
    state: MessageState
    created: datetime
    seen: datetime | None
    message: str


class Inbox(Form):
    items: list[Notification]
    next_before: int | None
    unread: int


class MarkRead(Form):
    booking: PositiveInt | None = Field(None, description="可限定为指定订单")
    through: PositiveInt = Field(
        description="只确认该事件编号及之前的消息，保留之后的新消息"
    )


class ReadCount(Form):
    changed: int
    unread: int
