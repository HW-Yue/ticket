from datetime import date

from app.application.aviation.ports import FlightCatalog
from app.application.sales import preview
from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.sales.planning import FareCalendar, JourneySearch, OfferPage, Transfer


def search(repo: FlightCatalog, user: Actor, data: JourneySearch) -> OfferPage:
    return preview.search(data, repo)


def calendar(user: Actor, data: JourneySearch) -> FareCalendar:
    raise PendingUseCase("sales.planning.calendar")


def transfers(
    user: Actor, day: date, origin: str, destination: str, max_wait: int
) -> list[Transfer]:
    raise PendingUseCase("sales.planning.transfers")
