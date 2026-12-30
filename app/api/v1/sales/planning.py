from datetime import date

from fastapi import APIRouter, Query

from app.api.catalog import CatalogReader
from app.api.deps import CurrentUser
from app.application.sales import planning as use_cases
from app.schemas.sales.planning import FareCalendar, JourneySearch, OfferPage, Transfer

router = APIRouter(tags=["sales · planning"])


@router.post(
    "/journeys/search",
    summary="按时段、价格、同行人数检索直飞班次",
    openapi_extra={"x-stage": "预览", "x-access": "登录"},
)
def search(repo: CatalogReader, user: CurrentUser, data: JourneySearch) -> OfferPage:
    return use_cases.search(repo, user, data)


@router.post(
    "/journeys/calendar",
    summary="生成低价日历，保留无班次和售罄日期",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def calendar(user: CurrentUser, data: JourneySearch) -> FareCalendar:
    return use_cases.calendar(user, data)


@router.get(
    "/transfers",
    summary="按总票价查同机场一次中转方案，分段购票",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def transfers(
    user: CurrentUser,
    day: date,
    origin: str = Query(min_length=1, max_length=30),
    destination: str = Query(min_length=1, max_length=30),
    max_wait: int = Query(360, ge=15, le=1440),
) -> list[Transfer]:
    return use_cases.transfers(user, day, origin, destination, max_wait)
