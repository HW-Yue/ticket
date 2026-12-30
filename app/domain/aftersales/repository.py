from typing import Protocol

from app.domain.shared import Repository

from .models import Announcement, LedgerEntry, MessageReceipt, ServiceCase


class CaseRepository(Repository[ServiceCase], Protocol):
    def by_owner(self, owner: str) -> list[ServiceCase]: ...


class LedgerRepository(Protocol):
    def append(self, entry: LedgerEntry) -> None: ...
    def by_booking(self, booking: int) -> list[LedgerEntry]: ...


class AnnouncementRepository(Repository[Announcement], Protocol):
    def published_for(self, audience: str) -> list[Announcement]: ...


class ReceiptRepository(Protocol):
    def mark_read(self, receipt: MessageReceipt) -> bool: ...
    def seen_ids(self, account: str, event_ids: set[int]) -> set[int]: ...
