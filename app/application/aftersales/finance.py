from datetime import date
from typing import Literal

from app.application.shared import PendingUseCase
from app.domain.identity.models import Actor
from app.schemas.operations import IdResult
from app.schemas.responses import LedgerPage


def refund(key: int, user: Actor) -> IdResult:
    raise PendingUseCase("aftersales.finance.refund")


def ledger(
    user: Actor,
    day: date | None,
    kind: Literal["", "定金", "尾款", "改签差额", "退款"],
    agency: Literal["", "guest", "agency", "agency2"],
    booking: int | None,
    page: int,
    size: int,
) -> LedgerPage:
    return LedgerPage(
        total=0, income=0, outflow=0, net=0, items=[], page=page, size=size
    )
