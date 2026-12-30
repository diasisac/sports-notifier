#!/usr/bin/env python3
"""Testa extração de horário do HTML real da ESPN"""
import requests
from bs4 import BeautifulSoup
import re

url = "https://www.espn.com.br/nba/resultados/_/data/20261230"
headers = {'User-Agent': 'Mozilla/5.0'}

print(f"🔍 Buscando: {url}\n")

response = requests.get(url, headers=headers, timeout=10)
soup = BeautifulSoup(response.text, 'html.parser')

# Busca os scoreboards
scoreboards = soup.find_all('section', class_='Scoreboard')
print(f"📊 Encontrados {len(scoreboards)} jogos\n")

for i, scoreboard in enumerate(scoreboards[:3], 1):  # Pega apenas os 3 primeiros
    print(f"=== JOGO {i} ===")
    
    # Busca times
    competitors_ul = scoreboard.find('ul', class_='ScoreboardScoreCell__Competitors')
    if competitors_ul:
        team_items = competitors_ul.find_all('li', class_='ScoreboardScoreCell__Item')
        if len(team_items) >= 2:
            away_team = team_items[0].find('div', class_='ScoreCell__TeamName')
            home_team = team_items[1].find('div', class_='ScoreCell__TeamName')
            if away_team and home_team:
                print(f"Times: {away_team.get_text(strip=True)} @ {home_team.get_text(strip=True)}")
    
    # Busca horário - TENTA VÁRIAS FORMAS
    print("\n🔍 Procurando horário...")
    
    # 1. Tenta ScoreCell__Time
    status_div = scoreboard.find('div', class_='ScoreCell__Time')
    if status_div:
        text = status_div.get_text(strip=True)
        print(f"   ✅ ScoreCell__Time: [{text}]")
    else:
        print(f"   ❌ ScoreCell__Time não encontrado")
    
    # 2. Tenta qualquer div com 'Time' no nome da classe
    time_divs = scoreboard.find_all('div', class_=re.compile('Time'))
    if time_divs:
        print(f"   📋 Divs com 'Time' ({len(time_divs)}):")
        for td in time_divs:
            classes = ' '.join(td.get('class', []))
            text = td.get_text(strip=True)
            print(f"      - {classes}: [{text}]")
    
    # 3. Mostra TODAS as divs dentro do scoreboard
    all_divs = scoreboard.find_all('div')
    print(f"\n   📋 Todas as divs ({len(all_divs)} total):")
    for div in all_divs[:10]:  # Mostra só as 10 primeiras
        classes = ' '.join(div.get('class', []))[:60]
        text = div.get_text(strip=True)[:30]
        if text and ':' in text:  # Mostra só se tiver ':'
            print(f"      - {classes}: [{text}]")
    
    print("\n" + "="*50 + "\n")
