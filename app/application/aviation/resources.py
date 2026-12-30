from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.aviation.operations import (
    Aircraft,
    Airport,
    AirportInfo,
    Maintenance,
    MaintenanceInfo,
    PlaneInfo,
)
from app.schemas.shared import IdResult


def airports(user: Actor, city: str | None, enabled: bool | None) -> list[AirportInfo]:
    raise PendingUseCase("aviation.resources.airports")


def register_airport(user: Actor, data: Airport) -> AirportInfo:
    raise PendingUseCase("aviation.resources.register_airport")


def airport(key: int, user: Actor) -> AirportInfo:
    raise PendingUseCase("aviation.resources.airport")


def edit_airport(key: int, user: Actor, data: Airport, revision: int) -> AirportInfo:
    raise PendingUseCase("aviation.resources.edit_airport")


def delete_airport(key: int, user: Actor, revision: int) -> IdResult:
    raise PendingUseCase("aviation.resources.delete_airport")


def fleet(user: Actor, model: str | None, enabled: bool | None) -> list[PlaneInfo]:
    raise PendingUseCase("aviation.resources.fleet")


def register_plane(user: Actor, data: Aircraft) -> PlaneInfo:
    raise PendingUseCase("aviation.resources.register_plane")


def aircraft(key: int, user: Actor) -> PlaneInfo:
    raise PendingUseCase("aviation.resources.aircraft")


def edit_plane(key: int, user: Actor, data: Aircraft, revision: int) -> PlaneInfo:
    raise PendingUseCase("aviation.resources.edit_plane")


def delete_plane(key: int, user: Actor, revision: int) -> IdResult:
    raise PendingUseCase("aviation.resources.delete_plane")


def maintenance(key: int, user: Actor) -> list[MaintenanceInfo]:
    raise PendingUseCase("aviation.resources.maintenance")


def plan_maintenance(key: int, user: Actor, data: Maintenance) -> MaintenanceInfo:
    raise PendingUseCase("aviation.resources.plan_maintenance")


def cancel_maintenance(key: int, window: int, user: Actor) -> IdResult:
    raise PendingUseCase("aviation.resources.cancel_maintenance")
