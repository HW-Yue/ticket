import json
import re
from collections import Counter
from importlib import import_module
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]


class TeamDocsTests(TestCase):
    def test_all_assignments_linked(self):
        agents = (ROOT / "AGENTS.md").read_text()
        for name in ("aviation", "identity", "sales", "aftersales", "agent"):
            path = f"docs/team/{name}.md"
            self.assertIn(f"]({path})", agents)
            self.assertTrue((ROOT / path).is_file())

    def test_each_business_operation_has_one_owner(self):
        spec = json.loads((ROOT / "docs/openapi.json").read_text())
        expected = Counter(
            f"{method.upper()} {path.removeprefix('/api/v1')}"
            for path, ops in spec["paths"].items()
            if path != "/api/v1/health"
            for method in ops
        )
        assigned = Counter()
        for name in ("aviation", "identity", "sales", "aftersales"):
            doc = (ROOT / f"docs/team/{name}.md").read_text()
            for operation, module in re.findall(
                r"^\| `([A-Z]+ /[^`]+)` \| .*? \| `([^`]+\.py)` \|$", doc, re.MULTILINE
            ):
                self.assertEqual(module.split("/")[0], name)
                controller = import_module(
                    "app.api.v1." + module[:-3].replace("/", ".")
                )
                self.assertIn(
                    operation,
                    {
                        f"{method} {route.path}"
                        for route in controller.router.routes
                        for method in route.methods
                    },
                )
                assigned[operation] += 1
                for layer in ["app/api/v1", "app/application"]:
                    self.assertTrue((ROOT / layer / module).is_file(), module)
        self.assertEqual(assigned, expected)
