from datetime import datetime, timedelta
import pytz
from bs4 import BeautifulSoup
from src.scrapers.base_scraper import BaseScraper
from src.core.models import Game
from typing import List


class FutebolScraper(BaseScraper):
    """Scraper para jogos de futebol brasileiro e internacional"""
    
    def __init__(self):
        super().__init__()
        self.timezone = pytz.timezone('America/Sao_Paulo')
    
    def scrape_today_games(self) -> List[Game]:
        """Scrape jogos do dia do GE.com"""
        games = []
        
        try:
            # GE.com agenda é uma SPA (Single Page Application)
            self.page.goto('https://ge.globo.com/agenda/#/futebol', wait_until='networkidle')
            
            # Aguarda o conteúdo carregar (SPA precisa de mais tempo)
            import time
            time.sleep(3)
            
            # Tenta esperar por diferentes seletores
            self.wait_for_content('.partida-item, .item-jogo, [data-testid*="game"], .jogo', timeout=10000)
            
            html = self.page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            # Busca jogos do dia - tenta múltiplos seletores
            jogos_containers = soup.select('.partida-item, .item-jogo, [class*="jogo"], [data-game], .game-card')
            
            print(f"   Debug: Encontrados {len(jogos_containers)} elementos de jogo no HTML")
            
            if len(jogos_containers) == 0:
                # Fallback: busca por padrões alternativos
                jogos_containers = soup.find_all(['article', 'div'], class_=lambda x: x and ('jogo' in x.lower() or 'partida' in x.lower()))
                print(f"   Debug: Fallback encontrou {len(jogos_containers)} elementos")
            
            for jogo in jogos_containers[:10]:  # Limita a 10 principais
                try:
                    game = self._parse_game_ge(jogo)
                    if game:
                        games.append(game)
                except Exception as e:
                    print(f"Erro ao parsear jogo: {e}")
                    continue
            
        except Exception as e:
            print(f"Erro no scraper de futebol: {e}")
        
        return games
    
    def _parse_game_ge(self, jogo_element) -> Game:
        """Parse um elemento de jogo do GE.com"""
        try:
            # Extrai informações básicas - múltiplos seletores
            campeonato = jogo_element.select_one('.campeonato, .liga, .competicao, [class*="titulo"]')
            if not campeonato:
                # Tenta pelo texto
                league_text = jogo_element.get_text()[:100]
                league = league_text.split('\n')[0].strip() if league_text else "Futebol"
            else:
                league = campeonato.text.strip()
            
            # Times - tenta vários seletores
            times = jogo_element.select('.equipe-nome, .time, .team-name, [class*="equipe"]')
            
            if len(times) < 2:
                # Fallback: busca por padrão de texto
                texto = jogo_element.get_text()
                if ' x ' in texto or ' vs ' in texto:
                    partes = texto.replace(' vs ', ' x ').split(' x ')
                    if len(partes) >= 2:
                        home_team = partes[0].strip().split('\n')[-1]
                        away_team = partes[1].strip().split('\n')[0]
                    else:
                        return None
                else:
                    return None
            else:
                home_team = times[0].text.strip()
                away_team = times[1].text.strip()
            
            # Horário
            horario_elem = jogo_element.select_one('.horario, .hora, [class*="time"], [class*="horario"]')
            horario_text = horario_elem.text.strip() if horario_elem else "20:00"
            
            # Parse horário
            game_datetime = self._parse_time(horario_text)
            
            # Análise de importância
            importance, context, stakes = self._analyze_football_importance(
                league, home_team, away_team, jogo_element
            )
            
            return Game(
                league=league,
                sport='FUTEBOL',
                home_team=home_team,
                away_team=away_team,
                datetime=game_datetime,
                importance_score=importance,
                context=context,
                stakes=stakes
            )
        
        except Exception as e:
            print(f"Erro ao parsear jogo individual: {e}")
            return None
    
    def _parse_time(self, time_str: str) -> datetime:
        """Parse string de horário para datetime"""
        now = datetime.now(self.timezone)
        
        try:
            # Tenta extrair HH:MM
            if ':' in time_str:
                parts = time_str.split(':')
                hour = int(parts[0].strip().split()[-1])
                minute = int(parts[1][:2])
                
                game_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
                
                # Se o horário já passou, assume que é amanhã
                if game_time < now:
                    game_time += timedelta(days=1)
                
                return game_time
        except:
            pass
        
        # Fallback: assume 20:00 de hoje
        return now.replace(hour=20, minute=0, second=0, microsecond=0)
    
    def _analyze_football_importance(self, league: str, home: str, away: str, element) -> tuple:
        """Analisa importância do jogo de futebol"""
        importance = 5.0
        context_parts = []
        stakes = ""
        
        # Ligas importantes
        top_leagues = {
            'Brasileirão': 2.0,
            'Série A': 2.0,
            'Libertadores': 3.0,
            'Champions League': 3.0,
            'Premier League': 2.5,
            'La Liga': 2.5,
            'Copa do Brasil': 2.0,
            'Mundial': 3.5,
            'Copa do Mundo': 3.5
        }
        
        for league_name, bonus in top_leagues.items():
            if league_name.lower() in league.lower():
                importance += bonus
                context_parts.append(f"Jogo de {league_name}")
                break
        
        # Clássicos e grandes times brasileiros
        grandes_br = ['Flamengo', 'Corinthians', 'Palmeiras', 'São Paulo', 
                      'Santos', 'Grêmio', 'Internacional', 'Atlético', 
                      'Cruzeiro', 'Vasco', 'Botafogo', 'Fluminense']
        
        big_teams_count = sum(1 for time in grandes_br if time in home or time in away)
        
        if big_teams_count >= 2:
            importance += 2.0
            context_parts.append("Clássico entre grandes times")
            stakes = "Disputa direta entre gigantes"
        elif big_teams_count == 1:
            importance += 0.5
        
        # Times internacionais top
        top_international = ['Real Madrid', 'Barcelona', 'Manchester', 'Liverpool', 
                           'Bayern', 'PSG', 'Milan', 'Juventus', 'Arsenal', 'Chelsea']
        
        intl_count = sum(1 for time in top_international if any(t in home or t in away for t in [time]))
        if intl_count >= 2:
            importance += 2.5
            context_parts.append("Confronto entre gigantes europeus")
        
        # Fase eliminatória
        eliminatorio_keywords = ['final', 'semi', 'quartas', 'oitavas', 'mata-mata', 'eliminatória']
        if any(kw in league.lower() for kw in eliminatorio_keywords):
            importance += 2.0
            context_parts.append("Fase eliminatória")
            stakes = "Eliminação direta - quem perde está fora"
        
        # Decisão/título
        if any(word in league.lower() for word in ['final', 'decisão', 'título']):
            importance += 2.5
            context_parts.append("JOGO DE TÍTULO!")
            stakes = "Título em disputa"
        
        # Derby/Clássico
        if any(word in league.lower() for word in ['clássico', 'derby', 'dérbi']):
            importance += 1.5
            context_parts.append("Rivalidade histórica")
        
        # Limita a nota a 10
        importance = min(importance, 10.0)
        
        # Contexto padrão se vazio
        if not context_parts:
            context_parts.append("Partida válida pela competição")
        
        if not stakes:
            stakes = "Pontos importantes na tabela"
        
        context = " | ".join(context_parts)
        
        return round(importance, 1), context, stakes
