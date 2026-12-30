"""只用 SQLite 内存库验证通用 SQL 映射和回滚，不模拟 MySQL 的行锁。"""

from dataclasses import replace
from unittest import TestCase

from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine

from app.domain.identity.models import PassengerProfile
from app.domain.shared import VersionConflict
from app.repositories.sql import SqlRepository


class ProfileRows(SqlRepository[PassengerProfile]):
    table = Table(
        "profiles",
        MetaData(),
        Column("id", Integer, primary_key=True),
        Column("revision", Integer, nullable=False),
        *(
            Column(k, String)
            for k in ("agency", "passenger", "identity_hash", "last4", "company", "sex")
        ),
    )

    def encode(self, entity):
        return {
            k: getattr(entity, k)
            for k in ("agency", "passenger", "identity_hash", "last4", "company", "sex")
        }

    def decode(self, row):
        return PassengerProfile(**row)


class SqlTests(TestCase):
    def test_version_and_rollback(self):
        engine = create_engine("sqlite://")
        self.addCleanup(engine.dispose)
        ProfileRows.table.create(engine)
        with engine.begin() as db:
            repo = ProfileRows(db)
            first = repo.save(
                PassengerProfile(
                    id=1,
                    agency="agency",
                    passenger="示例",
                    identity_hash="demo",
                    last4="0000",
                )
            )
            self.assertEqual(repo.get(1), first)
        with self.assertRaises(VersionConflict), engine.begin() as db:
            repo = ProfileRows(db)
            repo.save(replace(first, company="撤销本次更新"))
            repo.delete(1, first.revision)
        with engine.begin() as db:
            repo = ProfileRows(db)
            self.assertEqual(repo.get(1), first)
            repo.delete(1, first.revision)
            self.assertIsNone(repo.get(1))
