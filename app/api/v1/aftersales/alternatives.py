from datetime import date

from fastapi import APIRouter

from app.api.deps import CurrentUser
from app.application.aftersales import alternatives as use_cases
from app.schemas.aftersales.alternatives import Options

router = APIRouter(tags=["aftersales · alternatives"])


@router.get(
    "/orders/{key}/alternatives",
    summary="改签前试算各班次的补款、退差和尾款",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def alternatives(user: CurrentUser, key: int, day: date | None = None) -> Options:
    return use_cases.alternatives(user, key, day)
