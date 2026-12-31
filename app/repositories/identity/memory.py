from dataclasses import replace

from app.domain.identity.models import PassengerProfile, ServiceCase
from app.repositories.memory import MemoryRepository


class Profiles(MemoryRepository[PassengerProfile]):
    def by_agency(self, agency: str) -> list[PassengerProfile]:
        return [row for row in self.all() if row.agency == agency]

    def by_identity(self, agency: str, identity_hash: str) -> PassengerProfile | None:
        return next(
            (
                row
                for row in self.all()
                if row.agency == agency and row.identity_hash == identity_hash
            ),
            None,
        )

    def save(self, entity: PassengerProfile) -> PassengerProfile:
        if entity.id != 0:
            return super().save(entity)
        with self._lock:
            next_id = max((row.id for row in self._rows.values()), default=0) + 1
            return super().save(replace(entity, id=next_id))


class Cases(MemoryRepository[ServiceCase]):
    def by_owner(self, owner: str) -> list[ServiceCase]:
        return [row for row in self.all() if row.owner == owner]
