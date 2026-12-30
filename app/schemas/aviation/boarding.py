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
