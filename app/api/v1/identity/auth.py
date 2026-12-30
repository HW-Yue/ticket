from fastapi import APIRouter, HTTPException

from app.api.deps import Credentials, CurrentUser
from app.application.identity import auth
from app.schemas.identity.forms import Login
from app.schemas.identity.responses import Logout, Session

router = APIRouter(prefix="/auth", tags=["演示登录"])


@router.post(
    "/login",
    summary="登录演示账号",
    openapi_extra={"x-stage": "演示", "x-access": "公开"},
)
def login(data: Login) -> Session:
    token = auth.login(data.account, data.password)
    if not token:
        raise HTTPException(401, "账号或密码错误")
    actor = auth.ACCOUNTS[data.account]
    return Session(
        account=data.account,
        role=f"{actor.organization or ''}{actor.role}",
        token=token,
    )


@router.post(
    "/logout",
    summary="注销当前会话",
    openapi_extra={"x-stage": "演示", "x-access": "登录"},
)
def logout(user: CurrentUser, credentials: Credentials) -> Logout:
    auth.logout(credentials.credentials)
    return Logout(ok=True)
