from fastapi import APIRouter, Query

from app.api.deps import AirlineUser, Buyer, CurrentUser
from app.application.identity import support as use_cases
from app.schemas.identity.support import (
    CaseDetails,
    CasePage,
    Inbox,
    MarkRead,
    NewCase,
    Priority,
    QueueStats,
    ReadCount,
    Reply,
    Status,
    Topic,
    Triage,
)
from app.schemas.shared import MessageState

router = APIRouter(tags=["identity · support"])


@router.get(
    "/messages",
    summary="按订单状态和已读情况翻阅消息",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def messages(
    user: CurrentUser,
    booking: int | None = Query(None, ge=1),
    before: int | None = Query(None, gt=0),
    size: int = Query(20, ge=1, le=100),
    unread: bool = False,
    state: MessageState | None = None,
) -> Inbox:
    return use_cases.messages(user, booking, before, size, unread, state)


@router.post(
    "/messages/read",
    summary="按消息编号批量标记已读",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def read_through(user: CurrentUser, data: MarkRead) -> ReadCount:
    return use_cases.read_through(user, data)


@router.post(
    "/messages/{key}/read",
    summary="确认单条消息，不影响其他账号",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def read_one(user: CurrentUser, key: int) -> ReadCount:
    return use_cases.read_one(user, key)


@router.get(
    "/cases",
    summary="按订单、主题、优先级和办理状态查询工单",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def cases(
    user: CurrentUser,
    state: Status | None = None,
    topic: Topic | None = None,
    priority: Priority | None = None,
    booking: int | None = Query(None, ge=1),
    page: int = Query(1, ge=1, le=100000),
    size: int = Query(20, ge=1, le=100),
) -> CasePage:
    return use_cases.cases(user, state, topic, priority, booking, page, size)


@router.post(
    "/cases",
    status_code=201,
    summary="旅客或经办门店为订单发起咨询",
    openapi_extra={"x-stage": "待实现", "x-access": "旅客或旅行社管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def create(user: Buyer, data: NewCase) -> CaseDetails:
    return use_cases.create(user, data)


@router.get(
    "/cases/overview",
    summary="统计各类工单的待办量及最早等待时间",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def overview(user: AirlineUser) -> list[QueueStats]:
    return use_cases.overview(user)


@router.get(
    "/cases/{key}",
    summary="查看工单与完整沟通记录",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def detail(user: CurrentUser, key: int) -> CaseDetails:
    return use_cases.detail(user, key)


@router.post(
    "/cases/{key}/reply",
    summary="追加问题或回复，转交另一方处理",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def reply(user: CurrentUser, key: int, data: Reply) -> CaseDetails:
    return use_cases.reply(user, key, data)


@router.put(
    "/cases/{key}/priority",
    summary="航司调整处理优先级",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def priority(user: AirlineUser, key: int, data: Triage) -> CaseDetails:
    return use_cases.priority(user, key, data)


@router.post(
    "/cases/{key}/resolve",
    summary="航司提交处理结果，等待发起人确认",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def resolve(user: AirlineUser, key: int, data: Reply) -> CaseDetails:
    return use_cases.resolve(user, key, data)


@router.post(
    "/cases/{key}/reopen",
    summary="发起人说明原因，重新提交处理",
    openapi_extra={"x-stage": "待实现", "x-access": "旅客或旅行社管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def reopen(user: Buyer, key: int, data: Reply) -> CaseDetails:
    return use_cases.reopen(user, key, data)


@router.post(
    "/cases/{key}/close",
    summary="发起人确认结果或主动结单",
    openapi_extra={"x-stage": "待实现", "x-access": "旅客或旅行社管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def close(user: Buyer, key: int, revision: int = Query(ge=1)) -> CaseDetails:
    return use_cases.close(user, key, revision)
