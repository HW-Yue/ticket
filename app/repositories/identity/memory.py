from app.domain.identity.models import PassengerProfile
from app.repositories.memory import MemoryRepository


class Profiles(MemoryRepository[PassengerProfile]):
    def by_agency(self, agency: str) -> list[PassengerProfile]:
        return [row for row in self.all() if row.agency == agency]
