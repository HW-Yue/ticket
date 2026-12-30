from fastapi import APIRouter

from app.api.deps import AirlineUser, CurrentUser
from app.application.aviation import flights as use_cases
from app.schemas.aviation.flights import Adjustment, Flight
from app.schemas.aviation.responses import FlightView
from app.schemas.shared import IdResult

from .deps import FlightStore

router = APIRouter(prefix="/flights", tags=["aviation · flights"])


@router.get(
    "",
    summary="查询班次、库存和可执行操作",
    openapi_extra={"x-stage": "预览", "x-access": "登录"},
)
def list_flights(repo: FlightStore, user: CurrentUser) -> list[FlightView]:
    return use_cases.list_flights(repo, user)


@router.get(
    "/{key}",
    summary="查询班次详情",
    openapi_extra={"x-stage": "预览", "x-access": "登录"},
)
def detail(repo: FlightStore, key: int, user: CurrentUser) -> FlightView:
    return use_cases.detail(repo, key, user)


@router.post(
    "",
    summary="发布单个班次",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def create(data: Flight, user: AirlineUser) -> IdResult:
    return use_cases.create(data, user)


@router.put(
    "/{key}",
    summary="修改未产生订单的班次",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def edit(key: int, data: Flight, user: AirlineUser) -> IdResult:
    return use_cases.edit(key, data, user)


@router.delete(
    "/{key}",
    summary="删除无订单记录的未来班次",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def remove(key: int, user: AirlineUser) -> IdResult:
    return use_cases.remove(key, user)


@router.post(
    "/{key}/adjust",
    summary="调价调座并保留原订单成交价",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def adjust(key: int, data: Adjustment, user: AirlineUser) -> IdResult:
    return use_cases.adjust(key, data, user)
