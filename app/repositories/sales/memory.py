from uuid import UUID

from app.domain.sales.models import Order
from app.domain.shared import VersionConflict
from app.repositories.memory import MemoryRepository


class Orders(MemoryRepository[Order]):
    def by_request(self, account: str, request_id: UUID) -> Order | None:
        return next(
            (
                r
                for r in self.all()
                if r.account == account and r.request_id == request_id
            ),
            None,
        )

    def save(self, entity: Order) -> Order:
        with self._lock:
            found = self.by_request(entity.account, entity.request_id)
            if found and found.id != entity.id:
                raise VersionConflict(entity.request_id)
            return super().save(entity)
