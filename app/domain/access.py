from dataclasses import dataclass
from enum import StrEnum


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
