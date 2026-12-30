from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.aftersales.disruptions import Cancellation
from app.schemas.shared import IdResult


def cancel(key: int, user: Actor, preview: Cancellation | None) -> IdResult:
    raise PendingUseCase("aftersales.disruptions.cancel")
