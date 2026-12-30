from typing import Protocol
from uuid import UUID


class Accounting(Protocol):
    def record(self, booking: int, kind: str, amount: int, request_id: UUID) -> None:
        """正数收款、负数退款、零为无差额。同一请求不能重复记账。"""
        ...

    def chain_balance(self, booking: int) -> int:
        """汇总该订单及历次改签原单的净收款。"""
        ...
