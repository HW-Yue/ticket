from datetime import datetime

from pydantic import BaseModel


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
