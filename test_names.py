#!/usr/bin/env python3
"""Testa nomes dos times - API vs Scraper"""
import requests
from src.core.espn_scraper import ESPNBrasilScraper

# 1. Busca jogos do scraper
scraper = ESPNBrasilScraper()
games = scraper._scrape_nba()

print("=" * 60)
print("SCRAPER ESPN BRASIL:")
print("=" * 60)
for g in games[:3]:
    print(f"{g.away_team} @ {g.home_team}")

# 2. Busca da API
print("\n" + "=" * 60)
print("API ESPN:")
print("=" * 60)

url = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
r = requests.get(url, params={"dates": "20261230"}, timeout=10)
eventos = r.json().get("events", [])

for evento in eventos[:3]:
    comp = evento["competitions"][0]
    home = next((c for c in comp["competitors"] if c["homeAway"] == "home"), None)
    away = next((c for c in comp["competitors"] if c["homeAway"] == "away"), None)
    if home and away:
        print(f"{away['team']['displayName']} @ {home['team']['displayName']}")
