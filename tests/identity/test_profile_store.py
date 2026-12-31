from unittest import TestCase

from fastapi import HTTPException

from app.api.v1.identity import passengers as routes
from app.application.identity import passengers as use_cases
from app.application.identity.access import GUEST_IDENTITY, ProfileAccessService
from app.application.shared import MissingRecord
from app.domain.access import Actor, Organization
from app.domain.identity.rules import InvalidIdentity
from app.repositories.identity.memory import Profiles
from app.schemas.identity.contracts import ProfileCreate
from app.schemas.identity.passengers import ProfileUpdate

LIN = "990000200001010012"
CHEN = "990000199805120027"
SHEN = "990000200303030035"
AGENCY = Actor("agency", Organization.AGENCY)
AGENCY2 = Actor("agency2", Organization.AGENCY)
AIRLINE = Actor("airline", Organization.AIRLINE)
GUEST = Actor("guest")


def create(repo, number, user=AGENCY, passenger="林晓", sex="女", company=""):
    return use_cases.create(
        ProfileCreate(passenger=passenger, sex=sex, company=company, number=number),
        user,
        repo,
    ).id


class ProfileStoreTests(TestCase):
    def test_store_cannot_read_or_write_another_store_profile(self):
        repo = Profiles()
        key = create(repo, LIN, company="示例公司")
        self.assertEqual(use_cases.detail(key, AGENCY, repo).last4, "0012")
        for call in (
            lambda: use_cases.detail(key, AGENCY2, repo),
            lambda: use_cases.edit(
                key,
                ProfileUpdate(passenger="篡改", sex="男"),
                AGENCY2,
                repo,
            ),
            lambda: use_cases.remove(key, AGENCY2, repo),
        ):
            with self.assertRaises(MissingRecord):
                call()
        self.assertEqual(use_cases.profiles(AGENCY2, "", repo), [])
        self.assertEqual(use_cases.detail(key, AGENCY, repo).passenger, "林晓")

    def test_identity_unique_per_store(self):
        repo = Profiles()
        first = create(repo, LIN)
        with self.assertRaises(use_cases.ProfileExists):
            create(repo, LIN)
        second = create(repo, LIN, user=AGENCY2)
        self.assertNotEqual(first, second)
        self.assertEqual(use_cases.detail(second, AGENCY2, repo).last4, "0012")

    def test_edit_keeps_number_and_blocks_duplicate(self):
        repo = Profiles()
        lin = create(repo, LIN)
        chen = create(repo, CHEN, passenger="陈远", sex="男")
        use_cases.edit(
            lin,
            ProfileUpdate(passenger="林晓", sex="女", company="新单位"),
            AGENCY,
            repo,
        )
        view = use_cases.detail(lin, AGENCY, repo)
        self.assertEqual((view.company, view.last4), ("新单位", "0012"))
        use_cases.edit(
            lin,
            ProfileUpdate(passenger="林晓", sex="女", number=LIN),
            AGENCY,
            repo,
        )
        with self.assertRaises(use_cases.ProfileExists):
            use_cases.edit(
                chen,
                ProfileUpdate(passenger="陈远", sex="男", number=LIN),
                AGENCY,
                repo,
            )
        use_cases.edit(
            chen,
            ProfileUpdate(passenger="陈远", sex="男", number=SHEN),
            AGENCY,
            repo,
        )
        self.assertEqual(use_cases.detail(chen, AGENCY, repo).last4, "0035")

    def test_invalid_number_rejected(self):
        repo = Profiles()
        for number in ("123", "990000200001010013", "990000209901010012"):
            with self.subTest(number=number), self.assertRaises(InvalidIdentity):
                create(repo, number)
        self.assertEqual(use_cases.profiles(AGENCY, "", repo), [])

    def test_search_scoped_to_store(self):
        repo = Profiles()
        create(repo, LIN, company="示例公司")
        create(repo, CHEN, passenger="陈远", sex="男", company="青松设计")
        create(repo, SHEN, user=AGENCY2, passenger="沈晴", company="海岸科技")
        self.assertEqual(
            [p.passenger for p in use_cases.profiles(AGENCY, "青松", repo)], ["陈远"]
        )
        self.assertEqual(
            [p.passenger for p in use_cases.profiles(AGENCY, "0012", repo)], ["林晓"]
        )
        self.assertEqual(use_cases.profiles(AGENCY, "海岸", repo), [])
        self.assertEqual(
            [p.passenger for p in use_cases.profiles(AGENCY, "", repo)],
            ["陈远", "林晓"],
        )

    def test_delete_removes_only_own_profile(self):
        repo = Profiles()
        key = create(repo, LIN)
        with self.assertRaises(MissingRecord):
            use_cases.remove(key, AGENCY2, repo)
        use_cases.remove(key, AGENCY, repo)
        with self.assertRaises(MissingRecord):
            use_cases.detail(key, AGENCY, repo)

    def test_routes_translate_errors(self):
        store = Profiles()
        data = ProfileCreate(passenger="林晓", sex="女", number=LIN)
        created = routes.create(store, data, AGENCY)
        self.assertEqual(created.id, 1)
        with self.assertRaises(HTTPException) as error:
            routes.create(store, data, AGENCY)
        self.assertEqual(error.exception.status_code, 409)
        bad = ProfileCreate(passenger="测试", sex="女", number="bad")
        with self.assertRaises(HTTPException) as error:
            routes.create(store, bad, AGENCY)
        self.assertEqual(error.exception.status_code, 422)
        with self.assertRaises(HTTPException) as error:
            routes.edit(
                store,
                1,
                ProfileUpdate(passenger="林晓", sex="女", number="bad"),
                AGENCY,
            )
        self.assertEqual(error.exception.status_code, 422)


class ProfileAccessTests(TestCase):
    def setUp(self):
        self.repo = Profiles()
        self.key = create(self.repo, LIN)
        self.access = ProfileAccessService(self.repo)

    def test_booking_uses_own_store_profile_only(self):
        profile = self.access.profile_for_booking(AGENCY, self.key)
        self.assertEqual(profile.passenger, "林晓")
        with self.assertRaises(MissingRecord):
            self.access.profile_for_booking(AGENCY2, self.key)
        with self.assertRaises(HTTPException) as error:
            self.access.profile_for_booking(GUEST, self.key)
        self.assertEqual(error.exception.status_code, 403)

    def test_handle_order_requires_write_scope(self):
        self.access.assert_can_handle(AIRLINE, "agency", "any")
        self.access.assert_can_handle(AGENCY, "agency", "any")
        self.access.assert_can_handle(GUEST, "guest", GUEST_IDENTITY)
        for user, account, identity in (
            (AGENCY, "agency2", "any"),
            (AGENCY, "guest", GUEST_IDENTITY),
            (GUEST, "agency", "any"),
        ):
            with (
                self.subTest(user=user.account, account=account),
                self.assertRaises(HTTPException) as error,
            ):
                self.access.assert_can_handle(user, account, identity)
            self.assertEqual(error.exception.status_code, 403)
