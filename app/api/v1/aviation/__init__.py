from fastapi import APIRouter

from . import boarding, dispatch, flights, planning, resources, routes

router = APIRouter()
router.include_router(boarding.router)
router.include_router(dispatch.router)
router.include_router(flights.router)
router.include_router(planning.router)
router.include_router(resources.router)
router.include_router(routes.router)
