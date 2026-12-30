from datetime import datetime
import pytz
from src.scrapers.base_scraper import BaseScraper
from src.core.models import Game
from src.core.espn_nba_schedule import NBAScheduleEvent, fetch_nba_schedule
from typing import List


class NBAScraper(BaseScraper):
    """Scraper para jogos da NBA"""
    
    def __init__(self):
        super().__init__()
        self.timezone = pytz.timezone('America/Sao_Paulo')
    
    def scrape_today_games(self) -> List[Game]:
        """Busca os jogos do dia na API oficial de placares da ESPN."""
        games = []
        
        try:
            events = fetch_nba_schedule(datetime.now(self.timezone), self.timezone)
            print(f"   ESPN NBA: encontrados {len(events)} eventos")

            for event in events:
                if event.status == "finished":
                    continue
                games.append(self._build_nba_game(event))
            
        except Exception as e:
            print(f"Erro no scraper de NBA: {e}")
        
        return games
    
    def _build_nba_game(self, event: NBAScheduleEvent) -> Game:
        """Build a game using ESPN's event time without guessing a fallback."""
        importance, context, stakes = self._analyze_nba_importance(
            event.home_team, event.away_team
        )

        return Game(
            league="NBA",
            sport="NBA",
            home_team=event.home_team,
            away_team=event.away_team,
            datetime=event.datetime,
            importance_score=importance,
            context=context,
            stakes=stakes,
        )
    
    def _analyze_nba_importance(self, home: str, away: str) -> tuple:
        """Analisa importância do jogo de NBA"""
        importance = 6.0  # NBA já é importante por padrão
        context_parts = []
        stakes = "Vitória conta para classificação aos playoffs"
        
        # Times top (contenders ao título)
        contenders = ['Lakers', 'Celtics', 'Warriors', 'Bucks', 'Nuggets', 
                     '76ers', 'Suns', 'Heat', 'Mavericks', 'Clippers']
        
        home_contender = any(team in home for team in contenders)
        away_contender = any(team in away for team in contenders)
        
        if home_contender and away_contender:
            importance += 2.5
            context_parts.append("Confronto direto entre candidatos ao título")
            stakes = "Jogo pode definir vantagem de mando nos playoffs"
        elif home_contender or away_contender:
            importance += 1.0
            context_parts.append("Time forte em ação")
        
        # Rivalidades clássicas
        rivalries = [
            ('Lakers', 'Celtics'),
            ('Lakers', 'Clippers'),
            ('Warriors', 'Lakers'),
            ('Heat', 'Celtics'),
            ('76ers', 'Celtics')
        ]
        
        for team1, team2 in rivalries:
            if (team1 in home and team2 in away) or (team2 in home and team1 in away):
                importance += 1.5
                context_parts.append("Rivalidade histórica da NBA")
                break
        
        # Times com estrelas
        star_teams = ['Lakers', 'Warriors', 'Mavericks', 'Bucks', '76ers']
        if any(team in home or team in away for team in star_teams):
            context_parts.append("Time com astros da liga")
        
        if not context_parts:
            context_parts.append("Jogo da temporada regular da NBA")
        
        importance = min(importance, 10.0)
        
        return round(importance, 1), " | ".join(context_parts), stakes
