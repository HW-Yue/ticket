from app.application.shared import PendingUseCase
from app.domain.identity.models import Actor
from app.schemas.flights import Cancellation
from app.schemas.operations import IdResult


def cancel(key: int, user: Actor, preview: Cancellation | None) -> IdResult:
    raise PendingUseCase("aftersales.disruptions.cancel")
