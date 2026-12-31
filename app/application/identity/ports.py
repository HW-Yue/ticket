"""identity 域对外提供和依赖的协议。"""

from typing import Protocol

from app.domain.access import Actor
from app.domain.identity.models import (
    BookingTrip,
    OrderNotice,
    PassengerProfile,
    TravelerSnapshot,
)


class ProfileAccess(Protocol):
    def profile_for_booking(self, user: Actor, profile_id: int) -> PassengerProfile:
        """仅可返回当前门店可代订的档案。"""
        ...

    def assert_can_handle(self, user: Actor, account: str, identity_hash: str) -> None:
        """越权抛出业务异常。只读可见性不能授权写入。"""
        ...


class OrderDirectory(Protocol):
    """销售与售后域提供的订单只读投影。"""

    def recent_travelers(self, agency: str) -> list[TravelerSnapshot]:
        """本店最近经办过的旅客快照，按订单号倒序。"""
        ...

    def traveler_from_order(self, key: int) -> TravelerSnapshot | None:
        """按订单号读取旅客快照，供历史订单导入档案。"""
        ...

    def store_trips(self, agency: str) -> list[BookingTrip]:
        """本店代订订单的行程与资金摘要。"""
        ...

    def booking_account(self, booking: int) -> str | None:
        """订单归属账号，用于校验咨询工单的发起权限。"""
        ...


class NotificationFeed(Protocol):
    """销售与售后域确认后的业务事件通知，只读。"""

    def notices(self) -> list[OrderNotice]: ...
