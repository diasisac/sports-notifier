#!/usr/bin/env python3
"""Teste: Apenas jogos PRÉ-JOGO (não finalizados)"""
import sys
sys.path.insert(0, '/home/isacfardin/sports-notifier')

from src.core.espn_scraper import ESPNBrasilScraper

print("=" * 70)
print("🎯 TESTE: Filtro --pre (apenas jogos futuros)")
print("=" * 70)
print("\n📋 Regra: Apenas jogos com classe 'ScoreboardScoreCell--pre'")
print("   ❌ Ignora: ScoreboardScoreCell--post (finalizados)")
print("   ✅ Aceita: ScoreboardScoreCell--pre (agendados)")
print("   ✅ Aceita: ScoreboardScoreCell--live (ao vivo)")
print("\n" + "-" * 70)

scraper = ESPNBrasilScraper()

print("\n🏀 Buscando jogos NBA...")
games = scraper._scrape_nba()

print("\n" + "=" * 70)
print(f"✅ RESULTADO: {len(games)} jogos PRÉ-JOGO encontrados")
print("=" * 70)

if games:
    print("\n📋 Jogos que passaram no filtro:\n")
    for i, game in enumerate(games, 1):
        print(f"{i}. ⏰ {game.away_team} @ {game.home_team}")
        print(f"   Horário: {game.datetime.strftime('%H:%M')}")
        print(f"   Status: {game.status}")
        print()
else:
    print("\n⚠️  Nenhum jogo PRÉ-JOGO encontrado")
    print("   • Todos os jogos já terminaram OU")
    print("   • Não há jogos agendados para hoje")

print("=" * 70)
