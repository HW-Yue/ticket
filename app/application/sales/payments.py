from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.shared import IdResult


def deposit(key: int, user: Actor) -> IdResult:
    raise PendingUseCase("sales.payments.deposit")
