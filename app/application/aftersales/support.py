from app.application.shared import PendingUseCase
from app.domain.identity.models import Actor
from app.schemas.support import (
    CaseDetails,
    CasePage,
    Inbox,
    MarkRead,
    MessageState,
    NewCase,
    Priority,
    QueueStats,
    ReadCount,
    Reply,
    Status,
    Topic,
    Triage,
)


def messages(
    user: Actor,
    booking: int | None,
    before: int | None,
    size: int,
    unread: bool,
    state: MessageState | None,
) -> Inbox:
    raise PendingUseCase("aftersales.support.messages")


def read_through(user: Actor, data: MarkRead) -> ReadCount:
    raise PendingUseCase("aftersales.support.read_through")


def read_one(user: Actor, key: int) -> ReadCount:
    raise PendingUseCase("aftersales.support.read_one")


def cases(
    user: Actor,
    state: Status | None,
    topic: Topic | None,
    priority: Priority | None,
    booking: int | None,
    page: int,
    size: int,
) -> CasePage:
    raise PendingUseCase("aftersales.support.cases")


def create(user: Actor, data: NewCase) -> CaseDetails:
    raise PendingUseCase("aftersales.support.create")


def overview(user: Actor) -> list[QueueStats]:
    raise PendingUseCase("aftersales.support.overview")


def detail(user: Actor, key: int) -> CaseDetails:
    raise PendingUseCase("aftersales.support.detail")


def reply(user: Actor, key: int, data: Reply) -> CaseDetails:
    raise PendingUseCase("aftersales.support.reply")


def priority(user: Actor, key: int, data: Triage) -> CaseDetails:
    raise PendingUseCase("aftersales.support.priority")


def resolve(user: Actor, key: int, data: Reply) -> CaseDetails:
    raise PendingUseCase("aftersales.support.resolve")


def reopen(user: Actor, key: int, data: Reply) -> CaseDetails:
    raise PendingUseCase("aftersales.support.reopen")


def close(user: Actor, key: int, revision: int) -> CaseDetails:
    raise PendingUseCase("aftersales.support.close")
