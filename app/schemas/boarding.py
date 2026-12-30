from datetime import datetime
from typing import Literal

from pydantic import BaseModel

Direction = Literal["departures", "arrivals"]
Stage = Literal["CANCELLED", "SCHEDULED", "DEPARTED", "ARRIVED"]


class BoardRow(BaseModel):
    flight: int
    code: str
    other_airport: str
    gate: str | None
    terminal: str
    scheduled: datetime
    stage: Stage
    countdown_minutes: int | None


class AirportBoard(BaseModel):
    airport: str
    city: str
    direction: Direction
    as_of: datetime
    total: int
    cancelled: int
    items: list[BoardRow]


class BoardingPass(BaseModel):
    booking: int
    passenger: str
    ticket: str
    code: str
    departure: datetime
    arrival: datetime
    origin_airport: str
    destination_airport: str
    terminal: str
    gate: str
    seat: str
    registration: str
    boarded: bool
    valid_for_boarding: bool
    issued_at: datetime
