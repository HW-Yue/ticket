from fastapi import APIRouter

from app.api.deps import CurrentUser
from app.application.aftersales import changes as use_cases
from app.schemas.operations import IdResult

router = APIRouter(prefix="/orders", tags=["aftersales · changes"])


@router.post(
    "/{key}/change/{target}",
    summary="同航线改签或航班取消后免费换班",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def change(
    key: int, target: int, user: CurrentUser, quote: str | None = None
) -> IdResult:
    return use_cases.change(key, target, user, quote)
