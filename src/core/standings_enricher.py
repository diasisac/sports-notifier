from typing import List
import requests
import pytz
from src.core.sports_api_client import RawGame, TeamStanding

class StandingsEnricher:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers = {"User-Agent": "Mozilla/5.0"}
    
    def enrich_games(self, g: List[RawGame]):
        print("\n🔄 Enriquecendo...")
        by_sd = {}
        for x in g:
            game_date = x.datetime
            if x.sport == "NBA":
                game_date = game_date.astimezone(pytz.timezone("America/New_York"))
            k = (x.sport, game_date.strftime("%Y%m%d"))
            by_sd.setdefault(k, []).append(x)
        for (sp, dt), gms in by_sd.items():
            if sp == "NBA":
                self._nba(gms, dt)
            elif sp == "NFL":
                self._nfl(gms, dt)
            elif sp == "SOCCER":
                self._soccer(gms)
        e = sum(1 for x in g if x.home_standing)
        print(f"   ✅ {e}/{len(g)} enriquecidos")
        return g
    
    def _match(self, n1, n2):
        a, b = n1.lower().strip(), n2.lower().strip()
        return a == b or a in b or b in a
    
    def _nba(self, gms, dt):
        try:
            standings = self._league_standings("basketball/nba")
            u = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
            evs = self.s.get(u, params={"dates": dt}, timeout=10).json().get("events", [])
            for ev in evs:
                cp = ev["competitions"][0]
                h = next((c for c in cp["competitors"] if c["homeAway"] == "home"), None)
                a = next((c for c in cp["competitors"] if c["homeAway"] == "away"), None)
                if not h or not a:
                    continue
                hn, an = h["team"]["displayName"], a["team"]["displayName"]
                for gm in gms:
                    if self._match(gm.home_team, hn) and self._match(gm.away_team, an):
                        gm.home_standing = self._standing_for(
                            h,
                            standings,
                            gm.home_team,
                        )
                        gm.away_standing = self._standing_for(
                            a,
                            standings,
                            gm.away_team,
                        )
                        break
            print(f"   ✅ NBA {dt}: {len(evs)} eventos")
        except Exception as e:
            print(f"   ⚠️ NBA: {str(e)[:40]}")
    
    def _nfl(self, gms, dt):
        try:
            standings = self._league_standings("football/nfl")
            u = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
            evs = self.s.get(u, params={"dates": dt}, timeout=10).json().get("events", [])
            for ev in evs:
                cp = ev["competitions"][0]
                h = next((c for c in cp["competitors"] if c["homeAway"]=="home"), None)
                a = next((c for c in cp["competitors"] if c["homeAway"]=="away"), None)
                if not h or not a: continue
                hn, an = h["team"]["displayName"], a["team"]["displayName"]
                for gm in gms:
                    if self._match(gm.home_team, hn) and self._match(gm.away_team, an):
                        gm.home_standing = self._standing_for(
                            h,
                            standings,
                            gm.home_team,
                        )
                        gm.away_standing = self._standing_for(
                            a,
                            standings,
                            gm.away_team,
                        )
                        break
            print(f"   ✅ NFL: {len(evs)} eventos")
        except Exception as e:
            print(f"   ⚠️ NFL: {str(e)[:40]}")

    def _league_standings(self, sport_path):
        url = f"https://site.api.espn.com/apis/v2/sports/{sport_path}/standings"
        try:
            response = self.s.get(url, timeout=12)
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict):
                raise ValueError("formato inesperado na resposta de classificação")

            standings = {}

            def collect(group, conference=None):
                group_name = group.get("name", "")
                group_abbreviation = str(group.get("abbreviation") or "")
                current_conference = (
                    self._conference_name(group_name, group_abbreviation)
                    or conference
                )
                entries = group.get("standings", {}).get("entries", [])
                for fallback_position, entry in enumerate(entries, 1):
                    team = entry.get("team", {})
                    team_id = team.get("id")
                    if team_id is None:
                        continue
                    stats = {
                        stat.get("name"): stat.get("value")
                        for stat in entry.get("stats", [])
                        if stat.get("name")
                    }
                    position = self._integer(
                        stats.get("playoffSeed")
                        or stats.get("rank")
                        or fallback_position
                    )
                    wins = self._integer(stats.get("wins"))
                    losses = self._integer(stats.get("losses"))
                    win_percentage = self._number(stats.get("winPercent"))
                    if (
                        win_percentage is None
                        and wins is not None
                        and losses is not None
                    ):
                        total = wins + losses
                        win_percentage = wins / total if total else 0.0
                    standings[str(team_id)] = TeamStanding(
                        position=position,
                        team_name=team.get("displayName") or team.get("name", ""),
                        wins=wins,
                        losses=losses,
                        win_percentage=win_percentage,
                        conference=current_conference,
                    )
                for child in group.get("children", []):
                    collect(child, current_conference)

            for child in payload.get("children", []):
                collect(child)
            return standings
        except (requests.RequestException, TypeError, ValueError) as error:
            print(f"   ⚠️ Classificação ESPN ({sport_path}): {error}")
            return {}

    @staticmethod
    def _conference_name(name, abbreviation):
        value = f"{name} {abbreviation}".casefold()
        abbreviation = str(abbreviation or "").casefold()
        if "western" in value or abbreviation == "west":
            return "Oeste"
        if "eastern" in value or abbreviation == "east":
            return "Leste"
        if "afc" in value:
            return "AFC"
        if "nfc" in value:
            return "NFC"
        return None

    def _standing_for(self, competitor, standings, team_name):
        team_id = str(competitor.get("team", {}).get("id", ""))
        standing = standings.get(team_id)
        if standing:
            return standing

        record = self._rec(competitor)
        if not record:
            return None
        wins, losses, win_percentage = record
        return TeamStanding(
            position=None,
            team_name=team_name,
            wins=wins,
            losses=losses,
            win_percentage=win_percentage,
        )

    @staticmethod
    def _integer(value):
        try:
            return int(float(value))
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _number(value):
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    def _soccer(self, gms):
        league_slugs = {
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
        grouped = {}
        for game in gms:
            slug = None
            for league_name, candidate_slug in league_slugs.items():
                if league_name.lower() in game.league.lower():
                    slug = candidate_slug
                    break
            if slug:
                grouped.setdefault(slug, []).append(game)

        for slug, games in grouped.items():
            try:
                url = f"https://site.api.espn.com/apis/v2/sports/soccer/{slug}/standings"
                data = self.s.get(url, timeout=12).json()
                entries = []
                for child in data.get("children", []):
                    standings = child.get("standings", {})
                    entries.extend(standings.get("entries", []))

                if not entries:
                    continue

                table = {}
                for position, entry in enumerate(entries, 1):
                    team = entry.get("team", {})
                    name = team.get("displayName") or team.get("name")
                    if not name:
                        continue
                    stats = {
                        stat.get("name"): stat
                        for stat in entry.get("stats", [])
                        if stat.get("name")
                    }
                    wins = int(stats.get("wins", {}).get("value", 0) or 0)
                    losses = int(stats.get("losses", {}).get("value", 0) or 0)
                    ties = int(stats.get("ties", {}).get("value", 0) or 0)
                    points = int(stats.get("points", {}).get("value", 0) or 0)
                    total = wins + losses + ties
                    table[name.casefold()] = TeamStanding(
                        position=position,
                        team_name=name,
                        points=points,
                        wins=wins,
                        losses=losses,
                        win_percentage=wins / total if total else 0,
                    )

                for game in games:
                    home = next(
                        (standing for name, standing in table.items()
                         if self._match(game.home_team, name)),
                        None,
                    )
                    away = next(
                        (standing for name, standing in table.items()
                         if self._match(game.away_team, name)),
                        None,
                    )
                    if home:
                        game.home_standing = home
                    if away:
                        game.away_standing = away
                print(f"   ✅ Futebol {slug}: {len(games)} jogos")
            except Exception as error:
                print(f"   ⚠️ Futebol {slug}: {str(error)[:40]}")
    
    def _rec(self, c):
        try:
            for r in c.get("records", []):
                if r.get("type") == "total":
                    w, l = map(int, r["summary"].split("-")[:2])
                    p = w/(w+l) if w+l else 0.5
                    return (w, l, p)
            return None
        except:
            return None
