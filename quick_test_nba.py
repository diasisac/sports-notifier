#!/usr/bin/env python3
"""
Teste rápido - Verifica se hoje tem jogos NBA
"""
import requests
from datetime import datetime
import pytz

print("🏀 Verificação Rápida - NBA Hoje\n")
print("=" * 60)

tz_br = pytz.timezone('America/Sao_Paulo')
hoje = datetime.now(tz_br)
print(f"📅 Hoje: {hoje.strftime('%Y-%m-%d (%A)')}")
print(f"🕐 Hora: {hoje.strftime('%H:%M:%S %Z')}")
print("=" * 60)

# Tenta ESPN
print("\n🔍 Tentando ESPN API...")
try:
    url = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
    response = requests.get(url, timeout=30)
    
    if response.status_code == 200:
        data = response.json()
        events = data.get('events', [])
        print(f"✅ ESPN respondeu: {len(events)} evento(s)")
        
        if events:
            print("\n📋 Jogos encontrados:")
            for event in events[:5]:  # Mostra primeiros 5
                comp = event['competitions'][0]
                home = next((c for c in comp['competitors'] if c['homeAway'] == 'home'), {})
                away = next((c for c in comp['competitors'] if c['homeAway'] == 'away'), {})
                
                home_name = home.get('team', {}).get('displayName', 'N/A')
                away_name = away.get('team', {}).get('displayName', 'N/A')
                
                # Data
                game_date = event.get('date', '')
                try:
                    game_time_utc = datetime.strptime(game_date, '%Y-%m-%dT%H:%M%z')
                    game_time_br = game_time_utc.astimezone(tz_br)
                    data_jogo = game_time_br.strftime('%d/%m %H:%M')
                    eh_hoje = "✅" if game_time_br.date() == hoje.date() else "❌"
                except:
                    data_jogo = "?"
                    eh_hoje = "?"
                
                print(f"  {eh_hoje} {home_name} vs {away_name} - {data_jogo}")
        else:
            print("⚠️  ESPN não tem eventos (pode não ter jogos agendados)")
    else:
        print(f"❌ ESPN erro: {response.status_code}")
        
except Exception as e:
    print(f"❌ ESPN falhou: {e}")

# Tenta Ball Don't Lie
print("\n🔍 Tentando Ball Don't Lie API...")
try:
    today_str = hoje.strftime('%Y-%m-%d')
    url = f"https://www.balldontlie.io/api/v1/games?start_date={today_str}&end_date={today_str}"
    response = requests.get(url, timeout=15)
    
    if response.status_code == 200:
        data = response.json()
        games = data.get('data', [])
        print(f"✅ Ball Don't Lie respondeu: {len(games)} jogo(s)")
        
        if games:
            print("\n📋 Jogos encontrados:")
            for game in games[:5]:
                home_name = game.get('home_team', {}).get('full_name', 'N/A')
                away_name = game.get('visitor_team', {}).get('full_name', 'N/A')
                status = game.get('status', 'N/A')
                print(f"  - {home_name} vs {away_name} ({status})")
        else:
            print("⚠️  Ball Don't Lie não tem jogos para hoje")
    else:
        print(f"❌ Ball Don't Lie erro: {response.status_code}")
        
except Exception as e:
    print(f"❌ Ball Don't Lie falhou: {e}")

print("\n" + "=" * 60)
print("\n💡 CONCLUSÃO:")
print("   Se ambas APIs retornaram 0 jogos, pode ser:")
print("   1. Realmente não tem jogos NBA hoje")
print("   2. Estamos fora da temporada regular")
print("   3. É dia de folga da NBA")
print("\n   Verifique em: https://www.espn.com/nba/schedule")
print("=" * 60)
