from datetime import datetime
from typing import List
import pytz
from src.core.models import Game, DailySummary
from src.core.ai_enricher import AIEnricher
from src.scrapers.nfl_scraper import NFLScraper
from src.scrapers.nba_scraper import NBAScraper
from src.scrapers.futebol_scraper import FutebolScraper


class GamesAggregator:
    """Agrega jogos de todos os scrapers"""
    
    def __init__(self, min_rating: float = 6.0, enrich_with_ai: bool = True):
        """
        Args:
            min_rating: Nota mínima para incluir jogo (0-10)
            enrich_with_ai: Se True, enriquece jogos com IA
        """
        self.min_rating = min_rating
        self.timezone = pytz.timezone('America/Sao_Paulo')
        self.ai_enricher = AIEnricher() if enrich_with_ai else None
    
    def get_today_games(self) -> List[Game]:
        """Coleta jogos importantes do dia de todas as fontes"""
        all_games = []
        
        print("🔍 Iniciando coleta de jogos...")
        
        # Futebol
        print("\n⚽ Buscando jogos de FUTEBOL...")
        try:
            with FutebolScraper() as scraper:
                futebol_games = scraper.scrape_today_games()
                all_games.extend(futebol_games)
                print(f"✅ Encontrados {len(futebol_games)} jogos de futebol")
        except Exception as e:
            print(f"❌ Erro no scraper de futebol: {e}")
        
        # NBA
        print("\n🏀 Buscando jogos de NBA...")
        try:
            with NBAScraper() as scraper:
                nba_games = scraper.scrape_today_games()
                all_games.extend(nba_games)
                print(f"✅ Encontrados {len(nba_games)} jogos de NBA")
        except Exception as e:
            print(f"❌ Erro no scraper de NBA: {e}")
        
        # NFL
        print("\n🏈 Buscando jogos de NFL...")
        try:
            with NFLScraper() as scraper:
                nfl_games = scraper.scrape_today_games()
                all_games.extend(nfl_games)
                print(f"✅ Encontrados {len(nfl_games)} jogos de NFL")
        except Exception as e:
            print(f"❌ Erro no scraper de NFL: {e}")
        
        print(f"\n📊 Total de jogos coletados: {len(all_games)}")
        
        # Enriquece com IA - TODOS os jogos (IA vai avaliar e dar nota)
        if self.ai_enricher and all_games:
            print("\n✨ Enriquecendo jogos com IA (avaliando importância)...")
            for game in all_games:
                game = self.ai_enricher.enrich_game(game)
        
        # Filtra por rating mínimo (< 4.0 não envia)
        filtered_games = [g for g in all_games if g.importance_score >= 4.0]
        
        # Ordena por importância (maior primeiro)
        filtered_games.sort(key=lambda x: x.importance_score, reverse=True)
        
        print(f"\n📊 Jogos que valem assistir (≥4.0): {len(filtered_games)}/{len(all_games)}")
        
        return filtered_games
    
    def get_daily_summary(self) -> DailySummary:
        """Retorna resumo completo do dia"""
        games = self.get_today_games()
        now = datetime.now(self.timezone)
        
        return DailySummary(
            date=now,
            games=games
        )
    
    def get_top_games(self, limit: int = 5) -> List[Game]:
        """Retorna apenas os melhores jogos do dia"""
        games = self.get_today_games()
        return games[:limit]
