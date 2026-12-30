from typing import Protocol

from app.domain.access import Actor
from app.domain.identity.models import PassengerProfile


class ProfileAccess(Protocol):
    def profile_for_booking(self, user: Actor, profile_id: int) -> PassengerProfile:
        """仅可返回当前门店可代订的档案。"""
        ...

    def assert_can_handle(self, user: Actor, account: str, identity_hash: str) -> None:
        """越权抛出业务异常。只读可见性不能授权写入。"""
        ...
