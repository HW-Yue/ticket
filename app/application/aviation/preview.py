from app.application.shared import MissingRecord
from app.domain.aviation.models import Flight
from app.domain.aviation.repository import FlightRepository
from app.schemas.aviation.responses import FlightView


def view(f: Flight) -> FlightView:
    return FlightView(
        id=f.id,
        code=f.code,
        origin=f.origin,
        destination=f.destination,
        departure=f.departure,
        arrival=f.arrival,
        plan_id=None,
        price=f.price,
        capacity=f.capacity,
        available=f.available,
        held=f.held,
        sold=f.sold,
        status="OPEN",
        boarded=False,
        has_orders=False,
        dispatched=False,
        quote=f"preview-{f.id}-{f.revision}",
        adjustable=False,
        upcoming=True,
        cancellable=False,
        bookable=True,
        editable=False,
        deletable=False,
    )


def detail(key: int, repo: FlightRepository) -> FlightView:
    row = repo.get(key)
    if row is None:
        raise MissingRecord("未找到演示航班")
    return view(row)
