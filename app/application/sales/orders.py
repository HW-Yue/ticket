from app.application.shared import PendingUseCase
from app.domain.identity.models import Actor
from app.schemas.operations import IdResult
from app.schemas.orders import QuotedBooking, QuotedProfileBooking
from app.schemas.responses import Journey, JourneyDetails


def orders(user: Actor) -> list[Journey]:
    return []


def detail(key: int, user: Actor) -> JourneyDetails:
    raise PendingUseCase("sales.orders.detail")


def reserve(data: QuotedBooking | QuotedProfileBooking, user: Actor) -> IdResult:
    raise PendingUseCase("sales.orders.reserve")


def cancel(key: int, user: Actor) -> IdResult:
    raise PendingUseCase("sales.orders.cancel")
