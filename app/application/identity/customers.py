from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.identity.customers import CustomerSummary


def summary(user: Actor, q: str, page: int, size: int) -> CustomerSummary:
    raise PendingUseCase("identity.customers.summary")
