from datetime import datetime
from unittest import TestCase

from app.application.identity import customers, passengers
from app.application.shared import MissingRecord
from app.domain.access import Actor, Organization
from app.domain.identity.models import BookingTrip, TravelerSnapshot
from app.domain.identity.rules import identity_of
from app.repositories.identity.memory import Profiles
from app.schemas.identity.contracts import ProfileCreate

AGENCY = Actor("agency", Organization.AGENCY)
AGENCY2 = Actor("agency2", Organization.AGENCY)
LIN = "990000200001010012"
CHEN = "990000199805120027"
LIN_HASH = identity_of(LIN)[0]
CHEN_HASH = identity_of(CHEN)[0]


class Orders:
    def __init__(self, travelers=None, trips=None):
        self.travelers = travelers or {}
        self.trips = trips or {}

    def recent_travelers(self, agency):
        return [row for rows in self.travelers.values() for row in rows]

    def traveler_from_order(self, key):
        for rows in self.travelers.values():
            for row in rows:
                if row.booking == key:
                    return row
        return None

    def store_trips(self, agency):
        return list(self.trips.get(agency, []))


def snapshot(booking, agency, passenger, identity_hash, last4, sex="女", company=""):
    return TravelerSnapshot(
        booking=booking,
        agency=agency,
        passenger=passenger,
        sex=sex,
        company=company,
        identity_hash=identity_hash,
        last4=last4,
    )


def trip(
    identity_hash, state, departure, destination, paid=0, refundable=0, boarded=False
):
    return BookingTrip(
        identity_hash=identity_hash,
        state=state,
        departure=departure,
        destination=destination,
        paid=paid,
        refundable=refundable,
        boarded=boarded,
    )


class CustomerTests(TestCase):
    def setUp(self):
        self.repo = Profiles()
        self.orders = Orders(
            travelers={
                "agency": [
                    snapshot(8, "agency", "林晓", LIN_HASH, "0012", company="示例公司"),
                    snapshot(5, "agency", "林晓", LIN_HASH, "0012", company="示例公司"),
                    snapshot(
                        9, "agency2", "沈晴", CHEN_HASH, "0027", company="海岸科技"
                    ),
                ]
            }
        )

    def test_recent_dedupes_and_scopes_store(self):
        rows = passengers.recent(AGENCY, self.orders)
        self.assertEqual(
            [(row.id, row.passenger, row.last4) for row in rows],
            [(8, "林晓", "0012")],
        )
        other = passengers.recent(AGENCY2, self.orders)
        self.assertEqual(
            [(row.id, row.passenger, row.last4) for row in other],
            [(9, "沈晴", "0027")],
        )

    def test_from_order_imports_once_and_checks_owner(self):
        first = passengers.from_order(8, AGENCY, self.repo, self.orders)
        second = passengers.from_order(8, AGENCY, self.repo, self.orders)
        self.assertEqual(first.id, second.id)
        profile = passengers.detail(first.id, AGENCY, self.repo)
        self.assertEqual(
            (profile.passenger, profile.last4, profile.company),
            ("林晓", "0012", "示例公司"),
        )
        with self.assertRaises(MissingRecord):
            passengers.from_order(8, AGENCY2, self.repo, self.orders)
        with self.assertRaises(MissingRecord):
            passengers.from_order(404, AGENCY, self.repo, self.orders)

    def test_summary_aggregates_trips_and_pages(self):
        passengers.create(
            ProfileCreate(passenger="林晓", sex="女", company="示例公司", number=LIN),
            AGENCY,
            self.repo,
        )
        passengers.create(
            ProfileCreate(passenger="陈远", sex="男", company="青松设计", number=CHEN),
            AGENCY,
            self.repo,
        )
        self.orders.trips = {
            "agency": [
                trip(LIN_HASH, "HELD", datetime(2030, 2, 1), "北京", paid=136),
                trip(
                    LIN_HASH,
                    "BOARDED",
                    datetime(2030, 1, 1),
                    "上海",
                    paid=680,
                    boarded=True,
                ),
                trip(
                    CHEN_HASH,
                    "ISSUED",
                    datetime(2030, 1, 15),
                    "广州",
                    paid=800,
                    refundable=50,
                ),
            ],
            "agency2": [
                trip(CHEN_HASH, "NEW", datetime(2030, 3, 1), "深圳", paid=1),
            ],
        }
        result = customers.summary(AGENCY, "", 1, 20, self.repo, self.orders)
        self.assertEqual(result.total, 2)
        self.assertEqual([row.passenger for row in result.customers], ["陈远", "林晓"])
        lin = result.customers[1]
        self.assertEqual((lin.trips, lin.active, lin.boarded), (2, 1, 1))
        self.assertEqual(lin.next_departure, datetime(2030, 2, 1))
        self.assertEqual((lin.paid, lin.refundable), (816, 0))
        self.assertEqual(lin.destinations, ["上海", "北京"])
        chen = result.customers[0]
        self.assertEqual(
            (chen.trips, chen.active, chen.paid, chen.refundable), (1, 1, 800, 50)
        )
        self.assertEqual(chen.destinations, ["广州"])
        filtered = customers.summary(AGENCY, "青松", 1, 20, self.repo, self.orders)
        self.assertEqual(
            (filtered.total, [row.passenger for row in filtered.customers]),
            (1, ["陈远"]),
        )
        page_one = customers.summary(AGENCY, "", 1, 1, self.repo, self.orders)
        page_two = customers.summary(AGENCY, "", 2, 1, self.repo, self.orders)
        self.assertEqual(
            (page_one.total, [row.passenger for row in page_one.customers]),
            (2, ["陈远"]),
        )
        self.assertEqual([row.passenger for row in page_two.customers], ["林晓"])
