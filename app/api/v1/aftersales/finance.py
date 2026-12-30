from datetime import date
from typing import Literal

from fastapi import APIRouter, Query

from app.api.deps import AirlineUser, CurrentUser
from app.application.aftersales import finance as use_cases
from app.schemas.aftersales.responses import LedgerPage
from app.schemas.shared import IdResult

router = APIRouter(tags=["aftersales · finance"])


@router.post(
    "/orders/{key}/refund",
    summary="退回取消或逾期的已收款",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def refund(key: int, user: CurrentUser) -> IdResult:
    return use_cases.refund(key, user)


@router.get(
    "/ledger",
    summary="按记账日期、收支类型、渠道和订单号查询流水",
    openapi_extra={"x-stage": "预览", "x-access": "航空公司管理员"},
)
def ledger(
    user: AirlineUser,
    day: date | None = None,
    kind: Literal["", "定金", "尾款", "改签差额", "退款"] = "",
    agency: Literal["", "guest", "agency", "agency2"] = "",
    booking: int | None = Query(None, gt=0),
    page: int = Query(1, ge=1, le=1000000),
    size: int = Query(15, ge=1, le=100),
) -> LedgerPage:
    return use_cases.ledger(user, day, kind, agency, booking, page, size)
