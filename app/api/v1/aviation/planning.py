from fastapi import APIRouter

from app.api.deps import CurrentUser
from app.application.aviation import planning as use_cases
from app.schemas.planning import FareCalendar, JourneySearch, OfferPage

from .deps import FlightStore

router = APIRouter(tags=["aviation · planning"])


@router.post(
    "/journeys/search",
    summary="按时段、价格、同行人数检索直飞班次",
    openapi_extra={"x-stage": "预览", "x-access": "登录"},
)
def search(repo: FlightStore, user: CurrentUser, data: JourneySearch) -> OfferPage:
    return use_cases.search(repo, user, data)


@router.post(
    "/journeys/calendar",
    summary="生成低价日历，保留无班次和售罄日期",
    openapi_extra={"x-stage": "待实现", "x-access": "登录"},
    responses={501: {"description": "待实现，未执行操作"}},
)
def calendar(user: CurrentUser, data: JourneySearch) -> FareCalendar:
    return use_cases.calendar(user, data)
