from app.domain.access import Actor
from app.schemas.aftersales.responses import Snapshot


def report(user: Actor) -> list[Snapshot]:
    return []
