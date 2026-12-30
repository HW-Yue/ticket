from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import create_autospec

from app.application.aviation.ports import FlightCatalog, FlightQuote
from app.application.sales.preview import search
from app.schemas.sales.planning import JourneySearch


class PlanningTests(TestCase):
    def test_quote_search(self):
        repo = create_autospec(FlightCatalog, instance=True, spec_set=True)
        departure = datetime(2030, 1, 1, 9)
        day = departure.date()
        repo.search.return_value = [
            FlightQuote(
                key,
                f"XY{key}",
                "上海",
                "北京",
                departure,
                departure + timedelta(hours=2),
                price,
                available,
                f"quote-{key}",
            )
            for key, price, available in [(1, 800, 3), (2, 680, 4), (3, 500, 0)]
        ]
        data = JourneySearch(
            origin="上海", destination="北京", start=day, end=day, sort="price"
        )
        result = search(data, repo)
        repo.search.assert_called_once_with("上海", "北京", day)
        self.assertEqual(result.items[0].quote, "quote-2")
        self.assertEqual([r.price for r in result.items], [680, 800])
        self.assertEqual(result.items[0].deposit, 136)
