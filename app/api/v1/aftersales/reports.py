from fastapi import APIRouter

from app.api.deps import AirlineUser
from app.application.aftersales import reports as use_cases
from app.schemas.aftersales.responses import Snapshot

router = APIRouter(prefix="/reports", tags=["aftersales · reports"])


@router.get(
    "/daily",
    summary="刷新当日各班次预订、出票和乘机快照",
    openapi_extra={"x-stage": "预览", "x-access": "航空公司管理员"},
)
def report(user: AirlineUser) -> list[Snapshot]:
    return use_cases.report(user)
