#!/usr/bin/env python3
"""Teste do Standings Enricher"""
import sys
sys.path.insert(0, '/home/isacfardin/sports-notifier')

from src.core.standings_enricher import StandingsEnricher
from src.core.sports_api_client import RawGame
from datetime import datetime
import pytz

print("=" * 60)
print("🧪 TESTE DO STANDINGS ENRICHER")
print("=" * 60)

# Criar jogos fake para testar
tz = pytz.timezone('America/Sao_Paulo')
now = datetime.now(tz)

test_games = [
    RawGame(
        sport='NBA',
        league='NBA',
        home_team='Boston Celtics',
        away_team='Los Angeles Lakers',
        datetime=now,
        status='scheduled'
    ),
    RawGame(
        sport='NFL',
        league='NFL',
        home_team='Kansas City Chiefs',
        away_team='Buffalo Bills',
        datetime=now,
        status='scheduled'
    ),
    RawGame(
        sport='SOCCER',
        league='Premier League',
        home_team='Liverpool',
        away_team='Manchester City',
        datetime=now,
        status='scheduled'
    )
]

print("\n📋 Jogos de teste criados:")
for game in test_games:
    print(f"   - {game.sport}: {game.home_team} vs {game.away_team}")
    print(f"     Standings antes: home={game.home_standing}, away={game.away_standing}")

# Enriquecer
enricher = StandingsEnricher()
enriched = enricher.enrich_games(test_games)

print("\n" + "=" * 60)
print("📊 RESULTADO")
print("=" * 60)

for game in enriched:
    print(f"\n{game.sport}: {game.home_team} vs {game.away_team}")
    
    if game.home_standing:
        print(f"   🏠 {game.home_team}:")
        print(f"      Rank: #{game.home_standing.rank}")
        print(f"      Record: {game.home_standing.wins}-{game.home_standing.losses}")
        print(f"      Win%: {game.home_standing.win_percentage:.3f}")
    else:
        print(f"   🏠 {game.home_team}: SEM DADOS")
    
    if game.away_standing:
        print(f"   ✈️  {game.away_team}:")
        print(f"      Rank: #{game.away_standing.rank}")
        print(f"      Record: {game.away_standing.wins}-{game.away_standing.losses}")
        print(f"      Win%: {game.away_standing.win_percentage:.3f}")
    else:
        print(f"   ✈️  {game.away_team}: SEM DADOS")

print("\n" + "=" * 60)
