"""
Sports API Client - Busca jogos de APIs esportivas reais
"""
import os
import requests
from datetime import datetime, timedelta
from typing import List, Optional, Dict
import pytz
from dataclasses import dataclass


@dataclass
class TeamStanding:
    """Posição do time na tabela"""
    position: Optional[int]
    team_name: str
    points: Optional[int] = None
    wins: Optional[int] = None
    losses: Optional[int] = None
    win_percentage: Optional[float] = None
    conference: Optional[str] = None


@dataclass
class RawGame:
    """Jogo bruto da API"""
    sport: str
    league: str
    home_team: str
    away_team: str
    datetime: datetime
    status: str  # scheduled, live, finished
    home_standing: Optional[TeamStanding] = None
    away_standing: Optional[TeamStanding] = None
    is_rivalry: bool = False
    venue: Optional[str] = None
    broadcast: Optional[str] = None
    season_type: Optional[str] = None
    stars: Optional[str] = None
    unavailable_players: Optional[str] = None
    home_team_id: Optional[str] = None
    away_team_id: Optional[str] = None
    season_year: Optional[int] = None
    unavailable_star_players: Optional[List[str]] = None
    unavailable_player_labels: Optional[List[str]] = None
    home_back_to_back: bool = False
    away_back_to_back: bool = False
    home_team_abbreviation: Optional[str] = None
    away_team_abbreviation: Optional[str] = None


