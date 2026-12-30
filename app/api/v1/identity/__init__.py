from fastapi import APIRouter

from . import auth, customers, passengers

router = APIRouter()
router.include_router(passengers.router)
router.include_router(customers.router)
router.include_router(auth.router)
