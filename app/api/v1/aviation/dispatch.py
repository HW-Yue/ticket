from datetime import date

from fastapi import APIRouter, Query

from app.api.deps import AirlineUser, CurrentUser
from app.application.aviation import dispatch as use_cases
from app.schemas.aviation.contracts import Dispatch, DispatchInfo
from app.schemas.aviation.operations import Availability
from app.schemas.shared import IdResult

router = APIRouter(tags=["aviation · dispatch"])


@router.get(
    "/dispatches",
    summary="按飞机、起飞日或起降机场查任务",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def schedule(
    user: AirlineUser,
    plane: int | None = Query(None, gt=0),
    day: date | None = None,
    airport: int | None = Query(None, gt=0),
) -> list[DispatchInfo]:
    return use_cases.schedule(user, plane, day, airport)


@router.get(
    "/flights/{key}/aircraft",
    summary="列出可派飞机和不可用原因",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def candidates(key: int, user: AirlineUser) -> list[Availability]:
    return use_cases.candidates(key, user)


@router.post(
    "/flights/{key}/dispatch",
    status_code=201,
    summary="分配执飞飞机和登机口",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def assign(key: int, user: AirlineUser, data: Dispatch) -> DispatchInfo:
    return use_cases.assign(key, user, data)


@router.delete(
    "/flights/{key}/dispatch",
    summary="撤销尚未选座的执飞安排",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def withdraw(key: int, user: AirlineUser) -> IdResult:
    return use_cases.withdraw(key, user)


@router.get(
    "/flights/{key}/dispatch",
    summary="查看实际机场、航站楼和登机口",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def flight(key: int, user: CurrentUser) -> DispatchInfo:
    return use_cases.flight(key, user)
