from typing import Protocol

from app.domain.shared import Repository

from .models import Account, Announcement, MessageReceipt, PassengerProfile, ServiceCase


class ProfileRepository(Repository[PassengerProfile], Protocol):
    def by_agency(self, agency: str) -> list[PassengerProfile]: ...

    def by_identity(self, agency: str, identity_hash: str) -> PassengerProfile | None:
        """同一门店内相同证件摘要至多一份档案。"""
        ...

    def save(self, entity: PassengerProfile) -> PassengerProfile:
        """id 为 0 的新档案由仓储分配编号。"""
        ...


class AccountRepository(Repository[Account], Protocol):
    def by_username(self, username: str) -> Account | None: ...


class CaseRepository(Repository[ServiceCase], Protocol):
    def by_owner(self, owner: str) -> list[ServiceCase]: ...


class AnnouncementRepository(Repository[Announcement], Protocol):
    def published_for(self, audience: str) -> list[Announcement]: ...


class ReceiptRepository(Protocol):
    def mark_read(self, receipt: MessageReceipt) -> bool: ...
    def seen_ids(self, account: str, event_ids: set[int]) -> set[int]: ...
