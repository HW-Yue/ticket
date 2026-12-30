from fastapi import APIRouter

from . import (
    alternatives,
    analytics,
    announcements,
    changes,
    disruptions,
    finance,
    reports,
    support,
)

router = APIRouter()
router.include_router(analytics.router)
router.include_router(announcements.router)
router.include_router(changes.router)
router.include_router(disruptions.router)
router.include_router(finance.router)
router.include_router(alternatives.router)
router.include_router(reports.router)
router.include_router(support.router)
