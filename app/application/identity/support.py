from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.identity.support import (
    CaseDetails,
    CasePage,
    Inbox,
    MarkRead,
    NewCase,
    Priority,
    QueueStats,
    ReadCount,
    Reply,
    Status,
    Topic,
    Triage,
)
from app.schemas.shared import MessageState


def messages(
    user: Actor,
    booking: int | None,
    before: int | None,
    size: int,
    unread: bool,
    state: MessageState | None,
) -> Inbox:
    raise PendingUseCase("identity.support.messages")


def read_through(user: Actor, data: MarkRead) -> ReadCount:
    raise PendingUseCase("identity.support.read_through")


def read_one(user: Actor, key: int) -> ReadCount:
    raise PendingUseCase("identity.support.read_one")


def cases(
    user: Actor,
    state: Status | None,
    topic: Topic | None,
    priority: Priority | None,
    booking: int | None,
    page: int,
    size: int,
) -> CasePage:
    raise PendingUseCase("identity.support.cases")


def create(user: Actor, data: NewCase) -> CaseDetails:
    raise PendingUseCase("identity.support.create")


def overview(user: Actor) -> list[QueueStats]:
    raise PendingUseCase("identity.support.overview")


def detail(user: Actor, key: int) -> CaseDetails:
    raise PendingUseCase("identity.support.detail")


def reply(user: Actor, key: int, data: Reply) -> CaseDetails:
    raise PendingUseCase("identity.support.reply")


def priority(user: Actor, key: int, data: Triage) -> CaseDetails:
    raise PendingUseCase("identity.support.priority")


def resolve(user: Actor, key: int, data: Reply) -> CaseDetails:
    raise PendingUseCase("identity.support.resolve")


def reopen(user: Actor, key: int, data: Reply) -> CaseDetails:
    raise PendingUseCase("identity.support.reopen")


def close(user: Actor, key: int, revision: int) -> CaseDetails:
    raise PendingUseCase("identity.support.close")
