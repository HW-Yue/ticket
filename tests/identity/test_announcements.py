from unittest import TestCase

from app.application.identity import announcements as use_cases
from app.application.shared import MissingRecord
from app.domain.access import Actor, Organization
from app.repositories.identity.memory import Announcements
from app.schemas.identity.announcements import Announcement

AIRLINE = Actor("airline", Organization.AIRLINE)
AGENCY = Actor("agency", Organization.AGENCY)
GUEST = Actor("guest")


def post(repo, title, audience="all", published=True, body="正文"):
    return use_cases.create(
        Announcement(title=title, body=body, audience=audience, published=published),
        AIRLINE,
        repo,
    ).id


class AnnouncementTests(TestCase):
    def setUp(self):
        self.repo = Announcements()
        self.all_id = post(self.repo, "全部公告", "all")
        self.guest_id = post(self.repo, "旅客公告", "guest")
        self.agency_id = post(self.repo, "旅行社公告", "agency")
        self.draft_id = post(self.repo, "旅客草稿", "guest", published=False)

    def test_audience_filter_and_draft_hidden(self):
        self.assertEqual(
            {row.title for row in use_cases.visible(GUEST, self.repo)},
            {"全部公告", "旅客公告"},
        )
        self.assertEqual(
            {row.title for row in use_cases.visible(AGENCY, self.repo)},
            {"全部公告", "旅行社公告"},
        )
        self.assertEqual(len(use_cases.visible(AIRLINE, self.repo)), 4)
        with self.assertRaises(MissingRecord):
            use_cases.detail(self.draft_id, GUEST, self.repo)
        with self.assertRaises(MissingRecord):
            use_cases.detail(self.guest_id, AGENCY, self.repo)
        self.assertEqual(
            use_cases.detail(self.draft_id, AIRLINE, self.repo).title, "旅客草稿"
        )

    def test_publish_edit_and_remove(self):
        use_cases.edit(
            self.draft_id,
            Announcement(
                title="旅客草稿", body="已发布", audience="guest", published=True
            ),
            AIRLINE,
            self.repo,
        )
        self.assertIn(
            "旅客草稿", {row.title for row in use_cases.visible(GUEST, self.repo)}
        )
        use_cases.remove(self.all_id, AIRLINE, self.repo)
        self.assertNotIn(
            "全部公告", {row.title for row in use_cases.visible(GUEST, self.repo)}
        )
        with self.assertRaises(MissingRecord):
            use_cases.remove(self.all_id, AIRLINE, self.repo)
