from collections import defaultdict
from dataclasses import replace
from datetime import datetime

from app.application.identity.clock import now
from app.application.identity.ports import NotificationFeed, OrderDirectory
from app.application.shared import MissingRecord
from app.domain.access import Actor, Organization
from app.domain.identity.models import CaseEntry, CaseState, MessageReceipt, ServiceCase
from app.domain.identity.repository import (
    CaseEntryRepository,
    CaseRepository,
    ReceiptRepository,
)
from app.domain.shared import VersionConflict
from app.schemas.identity.support import (
    Case,
    CaseDetails,
    CasePage,
    Entry,
    Inbox,
    MarkRead,
    NewCase,
    Notification,
    Priority,
    QueueStats,
    ReadCount,
    Reply,
    Status,
    Topic,
    Triage,
)
from app.schemas.shared import MessageState

TOPICS: tuple[Topic, ...] = ("BOOKING", "PAYMENT", "CHANGE", "REFUND", "OTHER")


class CaseConflict(Exception):
    """工单当前状态不允许该操作。"""


def _notice_visible(user: Actor, notice) -> bool:
    if user.organization == Organization.AIRLINE:
        return True
    if user.organization == Organization.AGENCY:
        return notice.account == user.account or (
            user.account == "agency" and notice.account == "guest"
        )
    return notice.account == user.account


def _case_view(row: ServiceCase) -> Case:
    created = row.created or now()
    return Case(
        id=row.id,
        booking=row.booking,
        owner=row.owner,
        topic=row.topic,
        subject=row.subject,
        priority=row.priority,
        state=row.state.value,
        created=created,
        updated=row.updated or created,
        revision=row.revision,
    )


def _entry_view(row: CaseEntry) -> Entry:
    return Entry(
        id=row.id,
        actor=row.actor,
        content=row.content,
        state=row.state.value,
        created=row.created or now(),
    )


def _details(row: ServiceCase, entries: CaseEntryRepository) -> CaseDetails:
    return CaseDetails(
        **_case_view(row).model_dump(),
        entries=[_entry_view(entry) for entry in entries.by_case(row.id)],
    )


def _visible_case(cases: CaseRepository, key: int, user: Actor) -> ServiceCase:
    row = cases.get(key)
    if row is None or (
        user.organization != Organization.AIRLINE and row.owner != user.account
    ):
        raise MissingRecord("未找到该工单")
    return row


def _add_entry(
    entries: CaseEntryRepository,
    case: ServiceCase,
    actor: str,
    content: str,
    state: CaseState,
    created,
) -> None:
    entries.save(
        CaseEntry(
            id=0,
            case_id=case.id,
            actor=actor,
            content=content,
            state=state,
            created=created,
        )
    )


def _advance(
    cases: CaseRepository,
    entries: CaseEntryRepository,
    case: ServiceCase,
    *,
    state: CaseState,
    content: str,
    actor: str,
    priority: str | None = None,
) -> CaseDetails:
    current = now()
    changes = {"state": state, "updated": current}
    if priority is not None:
        changes["priority"] = priority
    saved = cases.save(replace(case, **changes))
    if content:
        _add_entry(entries, saved, actor, content, state, current)
    return _details(saved, entries)


def messages(
    user: Actor,
    booking: int | None,
    before: int | None,
    size: int,
    unread: bool,
    state: MessageState | None,
    feed: NotificationFeed,
    receipts: ReceiptRepository,
) -> Inbox:
    visible = [notice for notice in feed.notices() if _notice_visible(user, notice)]
    if booking is not None:
        visible = [notice for notice in visible if notice.booking == booking]
    if state is not None:
        visible = [notice for notice in visible if notice.state == state]
    seen = receipts.seen_receipts(user.account)
    unread_count = sum(1 for notice in visible if notice.id not in seen)
    items = (
        [notice for notice in visible if notice.id not in seen] if unread else visible
    )
    if before is not None:
        items = [notice for notice in items if notice.id < before]
    items.sort(key=lambda notice: notice.id, reverse=True)
    page = items[:size]
    next_before = page[-1].id if len(items) > size and page else None
    return Inbox(
        items=[
            Notification(
                id=notice.id,
                booking=notice.booking,
                code=notice.code,
                departure=notice.departure,
                action=notice.action,
                state=notice.state,
                created=notice.created,
                seen=seen[notice.id].seen if notice.id in seen else None,
                message=notice.message,
            )
            for notice in page
        ],
        next_before=next_before,
        unread=unread_count,
    )


