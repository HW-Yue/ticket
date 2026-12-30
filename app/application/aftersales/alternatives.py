from datetime import date

from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.aftersales.alternatives import Options


def alternatives(user: Actor, key: int, day: date | None) -> Options:
    raise PendingUseCase("aftersales.alternatives.alternatives")
