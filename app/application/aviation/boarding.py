from datetime import date

from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.aviation.boarding import AirportBoard, Direction


def board(user: Actor, key: int, day: date, direction: Direction) -> AirportBoard:
    raise PendingUseCase("aviation.boarding.board")
