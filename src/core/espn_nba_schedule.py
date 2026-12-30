"""NBA schedule data from ESPN's scoreboard API."""
from dataclasses import dataclass, replace
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, time, timedelta, tzinfo
from typing import List, Optional

import requests

from src.core.espn_injuries import (
    add_roster_jersey_numbers,
    fetch_impactful_absence_summaries,
    fetch_team_unavailable_players,
)
from src.core.player_labels import format_athlete_label


@dataclass(frozen=True)
class NBAScheduleEvent:
    home_team: str
    away_team: str
    datetime: datetime
    status: str
    broadcast: str = ""
    season_type: str = ""
    stars: str = ""
    unavailable_players: str = ""
    unavailable_player_labels: Optional[List[str]] = None
    home_team_id: str = ""
    away_team_id: str = ""
    season_year: int = 0
    unavailable_star_players: Optional[List[str]] = None
    home_back_to_back: bool = False
    away_back_to_back: bool = False
    home_team_abbreviation: str = ""
    away_team_abbreviation: str = ""


def _team_stars(competitor: dict) -> List[str]:
    stars_by_name = {}
    for leader_category in competitor.get("leaders", []):
        if leader_category.get("name") not in ("pointsPerGame", "rating"):
            continue
        for leader in leader_category.get("leaders", [])[:1]:
            athlete = leader.get("athlete", {})
            name = format_athlete_label(
                athlete,
                competitor.get("team", {}).get("abbreviation", ""),
                "NBA",
            )
            value = leader.get("displayValue")
            if name:
                label = f"{name} ({value})" if value else name
                current = stars_by_name.get(name)
                if current is None or leader_category.get("name") == "rating":
                    stars_by_name[name] = label
    return list(stars_by_name.values())


