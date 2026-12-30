from datetime import datetime

from pydantic import BaseModel


class Offer(BaseModel):
    flight: int
    code: str
    origin: str
    destination: str
    departure: datetime
    arrival: datetime | None
    duration_minutes: int | None
    price: int
    deposit: int
    balance: int
    available: int
    quote: str
    dispatch_known: bool
