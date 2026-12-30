from typing import Protocol

from .models import LedgerEntry


class LedgerRepository(Protocol):
    def append(self, entry: LedgerEntry) -> None: ...
    def by_booking(self, booking: int) -> list[LedgerEntry]: ...
