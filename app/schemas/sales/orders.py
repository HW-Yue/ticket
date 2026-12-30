from uuid import UUID

from pydantic import (
    PositiveInt,
)

from app.schemas.identity.contracts import ProfileCreate
from app.schemas.shared import Form


class BookingRequest(Form):
    flight: PositiveInt
    request_id: UUID


class Booking(BookingRequest, ProfileCreate):
    """自助预订或旅行社手动录入旅客。"""


class ProfileBooking(BookingRequest):
    """门店使用本社保存的证件摘要预订。"""

    profile_id: PositiveInt


class Proof(Form):
    number: str
    notice: str
    bill: str


class QuotedBooking(Booking):
    quote: str | None = None


class QuotedProfileBooking(ProfileBooking):
    quote: str | None = None
