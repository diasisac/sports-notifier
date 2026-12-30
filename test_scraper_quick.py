#!/usr/bin/env python3
"""Teste rápido do scraper ESPN Brasil"""
import sys
sys.path.insert(0, '/home/isacfardin/sports-notifier')

from src.core.espn_scraper import ESPNBrasilScraper
from datetime import datetime
import pytz

print("=" * 60)
print("🔍 TESTE DO SCRAPER ESPN BRASIL")
print("=" * 60)

tz = pytz.timezone('America/Sao_Paulo')
agora = datetime.now(tz)
print(f"\n⏰ Horário atual: {agora.strftime('%d/%m/%Y %H:%M:%S')}")
print(f"📅 Buscando jogos de hoje que ainda vão acontecer...\n")

scraper = ESPNBrasilScraper()
games = scraper.get_today_games()

print("\n" + "=" * 60)
print(f"📊 RESULTADO: {len(games)} jogos encontrados")
print("=" * 60)

if games:
    for i, game in enumerate(games, 1):
        status_emoji = {
            'scheduled': '⏰',
            'live': '🔴',
            'finished': '✅'
        }.get(game.status, '❓')
        
        print(f"\n{i}. {status_emoji} {game.sport} - {game.away_team} @ {game.home_team}")
        print(f"   Horário: {game.datetime.strftime('%H:%M')}")
        print(f"   Status: {game.status}")
else:
    print("\n❌ Nenhum jogo encontrado para hoje")
    print("   Isso pode acontecer se:")
    print("   - Não há jogos programados para hoje")
    print("   - Todos os jogos de hoje já terminaram")
    print("   - A estrutura HTML da ESPN mudou")

print("\n" + "=" * 60)
