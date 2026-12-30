from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.application.identity.auth import resolve
from app.domain.identity.models import Actor, Organization

Credentials = Annotated[
    HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))
]


def actor(credentials: Credentials) -> Actor:
    current = resolve(credentials.credentials) if credentials else None
    if current is None:
        raise HTTPException(401, "请重新登录", headers={"WWW-Authenticate": "Bearer"})
    return current


CurrentUser = Annotated[Actor, Depends(actor)]


def require_organization(*allowed: Organization | None):
    def check(user: CurrentUser) -> Actor:
        if user.organization not in allowed:
            raise HTTPException(403, "当前账号无权办理")
        return user

    return check


AirlineUser = Annotated[Actor, Depends(require_organization(Organization.AIRLINE))]
AgencyUser = Annotated[Actor, Depends(require_organization(Organization.AGENCY))]
Buyer = Annotated[Actor, Depends(require_organization(None, Organization.AGENCY))]
