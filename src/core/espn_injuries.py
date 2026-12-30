"""Fetch team injury reports and current-season player stats from ESPN."""
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from typing import Dict, List, Optional

import requests

from src.core.player_labels import format_player_label

_INJURY_REPORT_CACHE = {}
_PLAYER_STATS_CACHE = {}
_TEAM_ROSTER_CACHE = {}
_UNAVAILABLE_STATUSES = {"out", "injured reserve"}
_STAT_API_SPORTS = {"basketball/nba", "football/nfl"}


@dataclass(frozen=True)
class InjuredPlayer:
    name: str
    athlete_id: Optional[str]
    team_abbreviation: str = ""
    position_abbreviation: str = ""
    sport: str = ""
    jersey_number: str = ""

    @property
    def display_label(self) -> str:
        return format_player_label(
            self.name,
            self.team_abbreviation,
            self.position_abbreviation,
            self.sport,
            self.jersey_number,
        )


def fetch_team_unavailable_players(
    sport_path: str,
    season_year: int,
) -> Optional[Dict[str, List[InjuredPlayer]]]:
    cache_key = (sport_path, season_year)
    if cache_key in _INJURY_REPORT_CACHE:
        return _INJURY_REPORT_CACHE[cache_key]

    url = f"https://site.api.espn.com/apis/site/v2/sports/{sport_path}/injuries"
    try:
        response = requests.get(url, params={"season": season_year}, timeout=12)
        response.raise_for_status()
        payload = response.json()
        reports = payload.get("injuries") if isinstance(payload, dict) else None
        if not isinstance(reports, list):
            raise ValueError("formato inesperado no relatório de lesões")

        unavailable_by_team: Dict[str, List[InjuredPlayer]] = {}
        for team_report in reports:
            team_id = team_report.get("id")
            if team_id is None:
                continue
            players = unavailable_by_team.setdefault(str(team_id), [])
            for injury in team_report.get("injuries", []):
                status = injury.get("status")
                if isinstance(status, dict):
                    status = status.get("name") or status.get("description")
                if str(status).strip().casefold() not in _UNAVAILABLE_STATUSES:
                    continue

                athlete = injury.get("athlete") or {}
                name = athlete.get("displayName") or athlete.get("fullName")
                if not name or any(player.name == name for player in players):
                    continue
                athlete_team = athlete.get("team") or {}
                position = athlete.get("position") or {}
                if isinstance(position, dict):
                    position = (
                        position.get("displayName")
                        or position.get("name")
                        or position.get("abbreviation", "")
                    )
                athlete_id = athlete.get("id")
                if not athlete_id:
                    for link in athlete.get("links", []):
                        if "athlete" in link.get("rel", []):
                            match = re.search(r"/id/(\d+)", link.get("href", ""))
                            if match:
                                athlete_id = match.group(1)
                                break
                jersey_number = athlete.get("jersey")
                if jersey_number in (None, ""):
                    jersey_number = athlete.get("uniformNumber")
                players.append(
                    InjuredPlayer(
                        name=name,
                        athlete_id=str(athlete_id) if athlete_id else None,
                        team_abbreviation=athlete_team.get("abbreviation", ""),
                        position_abbreviation=position or "",
                        sport=(
                            "NBA" if sport_path == "basketball/nba"
                            else "NFL" if sport_path == "football/nfl"
                            else ""
                        ),
                        jersey_number=(
                            str(jersey_number)
                            if jersey_number not in (None, "")
                            else ""
                        ),
                    )
                )

        _INJURY_REPORT_CACHE[cache_key] = unavailable_by_team
    except (requests.RequestException, ValueError) as error:
        print(f"   ⚠️  Relatório de desfalques ESPN ({sport_path}): {error}")
        _INJURY_REPORT_CACHE[cache_key] = None

    return _INJURY_REPORT_CACHE[cache_key]


def add_roster_jersey_numbers(
    sport_path: str,
    team_id: str,
    players: List[InjuredPlayer],
) -> List[InjuredPlayer]:
    if not any(
        player.jersey_number in (None, "") and player.athlete_id
        for player in players
    ):
        return players

    cache_key = (sport_path, str(team_id))
    if cache_key not in _TEAM_ROSTER_CACHE:
        url = (
            f"https://site.api.espn.com/apis/site/v2/sports/{sport_path}/"
            f"teams/{team_id}/roster"
        )
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            payload = response.json()
            athletes = payload.get("athletes") if isinstance(payload, dict) else None
            if not isinstance(athletes, list):
                raise ValueError("formato inesperado na resposta de elenco")

            jersey_numbers = {}

            def collect(entries):
                for entry in entries:
                    if not isinstance(entry, dict):
                        continue
                    athlete_id = entry.get("id")
                    jersey_number = entry.get("jersey")
                    if jersey_number in (None, ""):
                        jersey_number = entry.get("uniformNumber")
                    if athlete_id is not None and jersey_number not in (None, ""):
                        jersey_numbers[str(athlete_id)] = str(jersey_number)
                    for child_key in ("athletes", "items"):
                        nested_athletes = entry.get(child_key)
                        if isinstance(nested_athletes, list):
                            collect(nested_athletes)

            collect(athletes)
            _TEAM_ROSTER_CACHE[cache_key] = jersey_numbers
        except (requests.RequestException, ValueError) as error:
            print(f"   ⚠️ Elenco ESPN ({sport_path}, {team_id}): {error}")
            _TEAM_ROSTER_CACHE[cache_key] = None

    jersey_numbers = _TEAM_ROSTER_CACHE[cache_key]
    if not jersey_numbers:
        return players
    return [
        replace(
            player,
            jersey_number=(
                player.jersey_number
                if player.jersey_number not in (None, "")
                else jersey_numbers.get(player.athlete_id or "", "")
            ),
        )
        for player in players
    ]


