from dataclasses import replace
from unittest import TestCase

from app.api.v1.aviation.deps import seed
from app.domain.shared import VersionConflict
from app.repositories.aviation.memory import Flights


class FlightTests(TestCase):
    def test_stale_inventory(self):
        repo = Flights()
        flight = repo.save(replace(seed().get(1), revision=0))
        repo.save(replace(flight, held=1))
        with self.assertRaises(VersionConflict):
            repo.save(replace(flight, sold=1))
        with self.assertRaises(ValueError):
            replace(flight, held=flight.capacity + 1)
