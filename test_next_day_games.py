import json
import unittest
from datetime import datetime

import pytz

from src.core.ai_sports_fetcher import TavilySportsFetcher


class NextDayGameTests(unittest.TestCase):
    def setUp(self):
        self.fetcher = TavilySportsFetcher.__new__(TavilySportsFetcher)
        self.fetcher.timezone = pytz.timezone("America/Sao_Paulo")
        self.today = self.fetcher.timezone.localize(datetime(2026, 12, 30, 9, 0))

    def test_includes_tomorrow_games_through_0100_only(self):
        games = self.fetcher._parse_answer(json.dumps([
            {
                "sport": "NBA",
                "home_team": "Home 00",
                "away_team": "Away 00",
                "date": "2026-12-31",
                "time": "00:00",
                "importance_score": 8,
            },
            {
                "sport": "NBA",
                "home_team": "Home 01",
                "away_team": "Away 01",
                "date": "2026-12-31",
                "time": "01:00",
                "importance_score": 8,
            },
            {
                "sport": "NBA",
                "home_team": "Home 01:01",
                "away_team": "Away 01:01",
                "date": "2026-12-31",
                "time": "01:01",
                "importance_score": 8,
            },
            {
                "sport": "NBA",
                "home_team": "Home 20",
                "away_team": "Away 20",
                "date": "2026-12-31",
                "time": "20:00",
                "importance_score": 8,
            },
        ]), self.today)

        self.assertEqual(len(games), 2)
        self.assertEqual(
            [game.datetime.strftime("%Y-%m-%d %H:%M") for game in games],
            ["2026-12-31 00:00", "2026-12-31 01:00"],
        )

    def test_keeps_legacy_items_without_date_on_today(self):
        games = self.fetcher._parse_answer(json.dumps([{
            "sport": "NBA",
            "home_team": "Pistons",
            "away_team": "Pelicans",
            "time": "21:00",
            "importance_score": 8,
        }]), self.today)

        self.assertEqual(games[0].datetime.strftime("%Y-%m-%d %H:%M"), "2026-12-30 21:00")


if __name__ == "__main__":
    unittest.main()
