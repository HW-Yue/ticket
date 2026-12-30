from fastapi import APIRouter

from . import announcements, auth, customers, passengers, support

router = APIRouter()
router.include_router(passengers.router)
router.include_router(customers.router)
router.include_router(auth.router)
router.include_router(support.router)
router.include_router(announcements.router)
