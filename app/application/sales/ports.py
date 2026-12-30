from typing import Protocol
from uuid import UUID

from app.domain.sales.models import Order, OrderState


class OrderOperations(Protocol):
    def lock(self, key: int) -> Order: ...
    def transition(
        self, key: int, expected: OrderState, target: OrderState, paid: int
    ) -> Order:
        """在同一事务校验旧状态、修改金额并登记事件。"""
        ...

    def replace_for_change(
        self, key: int, flight: int, amount: int, paid: int, request_id: UUID
    ) -> Order:
        """保留原单，创建可追溯的改签新单。"""
        ...
