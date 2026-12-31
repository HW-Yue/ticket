from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.application.identity.ports import NotificationFeed, OrderDirectory
from app.domain.identity.repository import (
    AnnouncementRepository,
    CaseEntryRepository,
    CaseRepository,
    ProfileRepository,
    ReceiptRepository,
)
from app.repositories.identity.memory import (
    Announcements,
    Cases,
    Entries,
    OrderSnapshots,
    Profiles,
    Receipts,
)


@lru_cache(maxsize=1)
def seed() -> Profiles:
    return Profiles()


@lru_cache(maxsize=1)
def seed_announcements() -> Announcements:
    return Announcements()


@lru_cache(maxsize=1)
def seed_cases() -> Cases:
    return Cases()


@lru_cache(maxsize=1)
def seed_entries() -> Entries:
    return Entries()


@lru_cache(maxsize=1)
def seed_receipts() -> Receipts:
    return Receipts()


@lru_cache(maxsize=1)
def seed_orders() -> OrderSnapshots:
    return OrderSnapshots()


ProfileStore = Annotated[ProfileRepository, Depends(seed)]
AnnouncementStore = Annotated[AnnouncementRepository, Depends(seed_announcements)]
CaseStore = Annotated[CaseRepository, Depends(seed_cases)]
EntryStore = Annotated[CaseEntryRepository, Depends(seed_entries)]
ReceiptStore = Annotated[ReceiptRepository, Depends(seed_receipts)]
OrderStore = Annotated[OrderDirectory, Depends(seed_orders)]
NoticeStore = Annotated[NotificationFeed, Depends(seed_orders)]
