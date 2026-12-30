"""
ESPN Brasil Scraper - Busca jogos raspando ESPN.com.br
Mais confiável que APIs que travam
"""
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from dataclasses import replace
from typing import List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import pytz
import re
from src.core.sports_api_client import RawGame, TeamStanding
from src.core.espn_nba_schedule import fetch_nba_schedule
from src.core.espn_injuries import (
    add_roster_jersey_numbers,
    fetch_impactful_absence_summaries,
    fetch_team_unavailable_players,
)
from src.core.player_labels import format_athlete_label


class ESPNBrasilScraper:
    """Scraper para ESPN.com.br - Fonte mais confiável"""
    
    def __init__(self):
        self.timezone = pytz.timezone('America/Sao_Paulo')
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def _espn_event_enrichment(self, sport, home_team, away_team, game_time):
        date_param = game_time.strftime("%Y%m%d")
        if sport == "NFL":
            sources = [("football/nfl", "NFL")]
            season_year = game_time.year
        else:
            sources = [
                ("soccer/eng.1", "Premier League"),
                ("soccer/esp.1", "La Liga"),
                ("soccer/ita.1", "Serie A"),
                ("soccer/ger.1", "Bundesliga"),
                ("soccer/fra.1", "Ligue 1"),
                ("soccer/bra.1", "Brasileirao"),
                ("soccer/arg.1", "Liga Argentina"),
                ("soccer/uefa.champions", "UEFA Champions League"),
                ("soccer/uefa.europa", "UEFA Europa League"),
                ("soccer/conmebol.libertadores", "Copa Libertadores"),
            ]
            season_year = game_time.year

        for source, fallback_league in sources:
            try:
                url = f"https://site.api.espn.com/apis/site/v2/sports/{source}/scoreboard"
                data = requests.get(url, params={"dates": date_param}, headers=self.headers, timeout=12)
                data.raise_for_status()
                payload = data.json()
                if payload.get("leagues"):
                    payload_season = payload["leagues"][0].get("season", {})
                    if isinstance(payload_season, dict) and payload_season.get("year"):
                        season_year = payload_season["year"]
                for event in payload.get("events", []):
                    competition = event["competitions"][0]
                    competitors = competition["competitors"]
                    home = next((c for c in competitors if c["homeAway"] == "home"), None)
                    away = next((c for c in competitors if c["homeAway"] == "away"), None)
                    if not home or not away:
                        continue
                    home_name = home["team"].get("displayName", "")
                    away_name = away["team"].get("displayName", "")
                    if not (
                        self._team_names_match(home_team, home_name)
                        and self._team_names_match(away_team, away_name)
                    ):
                        continue

                    broadcasts = []
                    for broadcast in competition.get("broadcasts", []):
                        broadcasts.extend(broadcast.get("names", []))

                    league_name = fallback_league
                    if payload.get("leagues"):
                        league_name = payload["leagues"][0].get("name") or fallback_league

                    season_type = "Temporada regular"
                    if payload.get("leagues"):
                        season_info = payload["leagues"][0].get("season", {})
                        season_type_info = season_info.get("type")
                        if isinstance(season_type_info, dict):
                            season_type = season_type_info.get("name") or season_type
                        elif isinstance(season_type_info, str):
                            season_type = season_type_info

                    season_type_pt = {
                        "Regular Season": "Temporada regular",
                        "Preseason": "Pre-temporada",
                        "Postseason": "Playoffs",
                        "League Phase": "Fase de liga",
                    }
                    season_type = season_type_pt.get(season_type, season_type)

                    stars = []
                    unavailable = []
                    for competitor in (home, away):
                        leader_names = set()
                        for category in competitor.get("leaders", []):
                            for leader in category.get("leaders", [])[:1]:
                                athlete = leader.get("athlete", {})
                                name = athlete.get("fullName") or athlete.get("displayName")
                                value = leader.get("displayValue")
                                if name:
                                    leader_names.add(name)
                                    label = f"{name} ({value})" if value else name
                                    if label not in stars:
                                        stars.append(label)

                        if sport == "NFL":
                            for name in leader_names:
                                athlete = next(
                                    (
                                        leader["athlete"]
                                        for category in competitor.get("leaders", [])
                                        for leader in category.get("leaders", [])[:1]
                                        if (leader.get("athlete", {}).get("fullName")
                                            or leader.get("athlete", {}).get("displayName")) == name
                                    ),
                                    None,
                                )
                                athlete_id = athlete.get("id") if athlete else None
                                if not athlete_id:
                                    continue
                                injury_url = (
                                    "https://sports.core.api.espn.com/v2/sports/football/"
                                    f"leagues/nfl/seasons/{season_year}/athletes/{athlete_id}/injuries?limit=10"
                                )
                                injury = requests.get(injury_url, timeout=8)
                                if injury.status_code != 200:
                                    continue
                                items = injury.json().get("items", [])
                                if items:
                                    status = str(items[0].get("status", "")).lower()
                                    if status in ("out", "injured reserve"):
                                        unavailable.append(name)

                    return {
                        "league": league_name,
                        "broadcast": ", ".join(dict.fromkeys(broadcasts))[:150],
                        "season_type": season_type,
                        "stars": ", ".join(stars[:6]),
                        "unavailable": ", ".join(dict.fromkeys(unavailable)),
                    }
            except requests.RequestException:
                continue
        return {}

    @staticmethod
    def _team_names_match(name1, name2):
        a = name1.lower().strip()
        b = name2.lower().strip()
        return a == b or a in b or b in a
    
    def get_today_games(self) -> List[RawGame]:
        """Busca todos os jogos de hoje"""
        games = []
        
        # NBA
        games.extend(self._scrape_nba())
        
        # NFL
        games.extend(self._scrape_nfl())
        
        # Futebol
        games.extend(self._scrape_soccer())
        
        return games
    
    def _scrape_nba(self) -> List[RawGame]:
        """Busca a agenda NBA usando os horários oficiais publicados pela ESPN."""
        games = []
        
        try:
            hoje = datetime.now(self.timezone)
            events = fetch_nba_schedule(hoje, self.timezone)
            print(f"   📊 Encontrados {len(events)} jogos na ESPN")

            for event in events:
                if event.status == "finished" or (
                    event.status == "scheduled" and event.datetime < datetime.now(self.timezone)
                ):
                    continue
                games.append(RawGame(
                    sport="NBA",
                    league="NBA",
                    home_team=event.home_team,
                    away_team=event.away_team,
                    datetime=event.datetime,
                    status=event.status,
                    broadcast=event.broadcast or None,
                    season_type=event.season_type or None,
                    stars=event.stars or None,
                    unavailable_players=event.unavailable_players or None,
                    unavailable_star_players=event.unavailable_star_players,
                    unavailable_player_labels=event.unavailable_player_labels,
                    home_team_id=event.home_team_id or None,
                    away_team_id=event.away_team_id or None,
                    season_year=event.season_year or None,
                    home_team_abbreviation=event.home_team_abbreviation or None,
                    away_team_abbreviation=event.away_team_abbreviation or None,
                    home_back_to_back=event.home_back_to_back,
                    away_back_to_back=event.away_back_to_back,
                ))
                print(
                    f"   ✅ {event.away_team} @ {event.home_team} - "
                    f"{event.datetime.strftime('%H:%M')} ({event.status})"
                )

            print(f"✅ NBA (ESPN Brasil): {len(games)} jogos")
            
        except Exception as e:
            print(f"❌ Erro ao scrapear NBA: {e}")
            import traceback
            traceback.print_exc()
        
        return games
    
    def _scrape_nfl(self) -> List[RawGame]:
        """Busca jogos da NFL pela API oficial da ESPN."""
        games = []
        hoje = datetime.now(self.timezone)
        date_param = hoje.strftime("%Y%m%d")
        url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"

        print(f"   📅 Data: {hoje.strftime('%d/%m/%Y')}")

        try:
            response = requests.get(url, params={"dates": date_param}, headers=self.headers, timeout=15)
            response.raise_for_status()
            payload = response.json()

            league_name = "National Football League"
            season_type = "Temporada regular"
            season_year = hoje.year
            if payload.get("leagues"):
                league = payload["leagues"][0]
                league_name = league.get("name") or league_name
                season = league.get("season", {})
                season_year = season.get("year") or season_year
                season_type_data = season.get("type", {})
                if isinstance(season_type_data, dict):
                    season_type = season_type_data.get("name") or season_type
            season_type = {
                "Regular Season": "Temporada regular",
                "Preseason": "Pre-temporada",
                "Postseason": "Playoffs",
            }.get(season_type, season_type)
            injury_report = fetch_team_unavailable_players(
                "football/nfl",
                int(season_year),
            )

            for event in payload.get("events", []):
                competition = event["competitions"][0]
                competitors = competition["competitors"]
                home = next((c for c in competitors if c["homeAway"] == "home"), None)
                away = next((c for c in competitors if c["homeAway"] == "away"), None)
                if not home or not away:
                    continue

                event_date = datetime.fromisoformat(event["date"].replace("Z", "+00:00"))
                game_time = event_date.astimezone(self.timezone)
                if game_time.date() != hoje.date():
                    continue

                status_name = competition["status"]["type"]["name"]
                status_map = {
                    "STATUS_SCHEDULED": "scheduled",
                    "STATUS_IN_PROGRESS": "live",
                    "STATUS_END_PERIOD": "live",
                    "STATUS_FINAL": "finished",
                }
                status = status_map.get(status_name, "scheduled")
                if status == "finished":
                    continue
                if status == "scheduled" and game_time < datetime.now(self.timezone):
                    continue

                home_team = home["team"].get("displayName") or home["team"].get("name")
                away_team = away["team"].get("displayName") or away["team"].get("name")
                if not home_team or not away_team:
                    continue

                broadcasts = []
                for broadcast in competition.get("broadcasts", []):
                    broadcasts.extend(broadcast.get("names", []))

                stars = []
                for competitor in (home, away):
                    for category in competitor.get("leaders", []):
                        for leader in category.get("leaders", [])[:1]:
                            athlete = leader.get("athlete", {})
                            name = format_athlete_label(
                                athlete,
                                competitor.get("team", {}).get("abbreviation", ""),
                                "NFL",
                            )
                            value = leader.get("displayValue")
                            if name:
                                label = f"{name} ({value})" if value else name
                                if label not in stars:
                                    stars.append(label)
                unavailable = []
                if injury_report is not None:
                    unavailable.extend(
                        add_roster_jersey_numbers(
                            "football/nfl",
                            str(home["team"].get("id", "")),
                            injury_report.get(str(home["team"].get("id", "")), []),
                        )
                    )
                    unavailable.extend(
                        add_roster_jersey_numbers(
                            "football/nfl",
                            str(away["team"].get("id", "")),
                            injury_report.get(str(away["team"].get("id", "")), []),
                        )
                    )

                games.append(RawGame(
                    sport="NFL",
                    league=league_name,
                    home_team=home_team,
                    away_team=away_team,
                    datetime=game_time,
                    status=status,
                    broadcast=", ".join(dict.fromkeys(broadcasts))[:150] or None,
                    season_type=season_type,
                    stars=", ".join(stars[:6]) or None,
                    unavailable_players=", ".join(
                        dict.fromkeys(player.name for player in unavailable)
                    ) or None,
                    unavailable_player_labels=[
                        player.display_label for player in unavailable
                    ] if injury_report is not None else None,
                    home_team_id=str(home["team"].get("id", "")) or None,
                    away_team_id=str(away["team"].get("id", "")) or None,
                    season_year=int(season_year),
                    home_team_abbreviation=home["team"].get("abbreviation") or None,
                    away_team_abbreviation=away["team"].get("abbreviation") or None,
                ))
                print(f"   ✅ {away_team} @ {home_team} - {game_time.strftime('%H:%M')} ({status})")

            if injury_report is not None and games:
                players_by_game = []
                all_players = {}
                for index, game in enumerate(games):
                    unavailable = (
                        injury_report.get(game.home_team_id or "", [])
                        + injury_report.get(game.away_team_id or "", [])
                    )
                    players_by_game.append((index, unavailable))
                    all_players.update(
                        (player.athlete_id, player)
                        for player in unavailable
                        if player.athlete_id
                    )
                star_summaries = fetch_impactful_absence_summaries(
                    "football/nfl",
                    int(season_year),
                    list(all_players.values()),
                )
                for index, unavailable in players_by_game:
                    games[index] = replace(
                        games[index],
                        unavailable_star_players=[
                            star_summaries[player.athlete_id]
                            for player in unavailable
                            if player.athlete_id in star_summaries
                        ],
                    )

            print(f"✅ NFL (ESPN API): {len(games)} jogos")
        except requests.RequestException as error:
            print(f"❌ Erro ao buscar NFL pela ESPN API: {error}")
        except (KeyError, TypeError, ValueError) as error:
            print(f"❌ Erro processando agenda NFL: {error}")

        return games
    
    def _scrape_soccer(self) -> List[RawGame]:
        """Busca jogos de futebol pela API oficial da ESPN."""
        games = []
        hoje = datetime.now(self.timezone)
        date_param = hoje.strftime("%Y%m%d")
        sources = [
            ("eng.1", "Premier League"),
            ("esp.1", "La Liga"),
            ("ita.1", "Serie A"),
            ("ger.1", "Bundesliga"),
            ("fra.1", "Ligue 1"),
            ("bra.1", "Brasileirao"),
            ("arg.1", "Liga Argentina"),
            ("uefa.champions", "UEFA Champions League"),
            ("uefa.europa", "UEFA Europa League"),
            ("conmebol.libertadores", "Copa Libertadores"),
        ]

        print(f"   📅 Data: {hoje.strftime('%d/%m/%Y')}")
        seen = set()

        def fetch_league_scoreboard(source):
            slug, fallback_league = source
            url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/scoreboard"
            response = requests.get(url, params={"dates": date_param}, timeout=8)
            response.raise_for_status()
            return slug, fallback_league, response.json()

        with ThreadPoolExecutor(max_workers=8) as executor:
            scoreboard_futures = [
                executor.submit(fetch_league_scoreboard, source)
                for source in sources
            ]
            scoreboards = []
            for future in as_completed(scoreboard_futures):
                try:
                    scoreboards.append(future.result())
                except (requests.RequestException, ValueError):
                    continue

        for slug, fallback_league, payload in scoreboards:
            try:
                league_name = fallback_league
                season_type = "Temporada regular"
                season_year = hoje.year
                if payload.get("leagues"):
                    league = payload["leagues"][0]
                    league_name = league.get("name") or fallback_league
                    season = league.get("season", {})
                    season_year = season.get("year") or season_year
                    season_type_data = season.get("type", {})
                    if isinstance(season_type_data, dict):
                        season_type = season_type_data.get("name") or season_type

                for event in payload.get("events", []):
                    competition = event["competitions"][0]
                    competitors = competition["competitors"]
                    home = next((c for c in competitors if c["homeAway"] == "home"), None)
                    away = next((c for c in competitors if c["homeAway"] == "away"), None)
                    if not home or not away:
                        continue

                    event_date = datetime.fromisoformat(event["date"].replace("Z", "+00:00"))
                    game_time = event_date.astimezone(self.timezone)
                    if game_time.date() != hoje.date():
                        continue

                    status_name = competition["status"]["type"]["name"]
                    if status_name in ("STATUS_FINAL", "STATUS_FULL_TIME"):
                        continue
                    status = "live" if "IN_PROGRESS" in status_name or "LIVE" in status_name else "scheduled"

                    if status == "scheduled" and game_time < datetime.now(self.timezone):
                        continue

                    home_team = home["team"].get("displayName") or home["team"].get("name")
                    away_team = away["team"].get("displayName") or away["team"].get("name")
                    if not home_team or not away_team:
                        continue

                    key = (slug, home_team.casefold(), away_team.casefold(), game_time.strftime("%Y%m%d%H%M"))
                    if key in seen:
                        continue
                    seen.add(key)

                    broadcasts = []
                    for broadcast in competition.get("broadcasts", []):
                        broadcasts.extend(broadcast.get("names", []))

                    stars = []
                    for competitor in (home, away):
                        for category in competitor.get("leaders", []):
                            for leader in category.get("leaders", [])[:1]:
                                athlete = leader.get("athlete", {})
                                name = format_athlete_label(
                                    athlete,
                                    competitor.get("team", {}).get("abbreviation", ""),
                                    "SOCCER",
                                )
                                value = leader.get("displayValue")
                                if name:
                                    label = f"{name} ({value})" if value else name
                                    if label not in stars:
                                        stars.append(label)

                    games.append(RawGame(
                        sport="SOCCER",
                        league=league_name,
                        home_team=home_team,
                        away_team=away_team,
                        datetime=game_time,
                        status=status,
                        broadcast=", ".join(dict.fromkeys(broadcasts))[:150] or None,
                        season_type=season_type,
                        stars=", ".join(stars[:6]) or None,
                        home_team_id=str(home["team"].get("id", "")) or None,
                        away_team_id=str(away["team"].get("id", "")) or None,
                        season_year=int(season_year),
                        home_team_abbreviation=home["team"].get("abbreviation") or None,
                        away_team_abbreviation=away["team"].get("abbreviation") or None,
                    ))
                    print(f"   ✅ {away_team} @ {home_team} - {game_time.strftime('%H:%M')} ({status})")
            except requests.RequestException:
                continue
            except (KeyError, TypeError, ValueError) as error:
                print(f"   ⚠️  Erro processando {slug}: {error}")
                continue

        print(f"✅ Futebol (ESPN API): {len(games)} jogos")
        return games
