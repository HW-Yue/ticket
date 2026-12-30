from app.application.shared import PendingUseCase
from app.domain.identity.models import Actor
from app.schemas.operations import SeatChoice, SeatMap


def seat_map(key: int, user: Actor) -> SeatMap:
    raise PendingUseCase("sales.seating.seat_map")


def choose_seat(key: int, user: Actor, data: SeatChoice) -> SeatMap:
    raise PendingUseCase("sales.seating.choose_seat")


def release_seat(key: int, user: Actor, previous: int) -> SeatMap:
    raise PendingUseCase("sales.seating.release_seat")
