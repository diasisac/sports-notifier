#!/usr/bin/env python3
"""
Teste dos scrapers atualizados
"""
from src.scrapers.nba_scraper import NBAScraper
from src.scrapers.nfl_scraper import NFLScraper

print("🧪 TESTANDO SCRAPERS ATUALIZADOS")
print("=" * 60)

# NBA
print("\n🏀 Testando NBA...")
print("-" * 60)
try:
    with NBAScraper() as scraper:
        games = scraper.scrape_today_games()
        print(f"✅ Encontrados {len(games)} jogos de NBA")
        for i, game in enumerate(games[:3], 1):
            print(f"   {i}. {game.home_team} vs {game.away_team} - Nota: {game.importance_score}/10")
except Exception as e:
    print(f"❌ Erro NBA: {e}")

# NFL  
print("\n🏈 Testando NFL...")
print("-" * 60)
try:
    with NFLScraper() as scraper:
        games = scraper.scrape_today_games()
        print(f"✅ Encontrados {len(games)} jogos de NFL")
        for i, game in enumerate(games[:3], 1):
            print(f"   {i}. {game.home_team} vs {game.away_team} - Nota: {game.importance_score}/10")
except Exception as e:
    print(f"❌ Erro NFL: {e}")

print("\n" + "=" * 60)
print("✅ Teste concluído!")
print("=" * 60)
