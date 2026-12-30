from typing import Protocol
from uuid import UUID

from app.domain.shared import Repository

from .models import Order, OrderEvent, SeatChoice, Ticket


class OrderRepository(Repository[Order], Protocol):
    def by_request(self, account: str, request_id: UUID) -> Order | None: ...


class TicketRepository(Repository[Ticket], Protocol):
    def by_booking(self, booking: int) -> Ticket | None: ...


class SeatRepository(Repository[SeatChoice], Protocol):
    def by_flight(self, flight: int) -> list[SeatChoice]: ...
    def by_booking(self, booking: int) -> SeatChoice | None: ...


class EventRepository(Protocol):
    def append(self, event: OrderEvent) -> None: ...
    def history(self, booking: int) -> list[OrderEvent]: ...
