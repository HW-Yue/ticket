"""检查业务包之间的静态导入，公共装配层负责连接实现。"""

import ast
from importlib.util import resolve_name
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
AREAS = {"aviation", "identity", "sales", "aftersales"}


def imports(path):
    package = ".".join(path.relative_to(ROOT).parts[:-1])
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name
        elif isinstance(node, ast.ImportFrom):
            base = resolve_name("." * node.level + (node.module or ""), package)
            for alias in node.names:
                yield f"{base}.{alias.name}"


class BoundaryTests(TestCase):
    def test_cross_domain_imports(self):
        for layer in (
            "app/api/v1",
            "app/application",
            "app/domain",
            "app/repositories",
            "app/schemas",
            "app/tasks",
            "tests",
        ):
            for owner in AREAS:
                for path in (ROOT / layer / owner).rglob("*.py"):
                    for target in imports(path):
                        parts = target.split(".")
                        if parts[0] not in {"app", "tests"}:
                            continue
                        index = (
                            3
                            if parts[:3] == ["app", "api", "v1"]
                            else 2
                            if parts[0] == "app"
                            else 1
                        )
                        if len(parts) <= index or parts[index] not in AREAS - {owner}:
                            continue
                        other = parts[index]
                        self.assertTrue(
                            target.startswith(
                                (
                                    f"app.application.{other}.ports.",
                                    f"app.schemas.{other}.contracts.",
                                )
                            ),
                            f"{path.relative_to(ROOT)} 引用了其他域的内部实现 {target}",
                        )
