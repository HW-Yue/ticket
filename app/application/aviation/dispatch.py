from datetime import date

from app.application.shared import PendingUseCase
from app.domain.identity.models import Actor
from app.schemas.operations import (
    Availability,
    Dispatch,
    DispatchInfo,
    IdResult,
    Transfer,
)


def schedule(
    user: Actor, plane: int | None, day: date | None, airport: int | None
) -> list[DispatchInfo]:
    raise PendingUseCase("aviation.dispatch.schedule")


def candidates(key: int, user: Actor) -> list[Availability]:
    raise PendingUseCase("aviation.dispatch.candidates")


def assign(key: int, user: Actor, data: Dispatch) -> DispatchInfo:
    raise PendingUseCase("aviation.dispatch.assign")


def withdraw(key: int, user: Actor) -> IdResult:
    raise PendingUseCase("aviation.dispatch.withdraw")


def flight(key: int, user: Actor) -> DispatchInfo:
    raise PendingUseCase("aviation.dispatch.flight")


def transfers(
    user: Actor, day: date, origin: str, destination: str, max_wait: int
) -> list[Transfer]:
    raise PendingUseCase("aviation.dispatch.transfers")
