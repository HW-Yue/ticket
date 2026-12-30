from app.application.shared import PendingUseCase
from app.domain.identity.models import Actor
from app.schemas.boarding import BoardingPass


def boarding_pass(user: Actor, key: int) -> BoardingPass:
    raise PendingUseCase("sales.boarding.boarding_pass")
