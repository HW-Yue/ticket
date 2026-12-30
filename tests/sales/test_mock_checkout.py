from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import create_autospec
from uuid import uuid4

from app.application.aviation.ports import FlightCatalog, FlightQuote
from app.application.sales.mock_checkout import CheckoutError, MockCheckout
from app.application.shared import MissingRecord
from app.domain.access import Actor, Organization
from app.schemas.sales.orders import Proof, QuotedBooking


class CheckoutTests(TestCase):
    def setUp(self):
        self.store = MockCheckout()
        self.buyer = Actor("guest")
        self.air = Actor("airline", Organization.AIRLINE)
        self.catalog = create_autospec(FlightCatalog, instance=True, spec_set=True)
        t = datetime.now() + timedelta(days=1)
        self.catalog.get.return_value = FlightQuote(
            2, "XY203", "上海", "北京", t, t + timedelta(hours=2), 680, 2, "v1"
        )
        self.data = QuotedBooking(
            flight=2,
            quote="v1",
            request_id=uuid4(),
            passenger="演示",
            sex="女",
            number="test0012",
        )
        self.key = self.store.reserve(self.data, self.buyer, self.catalog).id

    def test_single_payment_under_retries(self):
        self.assertEqual(
            self.store.reserve(self.data, self.buyer, self.catalog).id, self.key
        )
        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(lambda _: self.store.pay(self.key, self.buyer), range(20)))
        row = self.store.detail(self.key, self.buyer)
        self.assertEqual((row.state, row.paid, len(row.payments)), ("HELD", 136, 1))
        proof = Proof(number=self.data.number, notice=row.notice, bill=row.bill)
        with self.assertRaises(CheckoutError):
            self.store.pay(
                self.key, self.air, proof.model_copy(update={"number": "wrong"})
            )
        for _ in range(2):
            self.store.pay(self.key, self.air, proof)
        row = self.store.detail(self.key, self.buyer)
        self.assertEqual([p.amount for p in row.payments], [136, 544])
        self.assertEqual((row.state, row.paid), ("ISSUED", 680))
        self.assertTrue(row.ticket and row.invoice)

    def test_no_payment_for_another_store(self):
        for account in ["agency", "agency2"]:
            with self.assertRaises(MissingRecord):
                self.store.pay(self.key, Actor(account, Organization.AGENCY))
        self.assertEqual(self.store.detail(self.key, self.buyer).paid, 0)

    def test_changed_request(self):
        with self.assertRaises(CheckoutError):
            self.store.reserve(
                self.data.model_copy(update={"flight": 1}), self.buyer, self.catalog
            )
