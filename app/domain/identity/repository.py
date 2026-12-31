from typing import Protocol

from app.domain.shared import Repository

from .models import (
    Account,
    Announcement,
    CaseEntry,
    MessageReceipt,
    PassengerProfile,
    ServiceCase,
)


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

    def save(self, entity: Account) -> Account:
        """id 为 0 的新账号由仓储分配编号。"""
        ...


class CaseRepository(Repository[ServiceCase], Protocol):
    def by_owner(self, owner: str) -> list[ServiceCase]: ...

    def all(self) -> tuple[ServiceCase, ...]: ...

    def save(self, entity: ServiceCase) -> ServiceCase:
        """id 为 0 的新工单由仓储分配编号。"""
        ...


class CaseEntryRepository(Protocol):
    def by_case(self, case_id: int) -> list[CaseEntry]: ...

    def save(self, entity: CaseEntry) -> CaseEntry:
        """id 为 0 的新记录由仓储分配编号。"""
        ...


class AnnouncementRepository(Repository[Announcement], Protocol):
    def published_for(self, audience: str) -> list[Announcement]: ...

    def all(self) -> tuple[Announcement, ...]: ...

    def save(self, entity: Announcement) -> Announcement:
        """id 为 0 的新公告由仓储分配编号。"""
        ...


class ReceiptRepository(Protocol):
    def mark_read(self, receipt: MessageReceipt) -> bool: ...

    def seen_ids(self, account: str, event_ids: set[int]) -> set[int]: ...

    def seen_receipts(self, account: str) -> dict[int, MessageReceipt]: ...
