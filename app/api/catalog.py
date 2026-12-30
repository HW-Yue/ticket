from datetime import date
from typing import Annotated

from fastapi import Depends

from app.api.v1.aviation.deps import FlightStore
from app.application.aviation.ports import FlightCatalog, FlightQuote
from app.application.aviation.preview import view


class Catalog:
    def __init__(self, store: FlightStore):
        self._store = store

    def get(self, key: int) -> FlightQuote | None:
        row = self._store.get(key)
        if row is None or row.cancelled:
            return None
        return FlightQuote(
            row.id,
            row.code,
            row.origin,
            row.destination,
            row.departure,
            row.arrival,
            row.price,
            row.available,
            view(row).quote,
        )

    def search(self, origin: str, destination: str, day: date) -> list[FlightQuote]:
        return [
            FlightQuote(
                row.id,
                row.code,
                row.origin,
                row.destination,
                row.departure,
                row.arrival,
                row.price,
                row.available,
                view(row).quote,
            )
            for row in self._store.search(origin, destination, day)
        ]


CatalogReader = Annotated[FlightCatalog, Depends(Catalog)]
