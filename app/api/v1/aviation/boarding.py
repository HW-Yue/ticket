from datetime import date

from fastapi import APIRouter

from app.api.deps import CurrentUser
from app.application.aviation import boarding as use_cases
from app.schemas.aviation.boarding import AirportBoard, Direction

router = APIRouter(tags=["aviation · boarding"])


@router.get(
    "/airports/{key}/board",
    summary="按机场当地教学日期查询计划进出港动态",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def board(
    user: CurrentUser, key: int, day: date, direction: Direction = "departures"
) -> AirportBoard:
    return use_cases.board(user, key, day, direction)
