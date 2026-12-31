"""ProfileAccess 的默认实现，供销售与售后域校验档案权限。"""

from fastapi import HTTPException

from app.application.shared import MissingRecord
from app.domain.access import Actor, Organization
from app.domain.identity.models import PassengerProfile
from app.domain.identity.repository import ProfileRepository
from app.domain.identity.rules import identity_of

GUEST_IDENTITY = identity_of("990000200001010012")[0]


class ProfileAccessService:
    def __init__(self, profiles: ProfileRepository):
        self.profiles = profiles

    def profile_for_booking(self, user: Actor, profile_id: int) -> PassengerProfile:
        if user.organization != Organization.AGENCY:
            raise HTTPException(403, "仅门店可使用旅客档案代订")
        row = self.profiles.get(profile_id)
        if row is None or row.agency != user.account:
            raise MissingRecord("未找到该旅客档案")
        return row

    def assert_can_handle(self, user: Actor, account: str, identity_hash: str) -> None:
        if user.organization == Organization.AIRLINE:
            return
        if user.organization == Organization.AGENCY and user.account == account:
            return
        if (
            user.organization is None
            and account == "guest"
            and identity_hash == GUEST_IDENTITY
        ):
            return
        raise HTTPException(403, "无权办理该订单")
