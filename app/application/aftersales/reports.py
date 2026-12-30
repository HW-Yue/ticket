from app.domain.identity.models import Actor
from app.schemas.responses import Snapshot


def report(user: Actor) -> list[Snapshot]:
    return []
