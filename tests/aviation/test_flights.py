from dataclasses import replace
from unittest import TestCase

from app.api.v1.aviation.deps import seed
from app.application.aviation.preview import search
from app.domain.shared import VersionConflict
from app.repositories.aviation.memory import Flights
from app.schemas.planning import JourneySearch


class FlightTests(TestCase):
    def test_quote_search(self):
        repo = seed()
        day = repo.get(1).departure.date()
        data = JourneySearch(
            origin="上海", destination="北京", start=day, end=day, sort="price"
        )
        result = search(data, repo)
        self.assertEqual([r.price for r in result.items], [680, 800])
        self.assertEqual(result.items[0].deposit, 136)

    def test_stale_inventory(self):
        repo = Flights()
        flight = repo.save(replace(seed().get(1), revision=0))
        repo.save(replace(flight, held=1))
        with self.assertRaises(VersionConflict):
            repo.save(replace(flight, sold=1))
        with self.assertRaises(ValueError):
            replace(flight, held=flight.capacity + 1)
