from app.application.shared import PendingUseCase
from app.domain.identity.models import Actor
from app.schemas.operations import IdResult
from app.schemas.orders import Proof


def issue(user: Actor, key: int, data: Proof) -> IdResult:
    raise PendingUseCase("sales.tickets.issue")


def board(user: Actor, key: int) -> IdResult:
    raise PendingUseCase("sales.tickets.board")
