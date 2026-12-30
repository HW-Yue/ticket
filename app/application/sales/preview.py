from datetime import timedelta

from app.application.aviation.ports import FlightCatalog
from app.schemas.sales.contracts import Offer
from app.schemas.sales.planning import JourneySearch, OfferPage


def search(data: JourneySearch, repo: FlightCatalog) -> OfferPage:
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
                    quote=f.quote,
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
