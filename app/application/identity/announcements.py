from dataclasses import replace
from datetime import datetime

from app.application.identity.clock import now
from app.application.shared import MissingRecord
from app.domain.access import Actor, Organization
from app.domain.identity.models import Announcement as AnnouncementRecord
from app.domain.identity.repository import AnnouncementRepository
from app.schemas.identity.announcements import Announcement
from app.schemas.identity.responses import News
from app.schemas.shared import IdResult


def _view(row: AnnouncementRecord) -> News:
    return News(
        id=row.id,
        title=row.title,
        body=row.body,
        audience=row.audience,
        published=row.published,
        updated_at=row.updated_at or now(),
    )


def _audience(user: Actor) -> str:
    return "agency" if user.organization == Organization.AGENCY else "guest"


def _visible(row: AnnouncementRecord, user: Actor) -> bool:
    if user.organization == Organization.AIRLINE:
        return True
    return row.published and row.audience in ("all", _audience(user))


def visible(user: Actor, repo: AnnouncementRepository) -> list[News]:
    rows = [row for row in repo.all() if _visible(row, user)]
    rows.sort(key=lambda row: (row.updated_at or datetime.min, row.id), reverse=True)
    return [_view(row) for row in rows]


def detail(key: int, user: Actor, repo: AnnouncementRepository) -> News:
    row = repo.get(key)
    if row is None or not _visible(row, user):
        raise MissingRecord("未找到该公告")
    return _view(row)


def create(data: Announcement, user: Actor, repo: AnnouncementRepository) -> IdResult:
    saved = repo.save(
        AnnouncementRecord(
            id=0,
            title=data.title,
            body=data.body,
            audience=data.audience,
            published=data.published,
            updated_at=now(),
        )
    )
    return IdResult(id=saved.id)


def edit(
    key: int, data: Announcement, user: Actor, repo: AnnouncementRepository
) -> IdResult:
    row = repo.get(key)
    if row is None:
        raise MissingRecord("未找到该公告")
    saved = repo.save(
        replace(
            row,
            title=data.title,
            body=data.body,
            audience=data.audience,
            published=data.published,
            updated_at=now(),
        )
    )
    return IdResult(id=saved.id)


def remove(key: int, user: Actor, repo: AnnouncementRepository) -> IdResult:
    row = repo.get(key)
    if row is None:
        raise MissingRecord("未找到该公告")
    repo.delete(row.id, row.revision)
    return IdResult(id=row.id)
