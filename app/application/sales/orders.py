from app.application.aviation.ports import FlightCatalog
from app.application.sales.mock_checkout import checkout
from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.sales.orders import QuotedBooking, QuotedProfileBooking
from app.schemas.sales.responses import Journey, JourneyDetails
from app.schemas.shared import IdResult


def orders(user: Actor) -> list[Journey]:
    return checkout.orders(user)


def detail(key: int, user: Actor) -> JourneyDetails:
    return checkout.detail(key, user)


def reserve(
    data: QuotedBooking | QuotedProfileBooking, user: Actor, catalog: FlightCatalog
) -> IdResult:
    if isinstance(data, QuotedProfileBooking):
        raise PendingUseCase("档案代订")
    return checkout.reserve(data, user, catalog)