class SportsAPIClient:
    """Cliente unificado para APIs esportivas"""
    
    def __init__(self):
        self.timezone = pytz.timezone('America/Sao_Paulo')
        self.api_football_key = os.getenv('API_FOOTBALL_KEY')
        
    def get_today_games(self) -> List[RawGame]:
        """Busca todos os jogos de hoje de todas as fontes"""
        games = []
        
        # NBA (ESPN API - pública)
        games.extend(self._get_nba_games())
        
        # NFL (ESPN API - pública)
        games.extend(self._get_nfl_games())
        
        # Futebol (ESPN API ou API-Football)
        games.extend(self._get_football_games())
        
        return games
    
    def _get_nba_games(self) -> List[RawGame]:
        """Busca jogos da NBA via ESPN API"""
        games = []
        
        try:
            # ESPN API é pública - mas pode ser lenta, aumentar timeout
            url = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
            
            print(f"   📡 Buscando NBA de: {url}")
            response = requests.get(url, timeout=30)  # Timeout maior
            
            if response.status_code != 200:
                print(f"   ⚠️  ESPN retornou status {response.status_code}")
                return games
                
            data = response.json()
            
            for event in data.get('events', []):
                try:
                    competition = event['competitions'][0]
                    
                    # Horário
                    game_time_str = event['date']
                    game_time_utc = datetime.strptime(game_time_str, '%Y-%m-%dT%H:%M%z')
                    game_time_br = game_time_utc.astimezone(self.timezone)
                    
                    # Times
                    home_team = competition['competitors'][0] if competition['competitors'][0]['homeAway'] == 'home' else competition['competitors'][1]
                    away_team = competition['competitors'][1] if competition['competitors'][1]['homeAway'] == 'away' else competition['competitors'][0]
                    
                    # Standing
                    home_standing = None
                    away_standing = None
                    
                    if 'records' in home_team:
                        record = home_team['records'][0]['summary']  # Ex: "25-15"
                        wins, losses = map(int, record.split('-'))
                        home_standing = TeamStanding(
                            position=0,  # ESPN não fornece posição direta
                            team_name=home_team['team']['displayName'],
                            wins=wins,
                            losses=losses,
                            win_percentage=wins / (wins + losses) if (wins + losses) > 0 else 0
                        )
                    
                    if 'records' in away_team:
                        record = away_team['records'][0]['summary']
                        wins, losses = map(int, record.split('-'))
                        away_standing = TeamStanding(
                            position=0,
                            team_name=away_team['team']['displayName'],
                            wins=wins,
                            losses=losses,
                            win_percentage=wins / (wins + losses) if (wins + losses) > 0 else 0
                        )
                    
                    # Status
                    status_type = competition['status']['type']['name']
                    status_map = {
                        'STATUS_SCHEDULED': 'scheduled',
                        'STATUS_IN_PROGRESS': 'live',
                        'STATUS_FINAL': 'finished',
                        'STATUS_END_PERIOD': 'live'
                    }
                    status = status_map.get(status_type, 'scheduled')
                    
                    # Rivalidade (principais rivalidades NBA)
                    rivalries = [
                        ('Lakers', 'Celtics'),
                        ('Lakers', 'Clippers'),
                        ('Knicks', 'Nets'),
                        ('Warriors', 'Cavaliers'),
                        ('Heat', 'Spurs')
                    ]
                    
                    home_name = home_team['team']['displayName']
                    away_name = away_team['team']['displayName']
                    is_rivalry = any(
                        (r1 in home_name and r2 in away_name) or (r2 in home_name and r1 in away_name)
                        for r1, r2 in rivalries
                    )
                    
                    # Transmissão
                    broadcast = None
                    if 'broadcasts' in competition and competition['broadcasts']:
                        channels = [b.get('names', [''])[0] for b in competition['broadcasts'] if b.get('names')]
                        broadcast = ', '.join(channels[:2])  # Primeiros 2 canais
                    
                    games.append(RawGame(
                        sport='NBA',
                        league='NBA',
                        home_team=home_name,
                        away_team=away_name,
                        datetime=game_time_br,
                        status=status,
                        home_standing=home_standing,
                        away_standing=away_standing,
                        is_rivalry=is_rivalry,
                        broadcast=broadcast
                    ))
                    
                except Exception as e:
                    print(f"   ⚠️  Erro ao parsear jogo NBA: {e}")
                    continue
                    
            print(f"✅ NBA: {len(games)} jogos encontrados")
            
        except Exception as e:
            print(f"❌ Erro ao buscar jogos NBA: {e}")
        
        return games
    
    def _get_nfl_games(self) -> List[RawGame]:
        """Busca jogos da NFL via ESPN API"""
        games = []
        
        try:
            url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            for event in data.get('events', []):
                try:
                    competition = event['competitions'][0]
                    
                    # Horário
                    game_time_str = event['date']
                    game_time_utc = datetime.strptime(game_time_str, '%Y-%m-%dT%H:%M%z')
                    game_time_br = game_time_utc.astimezone(self.timezone)
                    
                    # Times
                    home_team = competition['competitors'][0] if competition['competitors'][0]['homeAway'] == 'home' else competition['competitors'][1]
                    away_team = competition['competitors'][1] if competition['competitors'][1]['homeAway'] == 'away' else competition['competitors'][0]
                    
                    # Standing
                    home_standing = None
                    away_standing = None
                    
                    if 'records' in home_team:
                        record = home_team['records'][0]['summary']
                        wins, losses = map(int, record.split('-'))
                        home_standing = TeamStanding(
                            position=0,
                            team_name=home_team['team']['displayName'],
                            wins=wins,
                            losses=losses,
                            win_percentage=wins / (wins + losses) if (wins + losses) > 0 else 0
                        )
                    
                    if 'records' in away_team:
                        record = away_team['records'][0]['summary']
                        wins, losses = map(int, record.split('-'))
                        away_standing = TeamStanding(
                            position=0,
                            team_name=away_team['team']['displayName'],
                            wins=wins,
                            losses=losses,
                            win_percentage=wins / (wins + losses) if (wins + losses) > 0 else 0
                        )
                    
                    # Status
                    status_type = competition['status']['type']['name']
                    status_map = {
                        'STATUS_SCHEDULED': 'scheduled',
                        'STATUS_IN_PROGRESS': 'live',
                        'STATUS_FINAL': 'finished',
                        'STATUS_END_PERIOD': 'live'
                    }
                    status = status_map.get(status_type, 'scheduled')
                    
                    # Rivalidade NFL
                    rivalries = [
                        ('Patriots', 'Jets'),
                        ('Cowboys', 'Eagles'),
                        ('Packers', 'Bears'),
                        ('49ers', 'Seahawks'),
                        ('Steelers', 'Ravens')
                    ]
                    
                    home_name = home_team['team']['displayName']
                    away_name = away_team['team']['displayName']
                    is_rivalry = any(
                        (r1 in home_name and r2 in away_name) or (r2 in home_name and r1 in away_name)
                        for r1, r2 in rivalries
                    )
                    
                    # Transmissão
                    broadcast = None
                    if 'broadcasts' in competition and competition['broadcasts']:
                        channels = [b.get('names', [''])[0] for b in competition['broadcasts'] if b.get('names')]
                        broadcast = ', '.join(channels[:2])
                    
                    games.append(RawGame(
                        sport='NFL',
                        league='NFL',
                        home_team=home_name,
                        away_team=away_name,
                        datetime=game_time_br,
                        status=status,
                        home_standing=home_standing,
                        away_standing=away_standing,
                        is_rivalry=is_rivalry,
                        broadcast=broadcast
                    ))
                    
                except Exception as e:
                    print(f"   ⚠️  Erro ao parsear jogo NFL: {e}")
                    continue
                    
            print(f"✅ NFL: {len(games)} jogos encontrados")
            
        except Exception as e:
            print(f"❌ Erro ao buscar jogos NFL: {e}")
        
        return games
    
    def _get_football_games(self) -> List[RawGame]:
        """Busca jogos de futebol via API-Football ou ESPN"""
        games = []
        
        # Tenta API-Football se tiver chave
        if self.api_football_key:
            games.extend(self._get_football_api_football())
        else:
            # Fallback: ESPN soccer
            games.extend(self._get_football_espn())
        
        return games
    
    def _get_football_api_football(self) -> List[RawGame]:
        """Busca futebol via API-Football (requer chave)"""
        games = []
        
        try:
            headers = {
                'x-rapidapi-key': self.api_football_key,
                'x-rapidapi-host': 'v3.football.api-sports.io'
            }
            
            today = datetime.now(self.timezone).strftime('%Y-%m-%d')
            
            # Ligas principais
            leagues = [
                71,  # Brasileirão Série A
                2,   # Champions League
                3,   # Copa Libertadores
                140, # La Liga
                39,  # Premier League
            ]
            
            for league_id in leagues:
                url = f"https://v3.football.api-sports.io/fixtures?league={league_id}&date={today}"
                response = requests.get(url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    for fixture in data.get('response', []):
                        try:
                            # Horário
                            game_time_str = fixture['fixture']['date']
                            game_time_utc = datetime.strptime(game_time_str, '%Y-%m-%dT%H:%M:%S%z')
                            game_time_br = game_time_utc.astimezone(self.timezone)
                            
                            # Status
                            status_short = fixture['fixture']['status']['short']
                            status_map = {
                                'NS': 'scheduled',  # Not Started
                                'TBD': 'scheduled',
                                '1H': 'live',
                                'HT': 'live',
                                '2H': 'live',
                                'ET': 'live',
                                'P': 'live',
                                'FT': 'finished',
                                'AET': 'finished',
                                'PEN': 'finished'
                            }
                            status = status_map.get(status_short, 'scheduled')
                            
                            games.append(RawGame(
                                sport='FUTEBOL',
                                league=fixture['league']['name'],
                                home_team=fixture['teams']['home']['name'],
                                away_team=fixture['teams']['away']['name'],
                                datetime=game_time_br,
                                status=status,
                                venue=fixture['fixture']['venue'].get('name')
                            ))
                            
                        except Exception as e:
                            print(f"   ⚠️  Erro ao parsear jogo futebol: {e}")
                            continue
            
            print(f"✅ Futebol (API-Football): {len(games)} jogos encontrados")
            
        except Exception as e:
            print(f"❌ Erro ao buscar futebol (API-Football): {e}")
        
        return games
    
    def _get_football_espn(self) -> List[RawGame]:
        """Fallback: Busca futebol via ESPN (limitado)"""
        games = []
        
        try:
            # Champions League
            url = "https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                for event in data.get('events', []):
                    try:
                        competition = event['competitions'][0]
                        
                        # Horário
                        game_time_str = event['date']
                        game_time_utc = datetime.strptime(game_time_str, '%Y-%m-%dT%H:%M%z')
                        game_time_br = game_time_utc.astimezone(self.timezone)
                        
                        # Times
                        home_team = competition['competitors'][0] if competition['competitors'][0]['homeAway'] == 'home' else competition['competitors'][1]
                        away_team = competition['competitors'][1] if competition['competitors'][1]['homeAway'] == 'away' else competition['competitors'][0]
                        
                        # Status
                        status_type = competition['status']['type']['name']
                        status_map = {
                            'STATUS_SCHEDULED': 'scheduled',
                            'STATUS_IN_PROGRESS': 'live',
                            'STATUS_FINAL': 'finished'
                        }
                        status = status_map.get(status_type, 'scheduled')
                        
                        games.append(RawGame(
                            sport='FUTEBOL',
                            league='UEFA Champions League',
                            home_team=home_team['team']['displayName'],
                            away_team=away_team['team']['displayName'],
                            datetime=game_time_br,
                            status=status
                        ))
                        
                    except Exception as e:
                        print(f"   ⚠️  Erro ao parsear jogo futebol (ESPN): {e}")
                        continue
            
            print(f"✅ Futebol (ESPN): {len(games)} jogos encontrados")
            
        except Exception as e:
            print(f"❌ Erro ao buscar futebol (ESPN): {e}")
        
        return games
