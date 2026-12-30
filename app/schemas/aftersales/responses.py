from datetime import date, datetime

from pydantic import (
    BaseModel,
    PositiveInt,
)

from app.schemas.shared import Movement


class LedgerRow(Movement):
    agency: str
    passenger: str
    code: str


class LedgerPage(BaseModel):
    total: int
    income: int
    outflow: int
    net: int
    items: list[LedgerRow]
    page: PositiveInt
    size: PositiveInt


class Snapshot(BaseModel):
    report_date: date
    flight: PositiveInt
    capacity: int
    held: int
    sold: int
    boarded: int
    status: str
    departed: bool
    origin: str
    destination: str
    code: str
    departure: datetime
