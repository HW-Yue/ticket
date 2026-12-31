from fastapi import APIRouter

from app.api.deps import AirlineUser, CurrentUser
from app.application.identity import announcements as use_cases
from app.schemas.identity.announcements import Announcement
from app.schemas.identity.responses import News
from app.schemas.shared import IdResult

from .deps import AnnouncementStore

router = APIRouter(prefix="/announcements", tags=["identity · announcements"])


@router.get(
    "",
    summary="按账号角色查看公告",
    openapi_extra={"x-stage": "可用", "x-access": "登录"},
)
def visible(store: AnnouncementStore, user: CurrentUser) -> list[News]:
    return use_cases.visible(user, store)


@router.get(
    "/{key}",
    summary="查看公告详情",
    openapi_extra={"x-stage": "可用", "x-access": "登录"},
)
def detail(store: AnnouncementStore, key: int, user: CurrentUser) -> News:
    return use_cases.detail(key, user, store)


@router.post(
    "",
    status_code=201,
    summary="创建公告或草稿",
    openapi_extra={"x-stage": "可用", "x-access": "航空公司管理员"},
)
def create(store: AnnouncementStore, data: Announcement, user: AirlineUser) -> IdResult:
    return use_cases.create(data, user, store)


@router.put(
    "/{key}",
    summary="修改内容、接收对象或发布状态",
    openapi_extra={"x-stage": "可用", "x-access": "航空公司管理员"},
)
def edit(
    store: AnnouncementStore, key: int, data: Announcement, user: AirlineUser
) -> IdResult:
    return use_cases.edit(key, data, user, store)


@router.delete(
    "/{key}",
    summary="删除公告",
    openapi_extra={"x-stage": "可用", "x-access": "航空公司管理员"},
)
def remove(store: AnnouncementStore, key: int, user: AirlineUser) -> IdResult:
    return use_cases.remove(key, user, store)
