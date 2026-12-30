from app.domain.aftersales.models import LedgerEntry
from app.domain.shared import VersionConflict
from app.repositories.memory import MemoryRepository


class Ledger:
    def __init__(self):
        self._entries = MemoryRepository[LedgerEntry]()

    def append(self, entry: LedgerEntry) -> None:
        if entry.revision:
            raise VersionConflict(entry.id)
        self._entries.save(entry)

    def by_booking(self, booking: int) -> list[LedgerEntry]:
        return [entry for entry in self._entries.all() if entry.booking == booking]
