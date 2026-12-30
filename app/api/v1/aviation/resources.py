from fastapi import APIRouter, Query

from app.api.deps import AirlineUser
from app.application.aviation import resources as use_cases
from app.schemas.aviation.operations import (
    Aircraft,
    Airport,
    AirportInfo,
    Maintenance,
    MaintenanceInfo,
    PlaneInfo,
)
from app.schemas.shared import IdResult

router = APIRouter(tags=["aviation · resources"])


@router.get(
    "/airports",
    summary="按城市和启用状态查找机场",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def airports(
    user: AirlineUser,
    city: str | None = Query(None, max_length=30),
    enabled: bool | None = None,
) -> list[AirportInfo]:
    return use_cases.airports(user, city, enabled)


@router.post(
    "/airports",
    status_code=201,
    summary="登记机场及最短转机时间",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def register_airport(user: AirlineUser, data: Airport) -> AirportInfo:
    return use_cases.register_airport(user, data)


@router.get(
    "/airports/{key}",
    summary="获取机场档案与当前版本",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def airport(key: int, user: AirlineUser) -> AirportInfo:
    return use_cases.airport(key, user)


@router.put(
    "/airports/{key}",
    summary="更新机场信息或停用机场",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def edit_airport(
    key: int, user: AirlineUser, data: Airport, revision: int = Query(ge=1)
) -> AirportInfo:
    return use_cases.edit_airport(key, user, data, revision)


@router.delete(
    "/airports/{key}",
    summary="删除无执飞记录的机场",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def delete_airport(
    key: int, user: AirlineUser, revision: int = Query(ge=1)
) -> IdResult:
    return use_cases.delete_airport(key, user, revision)


@router.get(
    "/aircraft",
    summary="按机型或启用状态筛选机队",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def fleet(
    user: AirlineUser,
    model: str | None = Query(None, max_length=40),
    enabled: bool | None = None,
) -> list[PlaneInfo]:
    return use_cases.fleet(user, model, enabled)


@router.post(
    "/aircraft",
    status_code=201,
    summary="登记飞机、座位布局和周转时间",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def register_plane(user: AirlineUser, data: Aircraft) -> PlaneInfo:
    return use_cases.register_plane(user, data)


@router.get(
    "/aircraft/{key}",
    summary="查看单架飞机的参数",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def aircraft(key: int, user: AirlineUser) -> PlaneInfo:
    return use_cases.aircraft(key, user)


@router.put(
    "/aircraft/{key}",
    summary="修订机队档案或停止调度",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def edit_plane(
    key: int, user: AirlineUser, data: Aircraft, revision: int = Query(ge=1)
) -> PlaneInfo:
    return use_cases.edit_plane(key, user, data, revision)


@router.delete(
    "/aircraft/{key}",
    summary="删除未使用的飞机档案",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def delete_plane(key: int, user: AirlineUser, revision: int = Query(ge=1)) -> IdResult:
    return use_cases.delete_plane(key, user, revision)


@router.get(
    "/aircraft/{key}/maintenance",
    summary="查看飞机维护日历",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def maintenance(key: int, user: AirlineUser) -> list[MaintenanceInfo]:
    return use_cases.maintenance(key, user)


@router.post(
    "/aircraft/{key}/maintenance",
    status_code=201,
    summary="预约维护并检查执飞冲突",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def plan_maintenance(key: int, user: AirlineUser, data: Maintenance) -> MaintenanceInfo:
    return use_cases.plan_maintenance(key, user, data)


@router.delete(
    "/aircraft/{key}/maintenance/{window}",
    summary="撤销尚未开始的维护计划",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def cancel_maintenance(key: int, window: int, user: AirlineUser) -> IdResult:
    return use_cases.cancel_maintenance(key, window, user)
