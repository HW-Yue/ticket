from app.application.shared import PendingUseCase
from app.domain.identity.models import Actor
from app.schemas.operations import IdResult


def deposit(key: int, user: Actor) -> IdResult:
    raise PendingUseCase("sales.payments.deposit")