def read_through(
    user: Actor,
    data: MarkRead,
    feed: NotificationFeed,
    receipts: ReceiptRepository,
) -> ReadCount:
    visible = [notice for notice in feed.notices() if _notice_visible(user, notice)]
    targets = [
        notice
        for notice in visible
        if notice.id <= data.through
        and (data.booking is None or notice.booking == data.booking)
    ]
    seen = receipts.seen_receipts(user.account)
    changed = 0
    for notice in targets:
        if notice.id in seen:
            continue
        if receipts.mark_read(
            MessageReceipt(id=0, account=user.account, event_id=notice.id, seen=now())
        ):
            changed += 1
    seen = receipts.seen_receipts(user.account)
    return ReadCount(
        changed=changed,
        unread=sum(1 for notice in visible if notice.id not in seen),
    )


def read_one(
    user: Actor,
    key: int,
    feed: NotificationFeed,
    receipts: ReceiptRepository,
) -> ReadCount:
    visible = {
        notice.id: notice for notice in feed.notices() if _notice_visible(user, notice)
    }
    if key not in visible:
        raise MissingRecord("未找到该消息")
    seen = receipts.seen_receipts(user.account)
    changed = 0
    if key not in seen and receipts.mark_read(
        MessageReceipt(id=0, account=user.account, event_id=key, seen=now())
    ):
        changed = 1
    seen = receipts.seen_receipts(user.account)
    return ReadCount(
        changed=changed,
        unread=sum(1 for notice_id in visible if notice_id not in seen),
    )


def cases(
    user: Actor,
    state: Status | None,
    topic: Topic | None,
    priority: Priority | None,
    booking: int | None,
    page: int,
    size: int,
    repo: CaseRepository,
) -> CasePage:
    rows = (
        list(repo.all())
        if user.organization == Organization.AIRLINE
        else repo.by_owner(user.account)
    )
    if state is not None:
        rows = [row for row in rows if row.state.value == state]
    if topic is not None:
        rows = [row for row in rows if row.topic == topic]
    if priority is not None:
        rows = [row for row in rows if row.priority == priority]
    if booking is not None:
        rows = [row for row in rows if row.booking == booking]
    rows.sort(
        key=lambda row: (row.updated or row.created or datetime.min, row.id),
        reverse=True,
    )
    total = len(rows)
    start = (page - 1) * size
    return CasePage(
        items=[_case_view(row) for row in rows[start : start + size]],
        total=total,
        page=page,
        size=size,
    )


def create(
    user: Actor,
    data: NewCase,
    cases_repo: CaseRepository,
    entries: CaseEntryRepository,
    orders: OrderDirectory,
) -> CaseDetails:
    account = orders.booking_account(data.booking)
    if account is None or account != user.account:
        raise MissingRecord("未找到该订单")
    current = now()
    saved = cases_repo.save(
        ServiceCase(
            id=0,
            booking=data.booking,
            owner=user.account,
            topic=data.topic,
            subject=data.subject,
            priority="NORMAL",
            state=CaseState.OPEN,
            created=current,
            updated=current,
        )
    )
    _add_entry(entries, saved, user.account, data.content, CaseState.OPEN, current)
    return _details(saved, entries)


