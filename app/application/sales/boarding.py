from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.sales.boarding import BoardingPass


def boarding_pass(user: Actor, key: int) -> BoardingPass:
    raise PendingUseCase("sales.boarding.boarding_pass")
