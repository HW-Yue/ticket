from fastapi import APIRouter

from app.api.deps import AirlineUser
from app.application.sales import tickets as use_cases
from app.schemas.sales.orders import Proof
from app.schemas.shared import IdResult

router = APIRouter(prefix="/orders", tags=["sales · tickets"])


@router.post(
    "/{key}/issue",
    summary="核验证件和凭证，结清尾款并出票",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def issue(user: AirlineUser, key: int, data: Proof) -> IdResult:
    return use_cases.issue(user, key, data)


@router.post(
    "/{key}/board",
    summary="登记乘机",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def board(user: AirlineUser, key: int) -> IdResult:
    return use_cases.board(user, key)
