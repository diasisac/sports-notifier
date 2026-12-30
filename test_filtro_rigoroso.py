#!/usr/bin/env python3
"""
Teste do filtro rigoroso (≥6.0)
"""

print("🎯 Teste de Filtro ULTRA-RIGOROSO\n")
print("=" * 50)

# Simulação de jogos retornados pela IA
jogos = [
    {'nota': 9.5, 'nome': 'Champions League Semifinal'},
    {'nota': 8.5, 'nome': 'NBA Playoffs - Lakers vs Celtics'},
    {'nota': 7.5, 'nome': 'Brasileirão: 1º vs 2º lugar'},
    {'nota': 6.5, 'nome': 'La Liga: Top 4 se enfrentando'},
    {'nota': 6.0, 'nome': 'Bundesliga: Times top 5'},
    {'nota': 5.5, 'nome': 'Premier League: Meio tabela'},
    {'nota': 5.0, 'nome': 'Brasileiro: Time bem vs time mal'},
    {'nota': 4.5, 'nome': 'La Liga: Jogo mediano'},
    {'nota': 4.0, 'nome': 'Ligue 1: Times medianos'},
]

print(f"📋 Jogos retornados pela IA: {len(jogos)}\n")

for j in jogos:
    emoji = "✅" if j['nota'] >= 6.0 else "❌"
    print(f"{emoji} [{j['nota']}] {j['nome']}")

print("\n" + "=" * 50)
print("🔍 Aplicando Filtro Rigoroso (≥6.0)...\n")

# Filtro RIGOROSO: apenas ≥6.0
filtrados = [j for j in jogos if j['nota'] >= 6.0]

print(f"✅ APROVADOS ({len(filtrados)}):")
for j in filtrados:
    print(f"   🔥 [{j['nota']}] {j['nome']}")

print(f"\n❌ DESCARTADOS ({len(jogos) - len(filtrados)}):")
for j in jogos:
    if j['nota'] < 6.0:
        print(f"   ⚪ [{j['nota']}] {j['nome']}")

print("\n" + "=" * 50)
print("📊 RESUMO:")
print(f"   Total IA: {len(jogos)} jogos")
print(f"   Aprovados: {len(filtrados)} jogos (≥6.0)")
print(f"   Descartados: {len(jogos) - len(filtrados)} jogos (<6.0)")
print(f"   Taxa aprovação: {len(filtrados)/len(jogos)*100:.1f}%")

print("\n" + "=" * 50)
print("🎯 FILOSOFIA:")
print("   'Melhor POUCOS jogos excelentes")
print("    do que MUITOS jogos medianos!'")
print("=" * 50)

print("\n✅ Filtro rigoroso funcionando!")
