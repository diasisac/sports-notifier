"""Builds factual game context from ESPN data already attached to each game."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import List, Optional

import pytz
import requests

from src.core.models import Game
from src.core.sports_api_client import RawGame, TeamStanding


_SOCCER_LEAGUES = {
    "Premier League": "eng.1",
    "La Liga": "esp.1",
    "Serie A": "ita.1",
    "Bundesliga": "ger.1",
    "Ligue 1": "fra.1",
    "Brasileirao": "bra.1",
    "Liga Argentina": "arg.1",
    "UEFA Champions League": "uefa.champions",
    "UEFA Europa League": "uefa.europa",
    "Copa Libertadores": "conmebol.libertadores",
}


class ContextEnricher:
    """Formats campaign and leader data without generating unsupported claims."""

    def __init__(self):
        self.timezone = pytz.timezone("America/Sao_Paulo")
        self._recent_games_cache = {}
        print("✅ Contexto baseado nos dados estruturados da ESPN")

    def enrich_game(self, game: RawGame, importance_score: float) -> Game:
        stars = self._available_stars(game.stars, game.unavailable_players)
        current_year = datetime.now(self.timezone).year
        with ThreadPoolExecutor(max_workers=2) as executor:
            recent_results = list(executor.map(
                lambda team: self._recent_results(game, team, current_year),
                (
                    (game.home_team_id, game.home_team),
                    (game.away_team_id, game.away_team),
                ),
            ))
        head_to_head_text = self._head_to_head_results(game, current_year)
        _, _, head_to_head = head_to_head_text.partition("\n")

        recent_lines = []
        for result in recent_results:
            team_name, separator, history = result.partition(": ")
            if not separator:
                recent_lines.append(result)
                continue
            results = [item.strip() for item in history.split(", ") if item.strip()]
            if len(results) == 1 and results[0].startswith(
                (
                    "resultados recentes indisponíveis",
                    "sem resultados concluídos encontrados",
                )
            ):
                recent_lines.append(f"{team_name}\n{results[0]}")
                continue
            recent_lines.append(f"{team_name}\n" + "\n".join(results))

        home_campaign = self._format_team_info(
            game.sport,
            game.home_team_abbreviation or game.home_team,
            game.home_standing,
        )
        away_campaign = self._format_team_info(
            game.sport,
            game.away_team_abbreviation or game.away_team,
            game.away_standing,
        )
        campaign = f"{home_campaign}\n{away_campaign}"
        recent_results_text = "\n\n".join(recent_lines)
        context_parts = [
            "Campanha atual na ESPN:\n" + campaign,
            "🏁 Últimos jogos concluídos (até 5, mais recente primeiro):\n"
            + recent_results_text,
            head_to_head_text,
        ]
        if stars:
            stat_lines = self._split_star_entries(stars)
            context_parts.append(
                "📈 Destaques estatísticos da ESPN:\n" + "\n".join(stat_lines)
            )
        else:
            context_parts.append("📈 Destaques estatísticos: indisponíveis na ESPN.")

        return Game(
            league=f"{game.league} - {game.season_type}" if game.season_type else game.league,
            sport=game.sport,
            home_team=game.home_team,
            away_team=game.away_team,
            datetime=game.datetime,
            importance_score=importance_score,
            context="\n\n".join(context_parts),
            stakes=game.season_type or "",
            venue=game.venue,
            broadcast=game.broadcast,
            stars=stars,
            unavailable_players=game.unavailable_players,
            unavailable_star_players=game.unavailable_star_players,
            unavailable_player_labels=game.unavailable_player_labels,
            campaign=campaign,
            recent_results=recent_results_text,
            head_to_head=head_to_head,
            home_team_abbreviation=game.home_team_abbreviation,
            away_team_abbreviation=game.away_team_abbreviation,
        )

    def _recent_results(self, game: RawGame, team, current_year: int) -> str:
        team_id, team_name = team
        if not team_id:
            return f"{team_name}: resultados recentes indisponíveis"

        try:
            sport_path = self._sport_path(game)
        except ValueError as error:
            print(f"   ⚠️  Últimos jogos ESPN ({team_name}): {error}")
            return f"{team_name}: resultados recentes indisponíveis"
        season_year = game.season_year or current_year
        completed_by_id = {}
        for year in range(season_year, season_year - 3, -1):
            events = self._team_schedule_events(
                sport_path,
                team_id,
                team_name,
                year,
            )
            if events is None:
                continue
            for event_datetime, event_id, result in self._completed_team_results(
                events,
                team_id,
                game.datetime,
            ):
                completed_by_id[event_id] = (event_datetime, result)
            if len(completed_by_id) >= 5:
                break

        completed = sorted(
            completed_by_id.values(),
            key=lambda result: result[0],
            reverse=True,
        )
        recent = [result for _, result in completed[:5]]
        if not recent:
            return f"{team_name}: sem resultados concluídos encontrados"
        return f"{team_name}: " + ", ".join(recent)

    def _completed_team_results(self, events, team_id, game_datetime):
        completed = []
        for event in events:
            try:
                event_datetime = datetime.fromisoformat(
                    event["date"].replace("Z", "+00:00")
                ).astimezone(self.timezone)
                if event_datetime >= game_datetime:
                    continue

                competition = event["competitions"][0]
                if not competition["status"]["type"].get("completed"):
                    continue
                competitors = competition["competitors"]
                own = next(
                    (
                        competitor for competitor in competitors
                        if str(competitor.get("team", {}).get("id")) == str(team_id)
                    ),
                    None,
                )
                if not own:
                    continue
                opponent = next(
                    competitor for competitor in competitors if competitor is not own
                )
                own_score = self._score_value(own.get("score"))
                opponent_score = self._score_value(opponent.get("score"))
                if own_score is None or opponent_score is None:
                    continue
                if own_score == opponent_score:
                    result = "E"
                elif own.get("winner") is True:
                    result = "V"
                elif opponent.get("winner") is True:
                    result = "D"
                else:
                    result = "V" if own_score > opponent_score else "D"

                opponent_name = (
                    opponent.get("team", {}).get("shortDisplayName")
                    or opponent.get("team", {}).get("displayName")
                    or "adversário"
                )
                event_id = str(
                    event.get("id")
                    or f"{event_datetime.isoformat()}-{team_id}-"
                    f"{opponent.get('team', {}).get('id', '')}"
                )
                result_emoji = {"V": "✅", "D": "❌", "E": "🤝"}[result]
                result_text = (
                    f"{result_emoji} {self._format_score(own_score)}-"
                    f"{self._format_score(opponent_score)} {opponent_name}"
                )
                completed.append((event_datetime, event_id, result_text))
            except (KeyError, IndexError, StopIteration, TypeError, ValueError):
                continue
        return completed

    def _team_schedule_events(
        self,
        sport_path: str,
        team_id: str,
        team_name: str,
        season_year: int,
    ) -> Optional[List[dict]]:
        cache_key = (sport_path, season_year, str(team_id))
        if cache_key not in self._recent_games_cache:
            url = (
                f"https://site.api.espn.com/apis/site/v2/sports/{sport_path}/"
                f"teams/{team_id}/schedule"
            )
            try:
                response = requests.get(
                    url,
                    params={"season": season_year},
                    timeout=12,
                )
                response.raise_for_status()
                payload = response.json()
                events = payload.get("events") if isinstance(payload, dict) else None
                if not isinstance(events, list):
                    raise ValueError("formato inesperado na resposta de agenda")
                self._recent_games_cache[cache_key] = events
            except (requests.RequestException, ValueError) as error:
                print(f"   ⚠️  Agenda ESPN ({team_name}, {season_year}): {error}")
                self._recent_games_cache[cache_key] = None
        return self._recent_games_cache[cache_key]

    def _head_to_head_results(self, game: RawGame, current_year: int) -> str:
        heading = "🤝 Últimos confrontos diretos (até 5, mais recentes primeiro):"
        if not game.home_team_id or not game.away_team_id:
            return f"{heading}\nConfrontos diretos indisponíveis na ESPN."

        try:
            sport_path = self._sport_path(game)
        except ValueError as error:
            print(f"   ⚠️  Confrontos diretos ESPN: {error}")
            return f"{heading}\nConfrontos diretos indisponíveis na ESPN."

        season_year = game.season_year or current_year
        seasons_to_search = {
            "NBA": 4,
            "NFL": 10,
        }.get(game.sport, 6)
        season_years = list(
            range(season_year, season_year - seasons_to_search, -1)
        )
        games_by_id = {}

        for batch_start in range(0, seasons_to_search, 3):
            batch_years = season_years[batch_start:batch_start + 3]
            with ThreadPoolExecutor(max_workers=3) as executor:
                schedules = list(executor.map(
                    lambda year: self._team_schedule_events(
                        sport_path,
                        game.home_team_id,
                        game.home_team,
                        year,
                    ),
                    batch_years,
                ))

            for events in schedules:
                if events is None:
                    continue
                for event in events:
                    try:
                        event_datetime = datetime.fromisoformat(
                            event["date"].replace("Z", "+00:00")
                        ).astimezone(self.timezone)
                        if event_datetime >= game.datetime:
                            continue

                        competition = event["competitions"][0]
                        if not competition["status"]["type"].get("completed"):
                            continue
                        competitors = competition["competitors"]
                        home = next(
                            (
                                competitor for competitor in competitors
                                if str(competitor.get("team", {}).get("id"))
                                == str(game.home_team_id)
                            ),
                            None,
                        )
                        away = next(
                            (
                                competitor for competitor in competitors
                                if str(competitor.get("team", {}).get("id"))
                                == str(game.away_team_id)
                            ),
                            None,
                        )
                        if not home or not away:
                            continue

                        home_score = self._score_value(home.get("score"))
                        away_score = self._score_value(away.get("score"))
                        if home_score is None or away_score is None:
                            continue
                        event_date = event_datetime.strftime("%d/%m/%Y")
                        if home_score > away_score:
                            winner_emoji = "✅"
                            winner_abbreviation = (
                                home.get("team", {}).get("abbreviation")
                                or game.home_team_abbreviation
                                or game.home_team
                            )
                        elif away_score > home_score:
                            winner_emoji = "✅"
                            winner_abbreviation = (
                                away.get("team", {}).get("abbreviation")
                                or game.away_team_abbreviation
                                or game.away_team
                            )
                        else:
                            winner_emoji = "🤝"
                            winner_abbreviation = "EMPATE"
                        competition_type = self._competition_type(event, competition)
                        games_by_id[str(event.get("id", event_datetime.isoformat()))] = (
                            event_datetime,
                            f"{event_date} {self._format_score(home_score)}-"
                            f"{self._format_score(away_score)} {winner_emoji} "
                            f"{winner_abbreviation} "
                            f"({competition_type})",
                        )
                    except (KeyError, IndexError, StopIteration, TypeError, ValueError):
                        continue

            if len(games_by_id) >= 5:
                break

        recent = sorted(
            games_by_id.values(),
            key=lambda result: result[0],
            reverse=True,
        )[:5]
        if not recent:
            return f"{heading}\nNenhum confronto anterior encontrado na ESPN."
        return heading + "\n" + "\n".join(result for _, result in recent)

    @staticmethod
    def _competition_type(event: dict, competition: dict) -> str:
        for note in competition.get("notes", []):
            headline = note.get("headline")
            if headline:
                return ContextEnricher._localize_competition_type(headline)

        competition_type = competition.get("type", {})
        if isinstance(competition_type, dict):
            for key in ("text", "name", "displayName"):
                if competition_type.get(key):
                    return ContextEnricher._localize_competition_type(
                        competition_type[key]
                    )

        season = event.get("season", {})
        season_type = season.get("type", {}) if isinstance(season, dict) else {}
        if isinstance(season_type, dict):
            for key in ("name", "displayName", "abbreviation"):
                if season_type.get(key):
                    return ContextEnricher._localize_competition_type(
                        season_type[key]
                    )
        elif isinstance(season_type, str) and season_type:
            return ContextEnricher._localize_competition_type(season_type)
        return "tipo não informado"

    @staticmethod
    def _localize_competition_type(competition_type: str) -> str:
        translations = (
            ("standard", "Temporada regular"),
            ("regular season", "Temporada regular"),
            ("preseason", "Pré-temporada"),
            ("postseason", "Playoffs"),
        )
        normalized = competition_type.casefold()
        for source, target in translations:
            start = normalized.find(source)
            if start >= 0:
                return (
                    competition_type[:start]
                    + target
                    + competition_type[start + len(source):]
                )
        return competition_type

    @staticmethod
    def _sport_path(game: RawGame) -> str:
        if game.sport == "NBA":
            return "basketball/nba"
        if game.sport == "NFL":
            return "football/nfl"
        league = game.league.casefold()
        if "brasil" in league or "brasileir" in league:
            return "soccer/bra.1"
        for league_name, slug in _SOCCER_LEAGUES.items():
            if league_name.casefold() in league:
                return f"soccer/{slug}"
        raise ValueError(f"Liga sem endpoint ESPN de agenda: {game.league}")

    @staticmethod
    def _score_value(score):
        if isinstance(score, dict):
            score = score.get("value", score.get("displayValue"))
        try:
            return float(score)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _format_score(score: float) -> str:
        return str(int(score)) if score.is_integer() else str(score)

    @staticmethod
    def _format_team_info(
        sport: str,
        team_name: str,
        standing: Optional[TeamStanding],
    ) -> str:
        if not standing:
            return f"{team_name}: campanha indisponível"

        if sport in ("NBA", "NFL") and standing.wins is not None:
            record = f"{standing.wins}-{standing.losses or 0}"
            if standing.win_percentage is not None:
                result = f"{team_name} {record} ({standing.win_percentage:.1%})"
            else:
                result = f"{team_name} {record}"
            if standing.position is not None:
                result += f" *POS* {standing.position}"
            if standing.conference:
                result += f" • *CONF* {standing.conference}"
            return result

        if standing.position:
            result = f"{team_name} *POS* {standing.position}"
            if standing.points is not None:
                result += f", {standing.points} pontos"
            return result

        return f"{team_name}: campanha indisponível"

    @staticmethod
    def _available_stars(
        stars: Optional[str],
        unavailable_players: Optional[str],
    ) -> Optional[str]:
        if not stars:
            return None

        unavailable = {
            name.strip().casefold()
            for name in (unavailable_players or "").split(",")
            if name.strip()
        }
        entries = ContextEnricher._split_star_entries(stars)
        available = []
        seen_names = set()
        for entry in entries:
            name = entry.split(" (", 1)[0].strip()
            normalized_name = name.casefold()
            if not name or normalized_name in seen_names:
                continue
            if any(
                name.casefold() == absent
                or name.casefold() in absent
                or absent in name.casefold()
                for absent in unavailable
            ):
                continue
            seen_names.add(normalized_name)
            available.append(entry)
        return ", ".join(available) or None

    @staticmethod
    def _split_star_entries(stars: str) -> List[str]:
        entries = []
        start = 0
        parentheses_depth = 0
        for index, character in enumerate(stars):
            if character == "(":
                parentheses_depth += 1
            elif character == ")":
                parentheses_depth = max(0, parentheses_depth - 1)
            elif character == "," and parentheses_depth == 0:
                entry = stars[start:index].strip()
                if entry:
                    entries.append(entry)
                start = index + 1
        final_entry = stars[start:].strip()
        if final_entry:
            entries.append(final_entry)
        return entries
