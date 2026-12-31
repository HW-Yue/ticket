from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.domain.identity.repository import ProfileRepository
from app.repositories.identity.memory import Profiles


@lru_cache(maxsize=1)
def seed() -> Profiles:
    return Profiles()


ProfileStore = Annotated[ProfileRepository, Depends(seed)]
