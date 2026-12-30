from fastapi import APIRouter

from app.api.catalog import CatalogReader
from app.api.deps import Buyer, CurrentUser
from app.application.sales import orders as use_cases
from app.schemas.sales.orders import QuotedBooking, QuotedProfileBooking
from app.schemas.sales.responses import Journey, JourneyDetails
from app.schemas.shared import IdResult

router = APIRouter(prefix="/orders", tags=["sales · orders"])


@router.get(
    "",
    response_model_exclude_unset=True,
    summary="查询当前账号的有效及历史行程",
    openapi_extra={"x-stage": "模拟", "x-access": "登录"},
)
def orders(user: CurrentUser) -> list[Journey]:
    return use_cases.orders(user)


@router.get(
    "/{key}",
    response_model_exclude_unset=True,
    summary="按现单或原单号查看行程、办理记录和收支",
    openapi_extra={"x-stage": "模拟", "x-access": "登录"},
    responses={404: {"description": "未找到订单"}},
)
def detail(key: int, user: CurrentUser) -> JourneyDetails:
    return use_cases.detail(key, user)


@router.post(
    "",
    status_code=201,
    summary="模拟手动预订，档案代订暂未开放（501）",
    openapi_extra={"x-stage": "模拟", "x-access": "旅客或旅行社管理员"},
    responses={409: {"description": "模拟交易校验失败"}},
)
def reserve(
    data: QuotedBooking | QuotedProfileBooking, user: Buyer, catalog: CatalogReader
) -> IdResult:
    return use_cases.reserve(data, user, catalog)
