from fastapi import APIRouter

from app.api.v1 import aftersales, aviation, identity, sales

router = APIRouter(prefix="/api/v1")


@router.get(
    "/health",
    tags=["系统"],
    summary="服务健康检查",
    openapi_extra={"x-stage": "可用", "x-access": "公开"},
)
def health() -> dict[str, str]:
    return {"status": "ok"}


router.include_router(aftersales.router)
router.include_router(aviation.router)
router.include_router(sales.router)
router.include_router(identity.router)
