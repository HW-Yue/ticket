from fastapi import APIRouter, Query

from app.api.deps import AgencyUser
from app.application.identity import passengers as use_cases
from app.schemas.identity.contracts import ProfileCreate
from app.schemas.identity.passengers import ProfileUpdate
from app.schemas.identity.responses import Profile, RecentTraveler
from app.schemas.shared import IdResult

router = APIRouter(tags=["identity · passengers"])


@router.get(
    "/passengers",
    summary="查询本店最近经办的旅客",
    openapi_extra={"x-stage": "预览", "x-access": "旅行社管理员"},
)
def recent(user: AgencyUser) -> list[RecentTraveler]:
    return use_cases.recent(user)


@router.get(
    "/profiles",
    summary="按姓名、单位或证件尾号搜索本店档案",
    openapi_extra={"x-stage": "预览", "x-access": "旅行社管理员"},
)
def profiles(user: AgencyUser, q: str = Query("", max_length=80)) -> list[Profile]:
    return use_cases.profiles(user, q)


@router.post(
    "/profiles",
    status_code=201,
    summary="新建旅客档案",
    openapi_extra={"x-stage": "待实现", "x-access": "旅行社管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def create(data: ProfileCreate, user: AgencyUser) -> IdResult:
    return use_cases.create(data, user)


@router.post(
    "/profiles/from-order/{key}",
    status_code=201,
    summary="将本店历史旅客存入档案",
    openapi_extra={"x-stage": "待实现", "x-access": "旅行社管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def from_order(key: int, user: AgencyUser) -> IdResult:
    return use_cases.from_order(key, user)


@router.get(
    "/profiles/{key}",
    summary="查看旅客档案",
    openapi_extra={"x-stage": "待实现", "x-access": "旅行社管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def detail(key: int, user: AgencyUser) -> Profile:
    return use_cases.detail(key, user)


@router.put(
    "/profiles/{key}",
    summary="更新旅客档案，省略证件号时保留原证件",
    openapi_extra={"x-stage": "待实现", "x-access": "旅行社管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def edit(key: int, data: ProfileUpdate, user: AgencyUser) -> IdResult:
    return use_cases.edit(key, data, user)


@router.delete(
    "/profiles/{key}",
    summary="删除档案并保留订单快照",
    openapi_extra={"x-stage": "待实现", "x-access": "旅行社管理员"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def remove(key: int, user: AgencyUser) -> IdResult:
    return use_cases.remove(key, user)
