"""按 Git 索引检查误提交的本地文件。该检查不扫描文件内容。"""

import subprocess
from pathlib import PurePosixPath


def forbidden(path: PurePosixPath) -> bool:
    name = path.name.lower()
    if name == ".env" or (name.startswith(".env.") and name != ".env.example"):
        return True
    if any(
        part in {".venv", "__pycache__", ".openidea", ".idea", "node_modules"}
        for part in path.parts
    ):
        return True
    return name.endswith(
        (
            ".db",
            ".db-wal",
            ".db-shm",
            ".sqlite",
            ".sqlite3",
            ".pyc",
            ".pem",
            ".key",
            ".p12",
            ".pfx",
        )
    )


def main():
    paths = subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0")
    blocked = [p for p in paths if p and forbidden(PurePosixPath(p))]
    if blocked:
        raise SystemExit(
            "索引中存在本地配置或敏感文件，请取消暂存并排查泄露风险：\n"
            + "\n".join(blocked)
        )


if __name__ == "__main__":
    main()
