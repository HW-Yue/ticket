"""领域代码不依赖 FastAPI、数据库或特定存储实现。"""

from dataclasses import dataclass
from typing import Protocol, TypeVar


@dataclass(frozen=True, kw_only=True)
class Aggregate:
    id: int
    revision: int = 0


class VersionConflict(Exception):
    """另一个请求已更新同一聚合。"""


T = TypeVar("T", bound=Aggregate)


class Repository(Protocol[T]):
    def get(self, key: int) -> T | None: ...
    def save(self, entity: T) -> T:
        """新聚合的版本为 0。返回更新后的聚合，旧版本写入应抛出 VersionConflict。"""
        ...

    def delete(self, key: int, revision: int) -> None: ...
