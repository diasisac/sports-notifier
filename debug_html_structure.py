#!/usr/bin/env python3
"""
Debug: Analisa estrutura HTML da ESPN
"""
import requests
from bs4 import BeautifulSoup

url = "https://www.espn.com.br/nba/resultados/_/data/20261230"
print(f"🔍 Analisando: {url}\n")

response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=15)
soup = BeautifulSoup(response.text, 'html.parser')

# Salva HTML para análise
with open('espn_nba_debug.html', 'w', encoding='utf-8') as f:
    f.write(soup.prettify())

print("✅ HTML salvo em: espn_nba_debug.html")

# Busca possíveis containers de jogos
print("\n📊 Buscando estruturas comuns...\n")

# Tenta encontrar divs com classes relacionadas a jogos
classes_jogo = [
    'Scoreboard',
    'ScoreCell',
    'ResponsiveTable',
    'Table__TD',
    'events__col',
    'GameModules',
    'ScheduleGame'
]

for classe in classes_jogo:
    elementos = soup.find_all(class_=lambda x: x and classe.lower() in x.lower())
    if elementos:
        print(f"✅ Encontrados {len(elementos)} elementos com '{classe}'")
        if len(elementos) <= 5:
            for elem in elementos[:3]:
                print(f"   Exemplo: {elem.get('class')}")

# Busca tabelas
tables = soup.find_all('table')
print(f"\n📋 Tabelas: {len(tables)}")

# Busca divs com data-* attributes (comum em SPAs)
data_divs = soup.find_all('div', attrs={'data-test': True})
print(f"📦 Divs com data-test: {len(data_divs)}")

print("\n💡 Abra 'espn_nba_debug.html' para ver a estrutura completa")
