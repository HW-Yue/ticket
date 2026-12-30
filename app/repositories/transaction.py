from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.engine import Connection


@contextmanager
def transaction() -> Iterator[Connection]:
    """仅在接入 MySQL 后调用，多个 SQL 仓储共用同一连接。"""
    from app.core.database import engine

    with engine.begin() as connection:
        yield connection
