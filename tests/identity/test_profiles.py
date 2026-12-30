from unittest import TestCase

from app.application.identity import auth
from app.domain.identity.models import PassengerProfile
from app.repositories.identity.memory import Profiles


class IdentityTests(TestCase):
    def test_store_scope(self):
        repo = Profiles()
        row = PassengerProfile(
            id=1, agency="agency", passenger="测试", identity_hash="demo", last4="0000"
        )
        saved = repo.save(row)
        self.assertEqual(repo.by_agency("agency2"), [])
        self.assertEqual(repo.by_agency("agency"), [saved])

    def test_logout(self):
        token = auth.login("airline", "demo123")
        self.assertEqual(auth.resolve(token).account, "airline")
        auth.logout(token)
        self.assertIsNone(auth.resolve(token))

    def test_admin_scopes(self):
        from fastapi import HTTPException

        from app.api.deps import require_organization
        from app.domain.identity.models import Organization, Role

        self.assertIsNone(auth.login("counter", "demo123"))
        for name in ("agency", "agency2", "airline"):
            actor = auth.ACCOUNTS[name]
            self.assertEqual(actor.role, Role.ADMIN)
            own = Organization.AIRLINE if name == "airline" else Organization.AGENCY
            self.assertEqual(require_organization(own)(actor), actor)
            for other in set(Organization) - {own}:
                with self.assertRaises(HTTPException) as error:
                    require_organization(other)(actor)
                self.assertEqual(error.exception.status_code, 403)
