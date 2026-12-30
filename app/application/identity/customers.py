from app.application.shared import PendingUseCase
from app.domain.identity.models import Actor
from app.schemas.planning import CustomerSummary


def summary(user: Actor, q: str, page: int, size: int) -> CustomerSummary:
    raise PendingUseCase("identity.customers.summary")
