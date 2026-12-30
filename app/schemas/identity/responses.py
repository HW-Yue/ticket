from datetime import datetime

from pydantic import (
    BaseModel,
    Field,
    PositiveInt,
)

from app.schemas.identity.announcements import Announcement


class Session(BaseModel):
    account: str
    role: str
    token: str = Field(description="仅用于当前教学会话的 Bearer 令牌")


class Logout(BaseModel):
    ok: bool


class RecentTraveler(BaseModel):
    id: PositiveInt
    passenger: str
    sex: str
    company: str
    last4: str


class Profile(RecentTraveler):
    updated_at: datetime


class News(Announcement):
    id: PositiveInt
    updated_at: datetime
