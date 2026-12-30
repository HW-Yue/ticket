import json
from pathlib import Path
from unittest import TestCase

from app.main import app
from tools.export_api import render


class ContractTests(TestCase):
    def test_export_matches_app(self):
        docs = Path(__file__).resolve().parents[1] / "docs"
        spec = app.openapi()
        self.assertEqual(json.loads((docs / "openapi.json").read_text()), spec)
        self.assertEqual((docs / "接口文档.md").read_text(), render(spec))

    def test_access_metadata(self):
        for path, methods in app.openapi()["paths"].items():
            for method, op in methods.items():
                with self.subTest(path=path, method=method):
                    self.assertEqual(bool(op.get("security")), op["x-access"] != "公开")
                    self.assertEqual(
                        "501" in op["responses"], op["x-stage"] == "待实现"
                    )
