#!/usr/bin/env python3
"""
Debug da IA - mostra resposta completa
"""
import os
from dotenv import load_dotenv
from src.core.ai_sports_fetcher import AISportsFetcher

load_dotenv()

print("🔍 DEBUG DA IA")
print("=" * 60)

fetcher = AISportsFetcher()

# Busca jogos
from datetime import datetime
import pytz

hoje = datetime.now(pytz.timezone('America/Sao_Paulo'))
prompt = fetcher._build_prompt(hoje)

print("\n📝 PROMPT ENVIADO PARA IA:")
print("-" * 60)
print(prompt[:500] + "...")
print("-" * 60)

print("\n🤖 CHAMANDO IA...")
response = fetcher.model.generate_content(prompt)

print("\n📄 RESPOSTA COMPLETA DA IA:")
print("=" * 60)
print(response.text)
print("=" * 60)

print("\n🔍 PARSEANDO JOGOS...")
games = fetcher._parse_games(response.text, hoje)

print(f"\n📊 JOGOS ENCONTRADOS: {len(games)}")
for i, game in enumerate(games, 1):
    print(f"\n{i}. [{game.importance_score}/10] {game.sport}")
    print(f"   {game.home_team} vs {game.away_team}")
    print(f"   {game.datetime.strftime('%H:%M')}")
    print(f"   Stakes: {game.stakes[:60]}...")

filtered = [g for g in games if g.importance_score >= 4.0]
print(f"\n✅ Jogos >= 4.0: {len(filtered)}")
print(f"❌ Jogos < 4.0: {len(games) - len(filtered)}")
