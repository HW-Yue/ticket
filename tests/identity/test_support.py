from datetime import datetime, timedelta
from unittest import TestCase

from app.application.identity import support as use_cases
from app.application.shared import MissingRecord
from app.domain.access import Actor, Organization
from app.domain.identity.models import OrderNotice
from app.domain.shared import VersionConflict
from app.repositories.identity.memory import Cases, Entries, Receipts
from app.schemas.identity.support import MarkRead, NewCase, Reply, Triage

AIRLINE = Actor("airline", Organization.AIRLINE)
AGENCY = Actor("agency", Organization.AGENCY)
AGENCY2 = Actor("agency2", Organization.AGENCY)
GUEST = Actor("guest")
BASE = datetime(2030, 1, 1, 9, 0)


class Feed:
    def __init__(self, notices):
        self._notices = notices

    def notices(self):
        return list(self._notices)


class Orders:
    def __init__(self, owners):
        self.owners = owners

    def booking_account(self, booking):
        return self.owners.get(booking)


def notice(key, booking, account, state="HELD"):
    return OrderNotice(
        id=key,
        booking=booking,
        account=account,
        code=f"XY{key:03d}",
        departure=BASE + timedelta(days=key),
        action="支付定金",
        state=state,
        created=BASE + timedelta(hours=key),
        message=f"消息{key}",
    )


class MessageTests(TestCase):
    def setUp(self):
        self.feed = Feed(
            [
                notice(1, 10, "guest"),
                notice(2, 10, "guest", state="ISSUED"),
                notice(3, 20, "agency"),
                notice(4, 21, "agency2"),
            ]
        )
        self.receipts = Receipts()

    def test_visibility_and_pagination(self):
        self.assertEqual(
            [
                n.id
                for n in use_cases.messages(
                    GUEST, None, None, 20, False, None, self.feed, self.receipts
                ).items
            ],
            [2, 1],
        )
        self.assertEqual(
            [
                n.id
                for n in use_cases.messages(
                    AGENCY2, None, None, 20, False, None, self.feed, self.receipts
                ).items
            ],
            [4],
        )
        self.assertEqual(
            [
                n.id
                for n in use_cases.messages(
                    AGENCY, None, None, 20, False, None, self.feed, self.receipts
                ).items
            ],
            [3, 2, 1],
        )
        page = use_cases.messages(
            GUEST, None, None, 1, False, None, self.feed, self.receipts
        )
        self.assertEqual([n.id for n in page.items], [2])
        self.assertEqual((page.next_before, page.unread), (2, 2))
        older = use_cases.messages(
            GUEST, None, page.next_before, 1, False, None, self.feed, self.receipts
        )
        self.assertEqual([n.id for n in older.items], [1])
        self.assertIsNone(older.next_before)
        filtered = use_cases.messages(
            GUEST, 10, None, 20, False, "ISSUED", self.feed, self.receipts
        )
        self.assertEqual([n.id for n in filtered.items], [2])

    def test_read_is_isolated_per_account(self):
        result = use_cases.read_one(GUEST, 1, self.feed, self.receipts)
        self.assertEqual((result.changed, result.unread), (1, 1))
        again = use_cases.read_one(GUEST, 1, self.feed, self.receipts)
        self.assertEqual((again.changed, again.unread), (0, 1))
        agency_view = use_cases.messages(
            AGENCY, None, None, 20, False, None, self.feed, self.receipts
        )
        self.assertEqual(agency_view.unread, 3)
        self.assertEqual(
            use_cases.read_through(
                GUEST, MarkRead(through=2), self.feed, self.receipts
            ).changed,
            1,
        )
        inbox = use_cases.messages(
            GUEST, None, None, 20, True, None, self.feed, self.receipts
        )
        self.assertEqual((inbox.items, inbox.unread), ([], 0))
        with self.assertRaises(MissingRecord):
            use_cases.read_one(AGENCY2, 1, self.feed, self.receipts)


