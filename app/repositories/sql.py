"""SQLAlchemy Core 单表聚合基类。调用方持有事务，表须包含 id 主键和 revision。"""

from abc import ABC, abstractmethod
from dataclasses import replace
from typing import Generic

from sqlalchemy import Table, select
from sqlalchemy.engine import Connection, RowMapping

from app.domain.shared import T, VersionConflict


class SqlRepository(ABC, Generic[T]):
    table: Table

    def __init__(self, connection: Connection):
        self.connection = connection

    @abstractmethod
    def decode(self, row: RowMapping) -> T: ...

    @abstractmethod
    def encode(self, entity: T) -> dict:
        """显式列出可写业务字段，不含 id、revision。"""
        ...

    def get(self, key: int, *, lock: bool = False) -> T | None:
        query = select(self.table).where(self.table.c.id == key)
        if lock:
            query = query.with_for_update()
        row = self.connection.execute(query).mappings().one_or_none()
        return self.decode(row) if row is not None else None

    def save(self, entity: T) -> T:
        values = self.encode(entity)
        if {"id", "revision"} & values.keys():
            raise ValueError("主键与版本由基类维护")
        new = replace(entity, revision=entity.revision + 1)
        table = self.table
        if entity.revision == 0:
            self.connection.execute(
                table.insert().values(id=entity.id, revision=1, **values)
            )
        else:
            stmt = table.update().where(
                table.c.id == entity.id, table.c.revision == entity.revision
            )
            result = self.connection.execute(
                stmt.values(revision=new.revision, **values)
            )
            if result.rowcount != 1:
                raise VersionConflict(entity.id)
        return new

    def delete(self, key: int, revision: int) -> None:
        table = self.table
        stmt = table.delete().where(table.c.id == key, table.c.revision == revision)
        if self.connection.execute(stmt).rowcount != 1:
            raise VersionConflict(key)
