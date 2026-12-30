from fastapi import APIRouter, Query

from app.api.deps import Buyer
from app.application.sales import tasks as use_cases
from app.schemas.sales.tasks import TaskList, TaskType, Urgency

router = APIRouter(tags=["sales · tasks"])


@router.get(
    "/journeys/tasks",
    summary="旅客与门店按处理期限查询行程待办",
    openapi_extra={"x-stage": "待实现", "x-access": "旅客或旅行社管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def pending(
    user: Buyer,
    kind: TaskType | None = None,
    urgency: Urgency | None = None,
    page: int = Query(1, ge=1, le=100000),
    size: int = Query(20, ge=1, le=100),
) -> TaskList:
    return use_cases.pending(user, kind, urgency, page, size)