def fetch_nba_schedule(date: datetime, timezone: tzinfo) -> List[NBAScheduleEvent]:
    """Fetch today's NBA games and next-day games starting by 01:00 local time."""
    url = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
    status_map = {
        "STATUS_SCHEDULED": "scheduled",
        "STATUS_IN_PROGRESS": "live",
        "STATUS_END_PERIOD": "live",
        "STATUS_HALFTIME": "live",
        "STATUS_FINAL": "finished",
    }
    games = []
    teams_played_by_date = {}
    today = date.date()
    tomorrow = today + timedelta(days=1)
    schedule_dates = (
        date - timedelta(days=1),
        date,
        date + timedelta(days=1),
    )

    def fetch_events(schedule_date):
        response = requests.get(
            url,
            params={"dates": schedule_date.strftime("%Y%m%d")},
            timeout=15,
        )
        response.raise_for_status()
        return response.json().get("events", [])

    with ThreadPoolExecutor(max_workers=len(schedule_dates)) as executor:
        scoreboard_events = list(executor.map(fetch_events, schedule_dates))

    for events in scoreboard_events:
        for event in events:
            try:
                competition = event["competitions"][0]
                event_date = datetime.fromisoformat(event["date"].replace("Z", "+00:00"))
                game_datetime = event_date.astimezone(timezone)
                competitors = competition["competitors"]
                if competition["status"]["type"].get("completed"):
                    played_teams = teams_played_by_date.setdefault(
                        game_datetime.date(),
                        set(),
                    )
                    played_teams.update(
                        str(team.get("team", {}).get("id"))
                        for team in competitors
                        if team.get("team", {}).get("id") is not None
                    )

                is_today = game_datetime.date() == today
                is_early_tomorrow = (
                    game_datetime.date() == tomorrow
                    and game_datetime.time().replace(tzinfo=None) <= time(1, 0)
                )
                if not (is_today or is_early_tomorrow):
                    continue

                home_team = next(team for team in competitors if team["homeAway"] == "home")
                away_team = next(team for team in competitors if team["homeAway"] == "away")
                status_name = competition["status"]["type"]["name"]
                season_data = event.get("season", {})
                season_type_data = season_data.get("type", {})
                season_type_names = {
                    "Regular Season": "Temporada regular",
                    "Preseason": "Pré-temporada",
                    "Postseason": "Playoffs",
                    "Off Season": "Fora da temporada",
                }
                season_type_name = (
                    season_type_data.get("name")
                    if isinstance(season_type_data, dict)
                    else None
                )
                season_type = season_type_names.get(
                    season_type_name,
                    season_type_name or "Temporada regular",
                )

                broadcasts = []
                for broadcast in competition.get("broadcasts", []):
                    broadcasts.extend(broadcast.get("names", []))
                broadcast = ", ".join(dict.fromkeys(broadcasts))[:150]

                stars = _team_stars(home_team) + _team_stars(away_team)
                seen_stars = set()
                stars = [star for star in stars if not (star in seen_stars or seen_stars.add(star))]

                season_year = season_data.get("year") or event["date"][:4]
                if status_name not in status_map:
                    print(f"   ⚠️  Status NBA desconhecido: {status_name}")
                    continue

                game = NBAScheduleEvent(
                    home_team=home_team["team"].get("shortDisplayName") or home_team["team"]["displayName"],
                    away_team=away_team["team"].get("shortDisplayName") or away_team["team"]["displayName"],
                    datetime=game_datetime,
                    status=status_map[status_name],
                    broadcast=broadcast,
                    season_type=season_type,
                    stars=", ".join(stars[:4]),
                    home_team_id=str(home_team["team"].get("id", "")),
                    away_team_id=str(away_team["team"].get("id", "")),
                    season_year=int(season_year),
                    home_team_abbreviation=home_team["team"].get("abbreviation", ""),
                    away_team_abbreviation=away_team["team"].get("abbreviation", ""),
                    home_back_to_back=str(home_team["team"].get("id", ""))
                    in teams_played_by_date.get(
                        game_datetime.date() - timedelta(days=1),
                        set(),
                    ),
                    away_back_to_back=str(away_team["team"].get("id", ""))
                    in teams_played_by_date.get(
                        game_datetime.date() - timedelta(days=1),
                        set(),
                    ),
                )
                if not any(
                    existing.datetime == game.datetime
                    and existing.home_team == game.home_team
                    and existing.away_team == game.away_team
                    for existing in games
                ):
                    games.append(game)
            except (KeyError, IndexError, StopIteration, TypeError, ValueError) as error:
                print(f"   ⚠️  Erro ao parsear jogo NBA da ESPN: {error}")

    for season_year in {game.season_year for game in games}:
        report = fetch_team_unavailable_players("basketball/nba", season_year)
        if report is None:
            continue

        players_by_game = []
        all_players = {}
        for index, game in enumerate(games):
            if game.season_year != season_year:
                continue
            home_unavailable = add_roster_jersey_numbers(
                "basketball/nba",
                game.home_team_id,
                report.get(game.home_team_id, []),
            )
            away_unavailable = add_roster_jersey_numbers(
                "basketball/nba",
                game.away_team_id,
                report.get(game.away_team_id, []),
            )
            unavailable = home_unavailable + away_unavailable
            players_by_game.append((index, game, unavailable))
            all_players.update(
                (player.athlete_id, player)
                for player in unavailable
                if player.athlete_id
            )

        star_summaries = fetch_impactful_absence_summaries(
            "basketball/nba",
            season_year,
            list(all_players.values()),
        )
        for index, game, unavailable in players_by_game:
            games[index] = replace(
                game,
                unavailable_players=", ".join(
                    dict.fromkeys(player.name for player in unavailable)
                ),
                unavailable_player_labels=[
                    player.display_label for player in unavailable
                ],
                unavailable_star_players=[
                    star_summaries[player.athlete_id]
                    for player in unavailable
                    if player.athlete_id in star_summaries
                ],
            )

    return games
