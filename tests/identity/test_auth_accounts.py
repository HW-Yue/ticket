from dataclasses import replace
from unittest import TestCase

from app.application.identity.auth import AuthService
from app.domain.access import Organization
from app.domain.identity.models import Account
from app.domain.identity.rules import hash_password, verify_password
from app.repositories.identity.memory import Accounts


class FakeClock:
    def __init__(self):
        self.value = 1000.0

    def __call__(self):
        return self.value


class AuthTests(TestCase):
    def setUp(self):
        self.accounts = Accounts()
        self.clock = FakeClock()
        self.service = AuthService(self.accounts, clock=self.clock, ttl=60)
        self.admin = self.accounts.save(
            Account(
                id=0,
                username="agency",
                agency="agency",
                organization=Organization.AGENCY,
                password_hash=hash_password("secret123"),
            )
        )

    def test_password_hashed_and_login(self):
        self.assertNotIn("secret123", self.admin.password_hash)
        self.assertTrue(verify_password("secret123", self.admin.password_hash))
        self.assertFalse(verify_password("wrong", self.admin.password_hash))
        self.assertIsNone(self.service.login("agency", "wrong"))
        token = self.service.login("agency", "secret123")
        self.assertTrue(token)
        actor = self.service.resolve(token)
        self.assertEqual(
            (actor.account, actor.organization), ("agency", Organization.AGENCY)
        )

    def test_expiry_and_logout(self):
        token = self.service.login("agency", "secret123")
        self.clock.value += 61
        self.assertIsNone(self.service.resolve(token))
        token = self.service.login("agency", "secret123")
        self.service.logout(token)
        self.assertIsNone(self.service.resolve(token))

    def test_disabled_account_rejected(self):
        token = self.service.login("agency", "secret123")
        self.accounts.save(replace(self.admin, enabled=False))
        self.assertIsNone(self.service.resolve(token))
        self.assertIsNone(self.service.login("agency", "secret123"))
