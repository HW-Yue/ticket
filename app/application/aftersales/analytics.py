from datetime import date

from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.aftersales.analytics import (
    ActivityPage,
    AuditSummary,
    Channel,
    ChannelMetrics,
    FlightAudit,
    Group,
    Manifest,
    RefundQueue,
    RouteMetrics,
    Settlement,
    Statement,
)
from app.schemas.shared import MessageState


def cash(
    user: Actor, start: date, end: date, dimension: Group, channel: Channel | None
) -> Statement:
    raise PendingUseCase("aftersales.analytics.cash")


def routes(user: Actor, start: date, end: date) -> list[RouteMetrics]:
    raise PendingUseCase("aftersales.analytics.routes")


def channels(user: Actor, start: date, end: date) -> list[ChannelMetrics]:
    raise PendingUseCase("aftersales.analytics.channels")


def refunds(user: Actor, channel: Channel | None, page: int, size: int) -> RefundQueue:
    raise PendingUseCase("aftersales.analytics.refunds")


def activities(
    user: Actor,
    actor: str | None,
    flight: int | None,
    state: MessageState | None,
    before: int | None,
    size: int,
) -> ActivityPage:
    raise PendingUseCase("aftersales.analytics.activities")


def reconcile(user: Actor) -> AuditSummary:
    raise PendingUseCase("aftersales.analytics.reconcile")


def inventory(user: Actor, key: int) -> FlightAudit:
    raise PendingUseCase("aftersales.analytics.inventory")


def settlement(user: Actor, key: int) -> Settlement:
    raise PendingUseCase("aftersales.analytics.settlement")


def manifest(user: Actor, key: int) -> Manifest:
    raise PendingUseCase("aftersales.analytics.manifest")


def store_cash(user: Actor, start: date, end: date, dimension: Group) -> Statement:
    raise PendingUseCase("aftersales.analytics.store_cash")


def store_metrics(user: Actor, start: date, end: date) -> list[ChannelMetrics]:
    raise PendingUseCase("aftersales.analytics.store_metrics")


def store_refunds(user: Actor, page: int, size: int) -> RefundQueue:
    raise PendingUseCase("aftersales.analytics.store_refunds")
