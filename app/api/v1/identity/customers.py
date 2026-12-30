from fastapi import APIRouter, Query

from app.api.deps import AgencyUser
from app.application.identity import customers as use_cases
from app.schemas.identity.customers import CustomerSummary

router = APIRouter(tags=["identity · customers"])


@router.get(
    "/agency/customers",
    summary="按本店旅客档案汇总当前行程及退款余额",
    openapi_extra={"x-stage": "待实现", "x-access": "旅行社管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def summary(
    user: AgencyUser,
    q: str = Query("", max_length=80),
    page: int = Query(1, ge=1, le=100000),
    size: int = Query(20, ge=1, le=100),
) -> CustomerSummary:
    return use_cases.summary(user, q, page, size)
