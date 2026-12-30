"""订单和售后使用的库存能力。实现由航班域负责，写操作共享调用方事务。"""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Protocol

from app.domain.aviation.models import Flight


class Inventory(Protocol):
    def lock_flights(self, ids: set[int]) -> dict[int, Flight]:
        """按编号升序一次锁定所有班次。"""
        ...

    def hold(self, flight: int, quote: str) -> None:
        """复核航班版本，并从可售转入锁定。"""
        ...

    def issue(self, flight: int) -> None:
        """锁定座位转为已售。"""
        ...

    def release(self, flight: int, *, issued: bool) -> None:
        """根据是否出票归还一个占座。"""
        ...


@dataclass(frozen=True)
class FlightQuote:
    id: int
    code: str
    origin: str
    destination: str
    departure: datetime
    arrival: datetime
    price: int
    available: int
    quote: str


class FlightCatalog(Protocol):
    """查票只读投影，报价由航班域生成。"""

    def get(self, key: int) -> FlightQuote | None: ...

    def search(self, origin: str, destination: str, day: date) -> list[FlightQuote]: ...
