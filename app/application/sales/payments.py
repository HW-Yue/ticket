from app.application.sales.mock_checkout import checkout
from app.domain.access import Actor
from app.schemas.shared import IdResult


def deposit(key: int, user: Actor) -> IdResult:
    return checkout.pay(key, user)
