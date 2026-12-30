from datetime import datetime, timedelta, timezone
from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.domain.aviation.models import Flight
from app.domain.aviation.repository import FlightRepository
from app.repositories.aviation.memory import Flights


@lru_cache(maxsize=1)
def seed() -> Flights:
    store = Flights()
    tomorrow = datetime.now(timezone(timedelta(hours=8))).replace(
        tzinfo=None, minute=0, second=0, microsecond=0
    ) + timedelta(days=1)
    for key, code, hour, price in [(1, "XY101", 9, 800), (2, "XY203", 15, 680)]:
        departure = tomorrow.replace(hour=hour)
        store.save(
            Flight(
                id=key,
                code=code,
                departure=departure,
                arrival=departure + timedelta(minutes=130),
                price=price,
                capacity=20,
                origin="上海",
                destination="北京",
            )
        )
    return store


FlightStore = Annotated[FlightRepository, Depends(seed)]
