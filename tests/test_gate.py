import json
from pathlib import Path, PurePosixPath
from unittest import TestCase

from tools.check_files import forbidden


class GateTests(TestCase):
    def test_sensitive_files(self):
        for path in (
            ".env",
            "app/.env.local",
            ".venv/bin/python",
            "dev.db",
            "auth/key.pem",
        ):
            with self.subTest(path=path):
                self.assertTrue(forbidden(PurePosixPath(path)))
        for path in (".env.example", "app/main.py", "docs/openapi.json"):
            self.assertFalse(forbidden(PurePosixPath(path)))

    def test_required_job_name(self):
        root = Path(__file__).resolve().parents[1] / ".github"
        config = json.loads((root / "main-ruleset.json").read_text())
        checks = next(
            r["parameters"]["required_status_checks"]
            for r in config["rules"]
            if r["type"] == "required_status_checks"
        )
        workflow = "\n".join(p.read_text() for p in (root / "workflows").glob("*.yml"))
        for check in checks:
            self.assertIn("    name: " + check["context"], workflow.splitlines())
