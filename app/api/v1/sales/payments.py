from fastapi import APIRouter

from app.api.deps import CurrentUser
from app.application.sales import payments as use_cases
from app.schemas.shared import IdResult

router = APIRouter(tags=["sales · payments"])


@router.post(
    "/orders/{key}/deposit",
    summary="支付定金，生成取票通知和账单",
    openapi_extra={"x-stage": "模拟", "x-access": "登录"},
    responses={409: {"description": "模拟交易校验失败"}},
)
def deposit(key: int, user: CurrentUser) -> IdResult:
    return use_cases.deposit(key, user)
