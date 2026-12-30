from dataclasses import replace
from datetime import datetime
from unittest import TestCase
from uuid import uuid4

from app.domain.sales.models import Order
from app.domain.shared import VersionConflict
from app.repositories.sales.memory import Orders


class OrderTests(TestCase):
    def test_idempotency_scoped_by_account(self):
        repo = Orders()
        row = Order(
            id=1,
            flight=1,
            account="guest",
            request_id=uuid4(),
            amount=680,
            deadline=datetime(2030, 1, 1),
        )
        repo.save(row)
        with self.assertRaises(VersionConflict):
            repo.save(replace(row, id=2))
        repo.save(replace(row, id=2, account="agency"))
        self.assertEqual(repo.by_request("guest", row.request_id).id, 1)
