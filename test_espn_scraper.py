#!/usr/bin/env python3
"""
Teste do scraper ESPN Brasil
"""
from src.core.espn_scraper import ESPNBrasilScraper
from datetime import datetime
import pytz

print("=" * 60)
print("🧪 TESTE: ESPN BRASIL SCRAPER")
print("=" * 60)

tz = pytz.timezone('America/Sao_Paulo')
hoje = datetime.now(tz)
print(f"\n📅 Hoje: {hoje.strftime('%d/%m/%Y %H:%M')}\n")

scraper = ESPNBrasilScraper()
games = scraper.get_today_games()

print(f"\n📊 Total: {len(games)} jogos encontrados")

if games:
    print("\n📋 JOGOS:")
    for game in games:
        print(f"  {game.sport}: {game.home_team} vs {game.away_team}")
        print(f"     Horário: {game.datetime.strftime('%H:%M')}")
        print(f"     Status: {game.status}")
else:
    print("\n📭 Nenhum jogo encontrado")

print("\n" + "=" * 60)
