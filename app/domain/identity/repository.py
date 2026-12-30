from typing import Protocol

from app.domain.shared import Repository

from .models import Account, Announcement, MessageReceipt, PassengerProfile, ServiceCase


class ProfileRepository(Repository[PassengerProfile], Protocol):
    def by_agency(self, agency: str) -> list[PassengerProfile]: ...


class AccountRepository(Repository[Account], Protocol):
    def by_username(self, username: str) -> Account | None: ...


class CaseRepository(Repository[ServiceCase], Protocol):
    def by_owner(self, owner: str) -> list[ServiceCase]: ...


class AnnouncementRepository(Repository[Announcement], Protocol):
    def published_for(self, audience: str) -> list[Announcement]: ...


class ReceiptRepository(Protocol):
    def mark_read(self, receipt: MessageReceipt) -> bool: ...
    def seen_ids(self, account: str, event_ids: set[int]) -> set[int]: ...
