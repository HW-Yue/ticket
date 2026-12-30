from fastapi import APIRouter

from app.api.deps import CurrentUser
from app.application.sales import boarding as use_cases
from app.schemas.sales.boarding import BoardingPass

router = APIRouter(tags=["sales · boarding"])


@router.get(
    "/orders/{key}/boarding-pass",
    summary="查询已选座订单的模拟登机牌",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def boarding_pass(user: CurrentUser, key: int) -> BoardingPass:
    return use_cases.boarding_pass(user, key)
