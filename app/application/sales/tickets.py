from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.sales.orders import Proof
from app.schemas.shared import IdResult


def issue(user: Actor, key: int, data: Proof) -> IdResult:
    raise PendingUseCase("sales.tickets.issue")


def board(user: Actor, key: int) -> IdResult:
    raise PendingUseCase("sales.tickets.board")
