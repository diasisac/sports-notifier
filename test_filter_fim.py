#!/usr/bin/env python3
"""Teste específico: verificar se jogos com FIM são filtrados"""
import sys
sys.path.insert(0, '/home/isacfardin/sports-notifier')

from src.core.espn_scraper import ESPNBrasilScraper
from datetime import datetime
import pytz

print("=" * 70)
print("🧪 TESTE: Filtro de jogos com 'FIM' (finalizados)")
print("=" * 70)

tz = pytz.timezone('America/Sao_Paulo')
agora = datetime.now(tz)
print(f"\n⏰ Horário atual: {agora.strftime('%d/%m/%Y %H:%M:%S')}")
print(f"📋 Critérios de filtro:")
print(f"   ❌ Jogos com status='finished'")
print(f"   ❌ Jogos com 'FIM' no texto")
print(f"   ❌ Jogos com 'FINAL' no texto")
print(f"   ❌ Jogos agendados com horário no passado")
print(f"   ✅ Jogos agendados (futuro)")
print(f"   ✅ Jogos ao vivo")
print("\n" + "-" * 70)

scraper = ESPNBrasilScraper()

# Testa NBA
print("\n🏀 Testando NBA...")
games_nba = scraper._scrape_nba()

# Testa NFL
print("\n🏈 Testando NFL...")
games_nfl = scraper._scrape_nfl()

# Resultado
all_games = games_nba + games_nfl

print("\n" + "=" * 70)
print(f"📊 RESULTADO FINAL: {len(all_games)} jogos aprovados no filtro")
print("=" * 70)

if all_games:
    print("\n✅ Jogos que PASSARAM no filtro (serão notificados):\n")
    for i, game in enumerate(all_games, 1):
        status_emoji = {
            'scheduled': '⏰',
            'live': '🔴 AO VIVO',
            'finished': '✅'
        }.get(game.status, '❓')
        
        print(f"{i}. {status_emoji} [{game.sport}] {game.away_team} @ {game.home_team}")
        print(f"   Horário: {game.datetime.strftime('%H:%M')}")
        print(f"   Status: {game.status}")
        print()
else:
    print("\n⚠️  Nenhum jogo passou no filtro")
    print("    Motivos possíveis:")
    print("    • Todos os jogos já terminaram (FIM)")
    print("    • Não há jogos programados para hoje")
    print("    • Todos os jogos agendados já passaram do horário")

print("=" * 70)
print("✅ Teste concluído!")
print("=" * 70)
