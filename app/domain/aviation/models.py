from dataclasses import dataclass
from datetime import datetime, time

from app.domain.shared import Aggregate


@dataclass(frozen=True, kw_only=True)
class Flight(Aggregate):
    code: str
    origin: str
    destination: str
    departure: datetime
    arrival: datetime
    price: int
    capacity: int
    held: int = 0
    sold: int = 0
    cancelled: bool = False

    def __post_init__(self):
        if self.arrival <= self.departure or self.origin == self.destination:
            raise ValueError("起降信息无效")
        if (
            self.price <= 0
            or self.capacity <= 0
            or min(self.held, self.sold, self.available) < 0
        ):
            raise ValueError("票价或库存无效")

    @property
    def available(self) -> int:
        return self.capacity - self.held - self.sold


@dataclass(frozen=True, kw_only=True)
class Airport(Aggregate):
    code: str
    name: str
    city: str
    terminal: str
    connection_minutes: int
    enabled: bool = True


@dataclass(frozen=True, kw_only=True)
class Aircraft(Aggregate):
    registration: str
    model: str
    seat_count: int
    columns_per_row: int
    turnaround: int
    enabled: bool = True


@dataclass(frozen=True, kw_only=True)
class RoutePlan(Aggregate):
    code: str
    origin: str
    destination: str
    takeoff: time
    duration: int
    capacity: int
    price: int
    enabled: bool = True


@dataclass(frozen=True, kw_only=True)
class Dispatch(Aggregate):
    flight: int
    plane: int
    source_id: int
    target_id: int
    gate: str
    starts: datetime
    ends: datetime


@dataclass(frozen=True, kw_only=True)
class Maintenance(Aggregate):
    plane: int
    starts: datetime
    ends: datetime
    reason: str
