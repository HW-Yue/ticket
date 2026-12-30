"""单进程教学收银台。无外部支付、库存写入或持久化。"""

from datetime import datetime, timedelta, timezone
from hashlib import sha256
from threading import RLock
from uuid import UUID

from app.application.aviation.ports import FlightCatalog
from app.application.shared import MissingRecord
from app.domain.access import Actor, Organization
from app.schemas.sales.orders import Proof, QuotedBooking
from app.schemas.sales.responses import Event, JourneyDetails
from app.schemas.shared import IdResult, Movement


class CheckoutError(Exception):
    pass


def now():
    return datetime.now(timezone(timedelta(hours=8))).replace(tzinfo=None)


def digest(text: str) -> bytes:
    return sha256(text.encode()).digest()


class MockCheckout:
    def __init__(self):
        self.lock = RLock()
        self.rows: dict[int, JourneyDetails] = {}
        self.requests: dict[tuple[str, UUID], tuple[bytes, int]] = {}
        self.proofs: dict[int, bytes] = {}

    def reserve(
        self, data: QuotedBooking, user: Actor, catalog: FlightCatalog
    ) -> IdResult:
        token = (user.account, data.request_id)
        fingerprint = digest(data.model_dump_json())
        with self.lock:
            if token in self.requests:
                original, key = self.requests[token]
                if fingerprint != original:
                    raise CheckoutError("同一请求号的预订信息不一致")
                return IdResult(id=key)
            if len(data.number) < 4:
                raise CheckoutError("请输入演示证件号")
            f = catalog.get(data.flight)
            if (
                not f
                or not f.available
                or (data.quote is not None and data.quote != f.quote)
            ):
                raise CheckoutError("班次不可用或报价已变化，请重新查询")
            key = len(self.rows) + 1
            created = now()
            self.rows[key] = JourneyDetails(
                id=key,
                agency=user.account,
                flight=f.id,
                passenger=data.passenger,
                last4=data.number[-4:],
                state="NEW",
                amount=f.price,
                paid=0,
                deadline=created + timedelta(minutes=15),
                previous_id=None,
                code=f.code,
                departure=f.departure,
                origin=f.origin,
                destination=f.destination,
                arrival=f.arrival,
                history=[],
                settled=0,
                readonly=False,
                events=[
                    Event(
                        booking=key,
                        actor=user.account,
                        action="模拟预订",
                        state="NEW",
                        created=created,
                    )
                ],
                payments=[],
            )
            self.requests[token] = (fingerprint, key)
            self.proofs[key] = digest(data.number)
            return IdResult(id=key)

    def _visible(self, row: JourneyDetails, user: Actor) -> bool:
        return (
            user.organization == Organization.AIRLINE
            or user.account == row.agency
            or (user.account == "agency" and row.agency == "guest")
        )

    def orders(self, user: Actor):
        with self.lock:
            return [
                self.detail(key, user)
                for key, row in reversed(self.rows.items())
                if self._visible(row, user)
            ]

    def detail(self, key: int, user: Actor) -> JourneyDetails:
        with self.lock:
            row = self.rows.get(key)
            if not row or not self._visible(row, user):
                raise MissingRecord("未找到该订单")
            return row.model_copy(
                deep=True,
                update={
                    "readonly": user.account != row.agency
                    and user.organization != Organization.AIRLINE
                },
            )

    def pay(self, key: int, user: Actor, proof: Proof | None = None) -> IdResult:
        with self.lock:
            row = self.detail(key, user)
            if row.readonly:
                raise MissingRecord("无权办理该订单")
            if proof is None:
                if row.state in ("HELD", "ISSUED"):
                    return IdResult(id=key)
                if row.state != "NEW" or now() > row.deadline:
                    raise CheckoutError("订单不在定金支付期内")
                amount = (row.amount + 4) // 5
                row.state = "HELD"
                row.notice = f"MOCK-N{key}"
                row.bill = f"MOCK-B{key}"
                kind = "模拟定金"
            else:
                if (
                    user.organization != Organization.AIRLINE
                    or digest(proof.number) != self.proofs[key]
                    or proof.notice != row.notice
                    or proof.bill != row.bill
                ):
                    raise CheckoutError("取票身份或凭证不匹配")
                if row.state == "ISSUED":
                    return IdResult(id=key)
                if row.state != "HELD":
                    raise CheckoutError("请先支付定金")
                amount = row.amount - row.paid
                row.state = "ISSUED"
                row.ticket = f"MOCK-T{key}"
                row.invoice = f"MOCK-I{key}"
                kind = "模拟尾款"
            row.paid += amount
            row.settled = row.paid
            created = now()
            row.payments = [
                *(row.payments or []),
                Movement(
                    id=key * 2 + int(proof is not None),
                    booking=key,
                    kind=kind,
                    amount=amount,
                    created=created,
                ),
            ]
            row.events = [
                *(row.events or []),
                Event(
                    booking=key,
                    actor=user.account,
                    action=kind + "支付成功",
                    state=row.state,
                    created=created,
                ),
            ]
            self.rows[key] = row
            return IdResult(id=key)


checkout = MockCheckout()
