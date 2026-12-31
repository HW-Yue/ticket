from app.application.identity import passengers as use_cases
from app.application.identity.ports import OrderDirectory
from app.domain.access import Actor
from app.domain.identity.repository import ProfileRepository
from app.schemas.identity.customers import CustomerSummary


def summary(
    user: Actor,
    q: str,
    page: int,
    size: int,
    repo: ProfileRepository,
    orders: OrderDirectory,
) -> CustomerSummary:
    return use_cases.summary(user, q, page, size, repo, orders)
