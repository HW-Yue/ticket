from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.shared import IdResult


def change(key: int, target: int, user: Actor, quote: str | None) -> IdResult:
    raise PendingUseCase("aftersales.changes.change")


def cancel(key: int, user: Actor) -> IdResult:
    raise PendingUseCase("aftersales.changes.cancel")
