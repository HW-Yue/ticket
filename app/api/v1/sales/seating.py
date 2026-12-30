from fastapi import APIRouter, Query

from app.api.deps import CurrentUser
from app.application.sales import seating as use_cases
from app.schemas.sales.seating import SeatChoice, SeatMap

router = APIRouter(tags=["sales · seating"])


@router.get(
    "/orders/{key}/seats",
    summary="获取本人或经办订单的座位图",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def seat_map(key: int, user: CurrentUser) -> SeatMap:
    return use_cases.seat_map(key, user)


@router.put(
    "/orders/{key}/seats",
    summary="选座或原子换座",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def choose_seat(key: int, user: CurrentUser, data: SeatChoice) -> SeatMap:
    return use_cases.choose_seat(key, user, data)


@router.delete(
    "/orders/{key}/seats",
    summary="取消选座，机票仍然有效",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def release_seat(key: int, user: CurrentUser, previous: int = Query(ge=1)) -> SeatMap:
    return use_cases.release_seat(key, user, previous)
