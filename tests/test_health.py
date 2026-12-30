from unittest import TestCase

from app.main import app


class HealthTests(TestCase):
    def test_health_endpoint(self):
        routes = app.openapi()["paths"]
        self.assertIn("get", routes["/api/v1/health"])
