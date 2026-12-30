from datetime import timedelta

from app.application.shared import MissingRecord
from app.domain.aviation.models import Flight
from app.domain.aviation.repository import FlightRepository
from app.schemas.planning import JourneySearch, Offer, OfferPage
from app.schemas.responses import FlightView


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


def search(data: JourneySearch, repo: FlightRepository) -> OfferPage:
    offers = []
    for i in range((data.end - data.start).days + 1):
        for f in repo.search(
            data.origin, data.destination, data.start + timedelta(days=i)
        ):
            if f.available < data.seats or (
                data.max_price and f.price > data.max_price
            ):
                continue
            clock = f.departure.time()
            if (
                data.earliest
                and clock < data.earliest
                or data.latest
                and clock > data.latest
            ):
                continue
            deposit = (f.price + 4) // 5
            offers.append(
                Offer(
                    flight=f.id,
                    code=f.code,
                    origin=f.origin,
                    destination=f.destination,
                    departure=f.departure,
                    arrival=f.arrival,
                    duration_minutes=int(
                        (f.arrival - f.departure).total_seconds() / 60
                    ),
                    price=f.price,
                    deposit=deposit,
                    balance=f.price - deposit,
                    available=f.available,
                    quote=view(f).quote,
                    dispatch_known=False,
                )
            )
    field = "duration_minutes" if data.sort == "duration" else data.sort
    offers.sort(key=lambda o: getattr(o, field))
    offset = (data.page - 1) * data.size
    return OfferPage(
        items=offers[offset : offset + data.size],
        total=len(offers),
        page=data.page,
        size=data.size,
        cheapest=min((o.price for o in offers), default=None),
        earliest=min((o.departure for o in offers), default=None),
    )
