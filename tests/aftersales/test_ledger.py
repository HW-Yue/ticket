from datetime import datetime
from unittest import TestCase

from app.domain.aftersales.models import LedgerEntry
from app.domain.shared import VersionConflict
from app.repositories.aftersales.memory import Ledger


class LedgerTests(TestCase):
    def test_duplicate_entry(self):
        repo = Ledger()
        row = LedgerEntry(
            id=1, booking=3, kind="退款", amount=-160, created=datetime(2030, 1, 1)
        )
        repo.append(row)
        with self.assertRaises(VersionConflict):
            repo.append(row)
        self.assertEqual(sum(r.amount for r in repo.by_booking(3)), -160)
