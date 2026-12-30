from datetime import date

from app.domain.aviation.models import Flight
from app.repositories.memory import MemoryRepository


class Flights(MemoryRepository[Flight]):
    def search(self, origin: str, destination: str, day: date) -> list[Flight]:
        return [
            f
            for f in self.all()
            if (f.origin, f.destination, f.departure.date())
            == (origin, destination, day)
            and not f.cancelled
        ]
