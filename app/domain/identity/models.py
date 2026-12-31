from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from app.domain.access import Organization, Role
from app.domain.shared import Aggregate


@dataclass(frozen=True, kw_only=True)
class PassengerProfile(Aggregate):
    agency: str
    passenger: str
    identity_hash: str
    last4: str
    company: str = ""
    sex: str = ""
    updated_at: datetime | None = None


@dataclass(frozen=True, kw_only=True)
class Account(Aggregate):
    username: str
    agency: str | None = None
    enabled: bool = True
    organization: Organization | None = None
    password_hash: str = ""

    @property
    def role(self) -> Role:
        return Role.ADMIN if self.organization else Role.PASSENGER


class CaseState(StrEnum):
    OPEN = "OPEN"
    WAITING = "WAITING"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"


@dataclass(frozen=True, kw_only=True)
class ServiceCase(Aggregate):
    booking: int
    owner: str
    topic: str
    subject: str
    priority: str = "NORMAL"
    state: CaseState = CaseState.OPEN
    created: datetime | None = None
    updated: datetime | None = None


@dataclass(frozen=True, kw_only=True)
class CaseEntry(Aggregate):
    case_id: int
    actor: str
    content: str
    state: CaseState
    created: datetime | None = None


@dataclass(frozen=True, kw_only=True)
class Announcement(Aggregate):
    title: str
    body: str
    audience: str
    published: bool = False
    updated_at: datetime | None = None


@dataclass(frozen=True, kw_only=True)
class MessageReceipt(Aggregate):
    account: str
    event_id: int
    seen: datetime


@dataclass(frozen=True, kw_only=True)
class TravelerSnapshot:
    booking: int
    agency: str
    passenger: str
    sex: str
    company: str
    identity_hash: str
    last4: str


@dataclass(frozen=True, kw_only=True)
class BookingTrip:
    identity_hash: str
    state: str
    departure: datetime
    destination: str
    paid: int = 0
    refundable: int = 0
    boarded: bool = False


@dataclass(frozen=True, kw_only=True)
class OrderNotice:
    id: int
    booking: int
    account: str
    code: str
    departure: datetime
    action: str
    state: str
    created: datetime
    message: str
