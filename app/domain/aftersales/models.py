from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from app.domain.shared import Aggregate


class CaseState(StrEnum):
    OPEN = "OPEN"
    WAITING = "WAITING"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"


@dataclass(frozen=True, kw_only=True)
class ServiceCase(Aggregate):
    booking: int
    owner: str
    subject: str
    state: CaseState = CaseState.OPEN


@dataclass(frozen=True, kw_only=True)
class LedgerEntry(Aggregate):
    booking: int
    kind: str
    amount: int
    created: datetime


@dataclass(frozen=True, kw_only=True)
class Announcement(Aggregate):
    title: str
    body: str
    audience: str
    published: bool = False


@dataclass(frozen=True, kw_only=True)
class MessageReceipt(Aggregate):
    account: str
    event_id: int
    seen: datetime
