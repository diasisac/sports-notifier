from datetime import datetime, timedelta
import pytz
from bs4 import BeautifulSoup
from src.scrapers.base_scraper import BaseScraper
from src.core.models import Game
from typing import List


class NFLScraper(BaseScraper):
    """Scraper para jogos da NFL"""
    
    def __init__(self):
        super().__init__()
        self.timezone = pytz.timezone('America/Sao_Paulo')
    
    def scrape_today_games(self) -> List[Game]:
        """Scrape jogos do dia da NFL"""
        games = []
        
        try:
            # ESPN resultados/agenda da NFL
            self.page.goto('https://www.espn.com.br/nfl/resultados', wait_until='domcontentloaded')
            
            # Aguarda carregar
            import time
            time.sleep(2)
            
            self.wait_for_content('.Scoreboard, .ScoreCell, [class*="scorecard"]', timeout=15000)
            
            html = self.page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            # Busca jogos - múltiplos seletores
            jogos = soup.select('.ScoreCell, .Scoreboard__Row, [class*="scorecard"], section[class*="Card"]')
            
            print(f"   Debug NFL: Encontrados {len(jogos)} elementos")
            
            if len(jogos) == 0:
                # Fallback
                jogos = soup.find_all(['section', 'div'], class_=lambda x: x and 'score' in str(x).lower())
                print(f"   Debug NFL Fallback: {len(jogos)} elementos")
            
            for jogo in jogos[:10]:
                try:
                    game = self._parse_nfl_game(jogo)
                    if game:
                        games.append(game)
                except Exception as e:
                    print(f"Erro ao parsear jogo NFL: {e}")
                    continue
            
        except Exception as e:
            print(f"Erro no scraper de NFL: {e}")
        
        return games
    
    def _parse_nfl_game(self, jogo_element) -> Game:
        """Parse um jogo da NFL"""
        try:
            # Extrai times - múltiplos seletores
            times = jogo_element.select('.ScoreCell__TeamName, .Gamestrip__Team, [class*="team"], .competitors .name')
            
            if len(times) < 2:
                # Fallback: busca por padrão de texto
                texto = jogo_element.get_text()
                nfl_teams = ['Chiefs', 'Bills', 'Eagles', '49ers', 'Cowboys', 'Ravens', 
                             'Bengals', 'Dolphins', 'Patriots', 'Packers', 'Steelers']
                found_teams = [t for t in nfl_teams if t in texto]
                
                if len(found_teams) >= 2:
                    away_team = found_teams[0]
                    home_team = found_teams[1]
                else:
                    return None
            else:
                away_team = times[0].text.strip()
                home_team = times[1].text.strip()
            
            # Horário
            horario = jogo_element.select_one('.ScoreCell__Time, .Gamestrip__Time, [class*="time"], [class*="date"]')
            time_str = horario.text.strip() if horario else "17:00"
            game_datetime = self._parse_time(time_str)
            
            # Análise
            importance, context, stakes = self._analyze_nfl_importance(home_team, away_team)
            
            return Game(
                league='NFL',
                sport='NFL',
                home_team=home_team,
                away_team=away_team,
                datetime=game_datetime,
                importance_score=importance,
                context=context,
                stakes=stakes
            )
        
        except Exception as e:
            print(f"Erro ao parsear jogo NFL individual: {e}")
            return None
    
    def _parse_time(self, time_str: str) -> datetime:
        """Parse horário"""
        now = datetime.now(self.timezone)
        
        try:
            if ':' in time_str:
                hour = int(time_str.split(':')[0].strip().split()[-1])
                minute = int(time_str.split(':')[1][:2])
                
                # Ajusta horário comum da NFL (geralmente tarde/noite)
                if hour < 12:
                    hour += 12
                
                game_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
                
                if game_time < now:
                    game_time += timedelta(days=1)
                
                return game_time
        except:
            pass
        
        return now.replace(hour=17, minute=0, second=0, microsecond=0)
    
    def _analyze_nfl_importance(self, home: str, away: str) -> tuple:
        """Analisa importância do jogo de NFL"""
        importance = 7.0  # NFL é sempre importante (poucos jogos por temporada)
        context_parts = []
        stakes = "Cada vitória é crucial na temporada curta da NFL"
        
        # Times top (contenders)
        contenders = ['Chiefs', 'Bills', 'Eagles', '49ers', 'Cowboys', 
                     'Ravens', 'Bengals', 'Dolphins', 'Packers', 'Patriots']
        
        home_contender = any(team in home for team in contenders)
        away_contender = any(team in away for team in contenders)
        
        if home_contender and away_contender:
            importance += 2.0
            context_parts.append("Confronto direto entre candidatos ao Super Bowl")
            stakes = "Jogo pode definir liderança da conferência"
        elif home_contender or away_contender:
            importance += 1.0
            context_parts.append("Time forte disputando")
        
        # Rivalidades clássicas
        rivalries = [
            ('Cowboys', 'Eagles'),
            ('Patriots', 'Jets'),
            ('Packers', 'Bears'),
            ('49ers', 'Seahawks'),
            ('Ravens', 'Steelers')
        ]
        
        for team1, team2 in rivalries:
            if (team1 in home and team2 in away) or (team2 in home and team1 in away):
                importance += 1.5
                context_parts.append("Rivalidade histórica da NFL")
                break
        
        # QBs famosos
        star_qb_teams = ['Chiefs', 'Bills', 'Bengals', 'Packers', 'Cowboys']
        if any(team in home or team in away for team in star_qb_teams):
            context_parts.append("Times com quarterbacks estrelas")
        
        # Divisional games são sempre importantes
        context_parts.append("Poucos jogos na temporada - cada um conta muito")
        
        importance = min(importance, 10.0)
        
        return round(importance, 1), " | ".join(context_parts), stakes
