from app.application.aviation import preview
from app.application.shared import PendingUseCase
from app.domain.aviation.repository import FlightRepository
from app.domain.identity.models import Actor
from app.schemas.planning import FareCalendar, JourneySearch, OfferPage


def search(repo: FlightRepository, user: Actor, data: JourneySearch) -> OfferPage:
    return preview.search(data, repo)


def calendar(user: Actor, data: JourneySearch) -> FareCalendar:
    raise PendingUseCase("aviation.planning.calendar")
