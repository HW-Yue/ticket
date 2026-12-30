from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.sales.orders import QuotedBooking, QuotedProfileBooking
from app.schemas.sales.responses import Journey, JourneyDetails
from app.schemas.shared import IdResult


def orders(user: Actor) -> list[Journey]:
    return []


def detail(key: int, user: Actor) -> JourneyDetails:
    raise PendingUseCase("sales.orders.detail")


def reserve(data: QuotedBooking | QuotedProfileBooking, user: Actor) -> IdResult:
    raise PendingUseCase("sales.orders.reserve")
