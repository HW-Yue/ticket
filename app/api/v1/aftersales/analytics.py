from datetime import date

from fastapi import APIRouter, Query

from app.api.deps import AgencyUser, AirlineUser
from app.application.aftersales import analytics as use_cases
from app.schemas.aftersales.analytics import (
    ActivityPage,
    AuditSummary,
    Channel,
    ChannelMetrics,
    FlightAudit,
    Group,
    Manifest,
    RefundQueue,
    RouteMetrics,
    Settlement,
    Statement,
)
from app.schemas.shared import MessageState

router = APIRouter(tags=["aftersales · analytics"])


@router.get(
    "/reports/cash",
    summary="按记账日期、渠道、业务类型或航线汇总收支",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def cash(
    user: AirlineUser,
    start: date,
    end: date,
    dimension: Group = "day",
    channel: Channel | None = None,
) -> Statement:
    return use_cases.cash(user, start, end, dimension, channel)


@router.get(
    "/reports/routes",
    summary="按起飞日计算航线占座率和实际客座率",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def routes(user: AirlineUser, start: date, end: date) -> list[RouteMetrics]:
    return use_cases.routes(user, start, end)


@router.get(
    "/reports/channels",
    summary="比较渠道的成交、乘机及应退款情况",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def channels(user: AirlineUser, start: date, end: date) -> list[ChannelMetrics]:
    return use_cases.channels(user, start, end)


@router.get(
    "/reports/refunds",
    summary="按等待时长查看航班取消及逾期退款待办",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def refunds(
    user: AirlineUser,
    channel: Channel | None = None,
    page: int = Query(1, ge=1, le=100000),
    size: int = Query(20, ge=1, le=100),
) -> RefundQueue:
    return use_cases.refunds(user, channel, page, size)


@router.get(
    "/reports/activities",
    summary="按经办账号、班次或状态追踪办理记录",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def activities(
    user: AirlineUser,
    actor: str | None = Query(None, max_length=30),
    flight: int | None = Query(None, gt=0),
    state: MessageState | None = None,
    before: int | None = Query(None, gt=0),
    size: int = Query(50, ge=1, le=100),
) -> ActivityPage:
    return use_cases.activities(user, actor, flight, state, before, size)


@router.get(
    "/reports/reconciliation",
    summary="全库只读核对订单、流水、凭证、库存与座位",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def reconcile(user: AirlineUser) -> AuditSummary:
    return use_cases.reconcile(user)


@router.get(
    "/flights/{key}/inventory",
    summary="按实际订单数量复算单班库存",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def inventory(user: AirlineUser, key: int) -> FlightAudit:
    return use_cases.inventory(user, key)


@router.get(
    "/orders/{key}/settlement",
    summary="从任一订单号追踪整条改签链的资金结转",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def settlement(user: AirlineUser, key: int) -> Settlement:
    return use_cases.settlement(user, key)


@router.get(
    "/flights/{key}/manifest",
    summary="按座号生成柜台旅客清单及未登机人数",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def manifest(user: AirlineUser, key: int) -> Manifest:
    return use_cases.manifest(user, key)


@router.get(
    "/agency/cash",
    summary="门店查看本店代订收支",
    openapi_extra={"x-stage": "待实现", "x-access": "旅行社管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def store_cash(
    user: AgencyUser, start: date, end: date, dimension: Group = "day"
) -> Statement:
    return use_cases.store_cash(user, start, end, dimension)


@router.get(
    "/agency/metrics",
    summary="按起飞日期汇总本店订单",
    openapi_extra={"x-stage": "待实现", "x-access": "旅行社管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def store_metrics(user: AgencyUser, start: date, end: date) -> list[ChannelMetrics]:
    return use_cases.store_metrics(user, start, end)


@router.get(
    "/agency/refunds",
    summary="本店应退款清单",
    openapi_extra={"x-stage": "待实现", "x-access": "旅行社管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def store_refunds(
    user: AgencyUser,
    page: int = Query(1, ge=1, le=100000),
    size: int = Query(20, ge=1, le=100),
) -> RefundQueue:
    return use_cases.store_refunds(user, page, size)
