from fastapi import APIRouter

from . import boarding, orders, payments, planning, seating, tasks, tickets

router = APIRouter()
router.include_router(boarding.router)
router.include_router(seating.router)
router.include_router(orders.router)
router.include_router(payments.router)
router.include_router(tasks.router)
router.include_router(tickets.router)
router.include_router(planning.router)