def overview(user: Actor, repo: CaseRepository) -> list[QueueStats]:
    grouped = defaultdict(list)
    for row in repo.all():
        grouped[row.topic].append(row)
    result: list[QueueStats] = []
    for topic in TOPICS:
        rows = grouped[topic]
        open_rows = [row for row in rows if row.state == CaseState.OPEN]
        result.append(
            QueueStats(
                topic=topic,
                new_count=len(open_rows),
                waiting_for_customer=sum(
                    1 for row in rows if row.state == CaseState.WAITING
                ),
                urgent_open=sum(
                    1
                    for row in rows
                    if row.priority == "URGENT"
                    and row.state in (CaseState.OPEN, CaseState.WAITING)
                ),
                resolved=sum(1 for row in rows if row.state == CaseState.RESOLVED),
                closed=sum(1 for row in rows if row.state == CaseState.CLOSED),
                oldest_open=min((row.created for row in open_rows), default=None),
            )
        )
    return result


def detail(
    user: Actor, key: int, repo: CaseRepository, entries: CaseEntryRepository
) -> CaseDetails:
    return _details(_visible_case(repo, key, user), entries)


def reply(
    user: Actor,
    key: int,
    data: Reply,
    repo: CaseRepository,
    entries: CaseEntryRepository,
) -> CaseDetails:
    case = _visible_case(repo, key, user)
    if data.revision != case.revision:
        raise VersionConflict(key)
    if case.state == CaseState.CLOSED:
        raise CaseConflict("工单已结单")
    target = (
        CaseState.WAITING
        if user.organization == Organization.AIRLINE
        else CaseState.OPEN
    )
    return _advance(
        repo,
        entries,
        case,
        state=target,
        content=data.content,
        actor=user.account,
    )


def priority(
    user: Actor,
    key: int,
    data: Triage,
    repo: CaseRepository,
    entries: CaseEntryRepository,
) -> CaseDetails:
    case = _visible_case(repo, key, user)
    if data.revision != case.revision:
        raise VersionConflict(key)
    if case.state == CaseState.CLOSED:
        raise CaseConflict("工单已结单")
    return _advance(
        repo,
        entries,
        case,
        state=case.state,
        content="",
        actor=user.account,
        priority=data.priority,
    )


def resolve(
    user: Actor,
    key: int,
    data: Reply,
    repo: CaseRepository,
    entries: CaseEntryRepository,
) -> CaseDetails:
    case = _visible_case(repo, key, user)
    if data.revision != case.revision:
        raise VersionConflict(key)
    if case.state not in (CaseState.OPEN, CaseState.WAITING):
        raise CaseConflict("当前状态不可提交处理结果")
    return _advance(
        repo,
        entries,
        case,
        state=CaseState.RESOLVED,
        content=data.content,
        actor=user.account,
    )


def reopen(
    user: Actor,
    key: int,
    data: Reply,
    repo: CaseRepository,
    entries: CaseEntryRepository,
) -> CaseDetails:
    case = _visible_case(repo, key, user)
    if case.owner != user.account:
        raise MissingRecord("未找到该工单")
    if data.revision != case.revision:
        raise VersionConflict(key)
    if case.state not in (CaseState.RESOLVED, CaseState.CLOSED):
        raise CaseConflict("当前状态无需重开")
    return _advance(
        repo,
        entries,
        case,
        state=CaseState.OPEN,
        content=data.content,
        actor=user.account,
    )


def close(
    user: Actor,
    key: int,
    revision: int,
    repo: CaseRepository,
    entries: CaseEntryRepository,
) -> CaseDetails:
    case = _visible_case(repo, key, user)
    if case.owner != user.account:
        raise MissingRecord("未找到该工单")
    if revision != case.revision:
        raise VersionConflict(key)
    if case.state == CaseState.CLOSED:
        raise CaseConflict("工单已结单")
    content = "确认结单" if case.state == CaseState.RESOLVED else "主动结单"
    return _advance(
        repo,
        entries,
        case,
        state=CaseState.CLOSED,
        content=content,
        actor=user.account,
    )
