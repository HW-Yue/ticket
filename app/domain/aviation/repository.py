from datetime import date, datetime
from typing import Protocol

from app.domain.shared import Repository

from .models import Aircraft, Airport, Dispatch, Flight, Maintenance, RoutePlan


class FlightRepository(Repository[Flight], Protocol):
    def all(self) -> tuple[Flight, ...]: ...
    def search(self, origin: str, destination: str, day: date) -> list[Flight]: ...


class AirportRepository(Repository[Airport], Protocol):
    def by_city(self, city: str) -> list[Airport]: ...


class FleetRepository(Repository[Aircraft], Protocol):
    def by_registration(self, registration: str) -> Aircraft | None: ...


class RouteRepository(Repository[RoutePlan], Protocol):
    def by_code(self, code: str) -> RoutePlan | None: ...


class DispatchRepository(Repository[Dispatch], Protocol):
    def for_flight(self, flight: int) -> Dispatch | None: ...
    def overlapping(
        self, plane: int, start: datetime, end: datetime
    ) -> list[Dispatch]: ...


class MaintenanceRepository(Repository[Maintenance], Protocol):
    def overlapping(
        self, plane: int, start: datetime, end: datetime
    ) -> list[Maintenance]: ...