def fetch_impactful_absence_summaries(
    sport_path: str,
    season_year: int,
    players: List[InjuredPlayer],
) -> Dict[str, str]:
    if sport_path not in _STAT_API_SPORTS:
        return {}

    unique_players = {
        player.athlete_id: player
        for player in players
        if player.athlete_id
    }
    with ThreadPoolExecutor(max_workers=8) as executor:
        results = executor.map(
            lambda player: _player_season_highlight(
                sport_path,
                season_year,
                player,
            ),
            unique_players.values(),
        )
        return {
            player.athlete_id: summary
            for player, summary in zip(unique_players.values(), results)
            if summary
        }


def _player_season_highlight(
    sport_path: str,
    season_year: int,
    player: InjuredPlayer,
) -> Optional[str]:
    if not player.athlete_id:
        return None

    cache_key = (sport_path, season_year, player.athlete_id)
    if cache_key not in _PLAYER_STATS_CACHE:
        url = (
            "https://site.web.api.espn.com/apis/common/v3/sports/"
            f"{sport_path}/athletes/{player.athlete_id}/stats"
        )
        try:
            response = requests.get(
                url,
                params={
                    "region": "us",
                    "lang": "en",
                    "contentorigin": "espn",
                },
                timeout=8,
            )
            response.raise_for_status()
            payload = response.json()
            categories = {}
            for category in payload.get("categories", []):
                names = category.get("names", [])
                current = next(
                    (
                        entry.get("stats", [])
                        for entry in category.get("statistics", [])
                        if entry.get("season", {}).get("year") == season_year
                    ),
                    None,
                )
                if current is not None:
                    categories[category.get("name", "")] = dict(
                        zip(names, current)
                    )
            _PLAYER_STATS_CACHE[cache_key] = categories
        except (requests.RequestException, ValueError) as error:
            print(f"   ⚠️  Estatísticas ESPN ({player.name}): {error}")
            _PLAYER_STATS_CACHE[cache_key] = None

    categories = _PLAYER_STATS_CACHE[cache_key]
    if not categories:
        return None

    if sport_path == "basketball/nba":
        return _nba_highlight(player, categories.get("averages", {}))
    return _nfl_highlight(player, categories)


def _nba_highlight(player: InjuredPlayer, stats: dict) -> Optional[str]:
    points = _stat_number(stats, "avgPoints")
    rebounds = _stat_number(stats, "avgRebounds")
    assists = _stat_number(stats, "avgAssists")
    if not (points >= 18 or rebounds >= 8 or assists >= 6):
        return None

    details = []
    for label, value in (("pts", points), ("reb", rebounds), ("ast", assists)):
        if value:
            details.append(f"{value:.1f} {label}")
    return f"{player.display_label} — " + ", ".join(details)


def _nfl_highlight(player: InjuredPlayer, categories: dict) -> Optional[str]:
    details = []

    passing = categories.get("passing", {})
    pass_yards = _stat_number(passing, "passingYards")
    pass_tds = _stat_number(passing, "passingTouchdowns")
    if pass_yards >= 2000 or pass_tds >= 15:
        details.extend(
            value
            for value in (
                _stat_count(pass_yards, "passe yds"),
                _stat_count(pass_tds, "passe TD"),
            )
            if value
        )

    rushing = categories.get("rushing", {})
    rush_yards = _stat_number(rushing, "rushingYards")
    rush_tds = _stat_number(rushing, "rushingTouchdowns")
    if rush_yards >= 600 or rush_tds >= 5:
        details.extend(
            value
            for value in (
                _stat_count(rush_yards, "corrida yds"),
                _stat_count(rush_tds, "corrida TD"),
            )
            if value
        )

    receiving = categories.get("receiving", {})
    rec_yards = _stat_number(receiving, "receivingYards")
    rec_tds = _stat_number(receiving, "receivingTouchdowns")
    if rec_yards >= 600 or rec_tds >= 5:
        receptions = _stat_number(receiving, "receptions")
        details.extend(
            value
            for value in (
                _stat_count(receptions, "recep."),
                _stat_count(rec_yards, "recep. yds"),
                _stat_count(rec_tds, "recep. TD"),
            )
            if value
        )

    defensive = categories.get("defensive", {})
    tackles = _stat_number(defensive, "totalTackles")
    sacks = _stat_number(defensive, "sacks")
    interceptions = _stat_number(defensive, "interceptions")
    if tackles >= 50 or sacks >= 5 or interceptions >= 2:
        details.extend(
            value
            for value in (
                _stat_count(tackles, "tackles"),
                _stat_count(sacks, "sacks"),
                _stat_count(interceptions, "INT"),
            )
            if value
        )

    return f"{player.display_label} — " + ", ".join(details) if details else None


def _stat_number(stats: dict, key: str) -> float:
    try:
        return float(str(stats.get(key, 0)).replace(",", ""))
    except (TypeError, ValueError):
        return 0.0


def _stat_count(value: float, label: str) -> Optional[str]:
    if not value:
        return None
    formatted = str(int(value)) if value.is_integer() else f"{value:g}"
    return f"{formatted} {label}"
