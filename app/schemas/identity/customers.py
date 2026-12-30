from datetime import datetime

from pydantic import BaseModel


class StoreCustomer(BaseModel):
    profile_id: int
    passenger: str
    last4: str
    company: str
    trips: int
    active: int
    next_departure: datetime | None
    boarded: int
    paid: int
    refundable: int
    destinations: list[str]


class CustomerSummary(BaseModel):
    customers: list[StoreCustomer]
    total: int
    page: int
    size: int
