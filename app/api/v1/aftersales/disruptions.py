from fastapi import APIRouter

from app.api.deps import AirlineUser
from app.application.aftersales import disruptions as use_cases
from app.schemas.aftersales.disruptions import Cancellation
from app.schemas.shared import IdResult

router = APIRouter(prefix="/flights", tags=["aftersales · disruptions"])


@router.post(
    "/{key}/cancel",
    summary="取消班次，处理受影响订单",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def cancel(
    key: int, user: AirlineUser, preview: Cancellation | None = None
) -> IdResult:
    return use_cases.cancel(key, user, preview)
