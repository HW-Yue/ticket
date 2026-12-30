from app.application.shared import PendingUseCase
from app.domain.identity.models import Actor
from app.schemas.operations import IdResult


def change(key: int, target: int, user: Actor, quote: str | None) -> IdResult:
    raise PendingUseCase("aftersales.changes.change")
