from dataclasses import dataclass
from datetime import datetime

from app.domain.shared import Aggregate


@dataclass(frozen=True, kw_only=True)
class LedgerEntry(Aggregate):
    booking: int
    kind: str
    amount: int
    created: datetime