class CaseTests(TestCase):
    def setUp(self):
        self.cases = Cases()
        self.entries = Entries()
        self.orders = Orders({10: "guest", 20: "agency", 21: "agency2"})

    def open_case(self, user=GUEST, booking=10, topic="BOOKING", subject="咨询订单"):
        return use_cases.create(
            user,
            NewCase(booking=booking, topic=topic, subject=subject, content="请问状态"),
            self.cases,
            self.entries,
            self.orders,
        )

    def test_create_checks_booking_owner_and_visibility(self):
        created = self.open_case()
        self.assertEqual(
            (created.state, created.revision, len(created.entries)), ("OPEN", 1, 1)
        )
        with self.assertRaises(MissingRecord):
            self.open_case(AGENCY, booking=10)
        with self.assertRaises(MissingRecord):
            self.open_case(AGENCY, booking=21)
        with self.assertRaises(MissingRecord):
            self.open_case(GUEST, booking=999)
        with self.assertRaises(MissingRecord):
            use_cases.detail(AGENCY, created.id, self.cases, self.entries)
        self.assertEqual(
            use_cases.detail(AIRLINE, created.id, self.cases, self.entries).id,
            created.id,
        )
        self.assertEqual(
            use_cases.detail(GUEST, created.id, self.cases, self.entries)
            .entries[0]
            .content,
            "请问状态",
        )

    def test_reply_flow_and_stale_revision(self):
        case = self.open_case()
        replied = use_cases.reply(
            AIRLINE,
            case.id,
            Reply(revision=1, content="已核实"),
            self.cases,
            self.entries,
        )
        self.assertEqual(
            (replied.state, replied.revision, len(replied.entries)), ("WAITING", 2, 2)
        )
        with self.assertRaises(VersionConflict):
            use_cases.reply(
                GUEST,
                case.id,
                Reply(revision=1, content="旧版本"),
                self.cases,
                self.entries,
            )
        again = use_cases.reply(
            GUEST,
            case.id,
            Reply(revision=2, content="还有问题"),
            self.cases,
            self.entries,
        )
        self.assertEqual((again.state, again.revision), ("OPEN", 3))
        triaged = use_cases.priority(
            AIRLINE,
            case.id,
            Triage(revision=3, priority="URGENT"),
            self.cases,
            self.entries,
        )
        self.assertEqual((triaged.priority, triaged.revision), ("URGENT", 4))
        resolved = use_cases.resolve(
            AIRLINE,
            case.id,
            Reply(revision=4, content="已处理"),
            self.cases,
            self.entries,
        )
        self.assertEqual((resolved.state, resolved.revision), ("RESOLVED", 5))
        reopened = use_cases.reopen(
            GUEST,
            case.id,
            Reply(revision=5, content="未解决"),
            self.cases,
            self.entries,
        )
        self.assertEqual((reopened.state, reopened.revision), ("OPEN", 6))
        use_cases.resolve(
            AIRLINE,
            case.id,
            Reply(revision=6, content="已再次处理"),
            self.cases,
            self.entries,
        )
        closed = use_cases.close(GUEST, case.id, 7, self.cases, self.entries)
        self.assertEqual((closed.state, closed.revision), ("CLOSED", 8))
        self.assertEqual(closed.entries[-1].content, "确认结单")
        with self.assertRaises(use_cases.CaseConflict):
            use_cases.close(GUEST, case.id, 8, self.cases, self.entries)
        with self.assertRaises(use_cases.CaseConflict):
            use_cases.reply(
                GUEST,
                case.id,
                Reply(revision=8, content="再问"),
                self.cases,
                self.entries,
            )
        with self.assertRaises(use_cases.CaseConflict):
            use_cases.resolve(
                AIRLINE,
                case.id,
                Reply(revision=8, content="处理"),
                self.cases,
                self.entries,
            )

    def test_list_filters_and_overview(self):
        first = self.open_case(topic="BOOKING")
        second = self.open_case(
            user=AGENCY, booking=20, topic="PAYMENT", subject="支付问题"
        )
        use_cases.resolve(
            AIRLINE,
            first.id,
            Reply(revision=1, content="处理结果"),
            self.cases,
            self.entries,
        )
        use_cases.reply(
            AIRLINE,
            second.id,
            Reply(revision=1, content="请补充"),
            self.cases,
            self.entries,
        )
        use_cases.priority(
            AIRLINE,
            second.id,
            Triage(revision=2, priority="URGENT"),
            self.cases,
            self.entries,
        )
        guest_page = use_cases.cases(GUEST, None, None, None, None, 1, 20, self.cases)
        self.assertEqual(
            (guest_page.total, [c.id for c in guest_page.items]), (1, [first.id])
        )
        agency_page = use_cases.cases(AGENCY, None, None, None, None, 1, 20, self.cases)
        self.assertEqual(
            (agency_page.total, [c.id for c in agency_page.items]), (1, [second.id])
        )
        filtered = use_cases.cases(
            AIRLINE, "WAITING", "PAYMENT", "URGENT", 20, 1, 1, self.cases
        )
        self.assertEqual((filtered.total, filtered.items[0].id), (1, second.id))
        stats = {row.topic: row for row in use_cases.overview(AIRLINE, self.cases)}
        self.assertEqual(stats["BOOKING"].resolved, 1)
        self.assertEqual(stats["PAYMENT"].waiting_for_customer, 1)
        self.assertEqual(stats["PAYMENT"].urgent_open, 1)
        self.assertIsNone(stats["OTHER"].oldest_open)
        with self.assertRaises(MissingRecord):
            use_cases.close(AGENCY2, first.id, 1, self.cases, self.entries)
