from app.application.aviation import preview
from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.domain.aviation.repository import FlightRepository
from app.schemas.aviation.flights import Adjustment, Flight
from app.schemas.aviation.responses import FlightView
from app.schemas.shared import IdResult


def list_flights(repo: FlightRepository, user: Actor) -> list[FlightView]:
    return [preview.view(f) for f in repo.all()]


def detail(repo: FlightRepository, key: int, user: Actor) -> FlightView:
    return preview.detail(key, repo)


def create(data: Flight, user: Actor) -> IdResult:
    raise PendingUseCase("aviation.flights.create")


def edit(key: int, data: Flight, user: Actor) -> IdResult:
    raise PendingUseCase("aviation.flights.edit")


def remove(key: int, user: Actor) -> IdResult:
    raise PendingUseCase("aviation.flights.remove")


def adjust(key: int, data: Adjustment, user: Actor) -> IdResult:
    raise PendingUseCase("aviation.flights.adjust")
