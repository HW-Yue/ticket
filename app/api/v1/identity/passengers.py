from fastapi import APIRouter, HTTPException, Query

from app.api.deps import AgencyUser
from app.application.identity import passengers as use_cases
from app.domain.identity.rules import InvalidIdentity
from app.schemas.identity.contracts import ProfileCreate
from app.schemas.identity.passengers import ProfileUpdate
from app.schemas.identity.responses import Profile, RecentTraveler
from app.schemas.shared import IdResult

from .deps import OrderStore, ProfileStore

router = APIRouter(tags=["identity · passengers"])


@router.get(
    "/passengers",
    summary="查询本店最近经办的旅客",
    openapi_extra={"x-stage": "可用", "x-access": "旅行社管理员"},
)
def recent(store: OrderStore, user: AgencyUser) -> list[RecentTraveler]:
    return use_cases.recent(user, store)


@router.get(
    "/profiles",
    summary="按姓名、单位或证件尾号搜索本店档案",
    openapi_extra={"x-stage": "可用", "x-access": "旅行社管理员"},
)
def profiles(
    store: ProfileStore, user: AgencyUser, q: str = Query("", max_length=80)
) -> list[Profile]:
    return use_cases.profiles(user, q, store)


@router.post(
    "/profiles",
    status_code=201,
    summary="新建旅客档案",
    openapi_extra={"x-stage": "可用", "x-access": "旅行社管理员"},
)
def create(store: ProfileStore, data: ProfileCreate, user: AgencyUser) -> IdResult:
    try:
        return use_cases.create(data, user, store)
    except InvalidIdentity as exc:
        raise HTTPException(422, str(exc)) from exc
    except use_cases.ProfileExists as exc:
        raise HTTPException(409, str(exc)) from exc


@router.post(
    "/profiles/from-order/{key}",
    status_code=201,
    summary="将本店历史旅客存入档案",
    openapi_extra={"x-stage": "可用", "x-access": "旅行社管理员"},
)
def from_order(
    key: int, store: ProfileStore, orders: OrderStore, user: AgencyUser
) -> IdResult:
    return use_cases.from_order(key, user, store, orders)


@router.get(
    "/profiles/{key}",
    summary="查看旅客档案",
    openapi_extra={"x-stage": "可用", "x-access": "旅行社管理员"},
)
def detail(store: ProfileStore, key: int, user: AgencyUser) -> Profile:
    return use_cases.detail(key, user, store)


@router.put(
    "/profiles/{key}",
    summary="更新旅客档案，省略证件号时保留原证件",
    openapi_extra={"x-stage": "可用", "x-access": "旅行社管理员"},
)
def edit(
    store: ProfileStore, key: int, data: ProfileUpdate, user: AgencyUser
) -> IdResult:
    try:
        return use_cases.edit(key, data, user, store)
    except InvalidIdentity as exc:
        raise HTTPException(422, str(exc)) from exc
    except use_cases.ProfileExists as exc:
        raise HTTPException(409, str(exc)) from exc


@router.delete(
    "/profiles/{key}",
    summary="删除档案并保留订单快照",
    openapi_extra={"x-stage": "可用", "x-access": "旅行社管理员"},
)
def remove(store: ProfileStore, key: int, user: AgencyUser) -> IdResult:
    return use_cases.remove(key, user, store)
