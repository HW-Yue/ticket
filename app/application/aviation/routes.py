from app.application.shared import PendingUseCase
from app.domain.identity.models import Actor
from app.schemas.flights import RoutePlan, Schedule
from app.schemas.operations import IdResult
from app.schemas.responses import BatchResult, Route, RouteSummary


def plans(user: Actor) -> list[RouteSummary]:
    return []


def create(user: Actor, data: RoutePlan) -> IdResult:
    raise PendingUseCase("aviation.routes.create")


def detail(user: Actor, key: int) -> Route:
    raise PendingUseCase("aviation.routes.detail")


def edit(user: Actor, key: int, data: RoutePlan) -> IdResult:
    raise PendingUseCase("aviation.routes.edit")


def remove(user: Actor, key: int) -> IdResult:
    raise PendingUseCase("aviation.routes.remove")


def schedule(user: Actor, key: int, data: Schedule) -> BatchResult:
    raise PendingUseCase("aviation.routes.schedule")
