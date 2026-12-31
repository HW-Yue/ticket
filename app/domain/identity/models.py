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
    subject: str
    state: CaseState = CaseState.OPEN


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
