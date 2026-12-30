from dataclasses import dataclass
from enum import StrEnum

from app.domain.shared import Aggregate


class Role(StrEnum):
    PASSENGER = "旅客"
    ADMIN = "管理员"


class Organization(StrEnum):
    AGENCY = "旅行社"
    AIRLINE = "航空公司"


@dataclass(frozen=True)
class Actor:
    account: str
    organization: Organization | None = None

    @property
    def role(self) -> Role:
        return Role.ADMIN if self.organization else Role.PASSENGER


@dataclass(frozen=True, kw_only=True)
class PassengerProfile(Aggregate):
    agency: str
    passenger: str
    identity_hash: str
    last4: str
    company: str = ""
    sex: str = ""


@dataclass(frozen=True, kw_only=True)
class Account(Aggregate):
    username: str
    agency: str | None = None
    enabled: bool = True
    organization: Organization | None = None

    @property
    def role(self) -> Role:
        return Role.ADMIN if self.organization else Role.PASSENGER
