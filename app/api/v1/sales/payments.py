from fastapi import APIRouter

from app.api.deps import CurrentUser
from app.application.sales import payments as use_cases
from app.schemas.operations import IdResult

router = APIRouter(tags=["sales · payments"])


@router.post(
    "/orders/{key}/deposit",
    summary="支付定金，生成取票通知和账单",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def deposit(key: int, user: CurrentUser) -> IdResult:
    return use_cases.deposit(key, user)
