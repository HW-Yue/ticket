from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import router
from app.application.sales.mock_checkout import CheckoutError
from app.application.shared import MissingRecord, PendingUseCase
from app.domain.shared import VersionConflict

app = FastAPI(
    title="机票预订系统",
    version="0.2.0",
    description="教学框架。预览数据仅用于联调，待实现接口返回 501。",
)
app.include_router(router)


@app.exception_handler(CheckoutError)
async def checkout_error(request, exc):
    return JSONResponse({"detail": str(exc)}, status_code=409)


@app.exception_handler(MissingRecord)
async def missing(request, exc):
    return JSONResponse({"detail": str(exc)}, status_code=404)


@app.exception_handler(PendingUseCase)
async def pending(request, exc):
    return JSONResponse(
        {"detail": f"{exc} 尚未实现，未执行任何业务操作"}, status_code=501
    )


@app.exception_handler(VersionConflict)
async def conflict(request, exc):
    return JSONResponse({"detail": "记录版本已变化，请刷新后重试"}, status_code=409)


public = Path(__file__).resolve().parents[1] / "public"
app.mount("/", StaticFiles(directory=public, html=True), name="public")
