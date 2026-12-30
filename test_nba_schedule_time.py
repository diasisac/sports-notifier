import unittest
from datetime import datetime
from unittest.mock import Mock, patch

import pytz

from src.core.espn_nba_schedule import fetch_nba_schedule


class FetchNBAScheduleTests(unittest.TestCase):
    @patch("src.core.espn_nba_schedule.requests.get")
    def test_uses_espn_times_and_includes_only_early_next_day_games(self, get):
        def event(date, away, home):
            return {
                "date": date,
                "competitions": [{
                    "competitors": [
                        {"homeAway": "home", "team": {"shortDisplayName": home}},
                        {"homeAway": "away", "team": {"shortDisplayName": away}},
                    ],
                    "status": {"type": {"name": "STATUS_SCHEDULED"}},
                }],
            }

        responses = [
            Mock(json=Mock(return_value={
                "events": [event("2026-12-31T00:00Z", "Pelicans", "Pistons")],
            })),
            Mock(json=Mock(return_value={
                "events": [
                    event("2026-12-31T03:00Z", "Team 00", "Team 00 Home"),
                    event("2026-12-31T04:00Z", "Team 01", "Team 01 Home"),
                    event("2026-12-31T04:01Z", "Team 01:01", "Team 01:01 Home"),
                    event("2026-12-31T16:00Z", "Team 13", "Team 13 Home"),
                ],
            })),
        ]
        get.side_effect = responses
        timezone = pytz.timezone("America/Sao_Paulo")
        requested_date = timezone.localize(datetime(2026, 12, 30, 12, 0))

        games = fetch_nba_schedule(
            requested_date,
            timezone,
        )

        self.assertEqual(len(games), 3)
        self.assertEqual(games[0].datetime.strftime("%Y-%m-%d %H:%M %z"), "2026-12-30 21:00 -0300")
        self.assertEqual((games[0].away_team, games[0].home_team), ("Pelicans", "Pistons"))
        self.assertEqual(
            [game.datetime.strftime("%Y-%m-%d %H:%M") for game in games[1:]],
            ["2026-12-31 00:00", "2026-12-31 01:00"],
        )
        self.assertEqual(
            [call.kwargs["params"] for call in get.call_args_list],
            [{"dates": "20261230"}, {"dates": "20261231"}],
        )


if __name__ == "__main__":
    unittest.main()
