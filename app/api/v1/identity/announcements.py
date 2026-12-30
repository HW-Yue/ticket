from fastapi import APIRouter

from app.api.deps import AirlineUser, CurrentUser
from app.application.identity import announcements as use_cases
from app.schemas.identity.announcements import Announcement
from app.schemas.identity.responses import News
from app.schemas.shared import IdResult

router = APIRouter(prefix="/announcements", tags=["identity · announcements"])


@router.get(
    "",
    summary="按账号角色查看公告",
    openapi_extra={"x-stage": "预览", "x-access": "登录"},
)
def visible(user: CurrentUser) -> list[News]:
    return use_cases.visible(user)


@router.get(
    "/{key}",
    summary="查看公告详情",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def detail(key: int, user: CurrentUser) -> News:
    return use_cases.detail(key, user)


@router.post(
    "",
    status_code=201,
    summary="创建公告或草稿",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def create(data: Announcement, user: AirlineUser) -> IdResult:
    return use_cases.create(data, user)


@router.put(
    "/{key}",
    summary="修改内容、接收对象或发布状态",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def edit(key: int, data: Announcement, user: AirlineUser) -> IdResult:
    return use_cases.edit(key, data, user)


@router.delete(
    "/{key}",
    summary="删除公告",
    openapi_extra={"x-stage": "待实现", "x-access": "航空公司管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def remove(key: int, user: AirlineUser) -> IdResult:
    return use_cases.remove(key, user)
