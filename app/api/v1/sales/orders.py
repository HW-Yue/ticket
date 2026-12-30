from fastapi import APIRouter

from app.api.deps import Buyer, CurrentUser
from app.application.sales import orders as use_cases
from app.schemas.operations import IdResult
from app.schemas.orders import QuotedBooking, QuotedProfileBooking
from app.schemas.responses import Journey, JourneyDetails

router = APIRouter(prefix="/orders", tags=["sales · orders"])


@router.get(
    "",
    response_model_exclude_unset=True,
    summary="查询当前账号的有效及历史行程",
    openapi_extra={"x-stage": "预览", "x-access": "登录"},
)
def orders(user: CurrentUser) -> list[Journey]:
    return use_cases.orders(user)


@router.get(
    "/{key}",
    response_model_exclude_unset=True,
    summary="按现单或原单号查看行程、办理记录和收支",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def detail(key: int, user: CurrentUser) -> JourneyDetails:
    return use_cases.detail(key, user)


@router.post(
    "",
    status_code=201,
    summary="手动录入或使用本店档案预订",
    openapi_extra={"x-stage": "待实现", "x-access": "旅客或旅行社管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def reserve(data: QuotedBooking | QuotedProfileBooking, user: Buyer) -> IdResult:
    return use_cases.reserve(data, user)


@router.post(
    "/{key}/cancel",
    summary="取消未付款预订并释放座位",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def cancel(key: int, user: CurrentUser) -> IdResult:
    return use_cases.cancel(key, user)
