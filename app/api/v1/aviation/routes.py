from fastapi import APIRouter

from app.api.deps import AirlineUser
from app.application.aviation import routes as use_cases
from app.schemas.aviation.flights import RoutePlan, Schedule
from app.schemas.aviation.responses import BatchResult, Route, RouteSummary
from app.schemas.shared import IdResult

router = APIRouter(prefix="/routes", tags=["aviation · routes"])


@router.get(
    "",
    summary="查询航线模板和已排班数量",
    openapi_extra={"x-stage": "预览", "x-access": "航空公司管理员"},
)
def plans(user: AirlineUser) -> list[RouteSummary]:
    return use_cases.plans(user)


@router.post(
    "",
    status_code=201,
    summary="新建航线模板",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def create(user: AirlineUser, data: RoutePlan) -> IdResult:
    return use_cases.create(user, data)


@router.get(
    "/{key}",
    summary="查看航线模板",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def detail(user: AirlineUser, key: int) -> Route:
    return use_cases.detail(user, key)


@router.put(
    "/{key}",
    summary="修改或停用模板，不改变已发布班次",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def edit(user: AirlineUser, key: int, data: RoutePlan) -> IdResult:
    return use_cases.edit(user, key, data)


@router.delete(
    "/{key}",
    summary="删除模板，保留已发布班次",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def remove(user: AirlineUser, key: int) -> IdResult:
    return use_cases.remove(user, key)


@router.post(
    "/{key}/schedule",
    status_code=201,
    summary="按日期区间和星期批量发布班次",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def schedule(user: AirlineUser, key: int, data: Schedule) -> BatchResult:
    return use_cases.schedule(user, key, data)
