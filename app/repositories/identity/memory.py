from dataclasses import replace

from app.domain.identity.models import (
    Account,
    Announcement,
    BookingTrip,
    CaseEntry,
    MessageReceipt,
    OrderNotice,
    PassengerProfile,
    ServiceCase,
    TravelerSnapshot,
)
from app.repositories.memory import MemoryRepository


def _next_id(rows) -> int:
    return max((row.id for row in rows), default=0) + 1


class Profiles(MemoryRepository[PassengerProfile]):
    def by_agency(self, agency: str) -> list[PassengerProfile]:
        return [row for row in self.all() if row.agency == agency]

    def by_identity(self, agency: str, identity_hash: str) -> PassengerProfile | None:
        return next(
            (
                row
                for row in self.all()
                if row.agency == agency and row.identity_hash == identity_hash
            ),
            None,
        )

    def save(self, entity: PassengerProfile) -> PassengerProfile:
        if entity.id != 0:
            return super().save(entity)
        with self._lock:
            return super().save(replace(entity, id=_next_id(self._rows.values())))


class Accounts(MemoryRepository[Account]):
    def by_username(self, username: str) -> Account | None:
        return next((row for row in self.all() if row.username == username), None)

    def save(self, entity: Account) -> Account:
        if entity.id != 0:
            return super().save(entity)
        with self._lock:
            return super().save(replace(entity, id=_next_id(self._rows.values())))


class Cases(MemoryRepository[ServiceCase]):
    def by_owner(self, owner: str) -> list[ServiceCase]:
        return [row for row in self.all() if row.owner == owner]

    def save(self, entity: ServiceCase) -> ServiceCase:
        if entity.id != 0:
            return super().save(entity)
        with self._lock:
            return super().save(replace(entity, id=_next_id(self._rows.values())))


class Entries(MemoryRepository[CaseEntry]):
    def by_case(self, case_id: int) -> list[CaseEntry]:
        rows = [row for row in self.all() if row.case_id == case_id]
        return sorted(rows, key=lambda row: row.id)

    def save(self, entity: CaseEntry) -> CaseEntry:
        if entity.id != 0:
            return super().save(entity)
        with self._lock:
            return super().save(replace(entity, id=_next_id(self._rows.values())))


class Announcements(MemoryRepository[Announcement]):
    def published_for(self, audience: str) -> list[Announcement]:
        return [
            row
            for row in self.all()
            if row.published and row.audience in ("all", audience)
        ]

    def save(self, entity: Announcement) -> Announcement:
        if entity.id != 0:
            return super().save(entity)
        with self._lock:
            return super().save(replace(entity, id=_next_id(self._rows.values())))


class Receipts(MemoryRepository[MessageReceipt]):
    def mark_read(self, receipt: MessageReceipt) -> bool:
        with self._lock:
            for row in self._rows.values():
                if row.account == receipt.account and row.event_id == receipt.event_id:
                    return False
            saved = replace(receipt, id=_next_id(self._rows.values()))
            super().save(saved)
            return True

    def seen_ids(self, account: str, event_ids: set[int]) -> set[int]:
        return {
            row.event_id
            for row in self.all()
            if row.account == account and row.event_id in event_ids
        }

    def seen_receipts(self, account: str) -> dict[int, MessageReceipt]:
        return {row.event_id: row for row in self.all() if row.account == account}


class OrderSnapshots:
    """销售与售后域尚未提供订单读模型时的空适配器。"""

    def recent_travelers(self, agency: str) -> list[TravelerSnapshot]:
        return []

    def traveler_from_order(self, key: int) -> TravelerSnapshot | None:
        return None

    def store_trips(self, agency: str) -> list[BookingTrip]:
        return []

    def booking_account(self, booking: int) -> str | None:
        return None

    def notices(self) -> list[OrderNotice]:
        return []
