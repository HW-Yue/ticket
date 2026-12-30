"""单进程联调适配器。仅支持单聚合原子写，不代替跨表数据库事务。"""

from dataclasses import replace
from threading import RLock
from typing import Generic

from app.domain.shared import T, VersionConflict


class MemoryRepository(Generic[T]):
    def __init__(self):
        self._rows: dict[int, T] = {}
        self._lock = RLock()

    def get(self, key: int) -> T | None:
        with self._lock:
            return self._rows.get(key)

    def all(self) -> tuple[T, ...]:
        with self._lock:
            return tuple(self._rows.values())

    def save(self, entity: T) -> T:
        with self._lock:
            old = self.get(entity.id)
            if entity.revision != (old.revision if old else 0):
                raise VersionConflict(entity.id)
            saved = replace(entity, revision=entity.revision + 1)
            self._rows[entity.id] = saved
            return saved

    def delete(self, key: int, revision: int) -> None:
        with self._lock:
            row = self.get(key)
            if not row or revision != row.revision:
                raise VersionConflict(key)
            del self._rows[key]
