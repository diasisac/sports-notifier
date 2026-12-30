#!/usr/bin/env python3
"""
Debug da ESPN API - Verificar se está retornando jogos
"""
import requests
from datetime import datetime
import pytz
import json


def debug_nba():
    """Testa API da NBA"""
    print("=" * 60)
    print("🏀 DEBUG NBA - ESPN API")
    print("=" * 60)
    
    url = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
    
    print(f"\n📡 URL: {url}")
    print("🔄 Fazendo requisição...\n")
    
    try:
        response = requests.get(url, timeout=10)
        print(f"✅ Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            # Mostra estrutura
            print(f"\n📊 Chaves principais: {list(data.keys())}")
            
            events = data.get('events', [])
            print(f"🎮 Total de eventos: {len(events)}")
            
            if len(events) == 0:
                print("\n⚠️  NENHUM EVENTO ENCONTRADO!")
                print("\nIsso significa que:")
                print("1. A API não tem jogos agendados")
                print("2. Ou estamos fora da temporada NBA")
                print("3. Ou a API está retornando vazia")
                
                # Verifica se tem informações de temporada
                if 'season' in data:
                    print(f"\n📅 Temporada: {data.get('season')}")
                if 'day' in data:
                    day_info = data.get('day', {})
                    print(f"📅 Dia da API: {day_info.get('date', 'N/A')}")
                
                return
            
            # Mostra cada jogo
            tz_br = pytz.timezone('America/Sao_Paulo')
            hoje = datetime.now(tz_br)
            
            print(f"\n📅 Hoje em Brasília: {hoje.strftime('%Y-%m-%d %H:%M:%S %Z')}")
            print(f"📅 Dia: {hoje.date()}")
            print("\n" + "=" * 60)
            
            for i, event in enumerate(events, 1):
                print(f"\n🎮 JOGO {i}:")
                print("-" * 60)
                
                # Data do jogo
                game_date = event.get('date', 'N/A')
                print(f"📅 Data (UTC): {game_date}")
                
                try:
                    game_time_utc = datetime.strptime(game_date, '%Y-%m-%dT%H:%M%z')
                    game_time_br = game_time_utc.astimezone(tz_br)
                    print(f"📅 Data (Brasília): {game_time_br.strftime('%Y-%m-%d %H:%M:%S %Z')}")
                    print(f"📅 Dia do jogo: {game_time_br.date()}")
                    print(f"📅 É hoje? {'✅ SIM' if game_time_br.date() == hoje.date() else '❌ NÃO'}")
                except:
                    print("⚠️  Erro ao converter data")
                
                # Times
                comp = event.get('competitions', [{}])[0]
                competitors = comp.get('competitors', [])
                
                if len(competitors) >= 2:
                    home = competitors[0] if competitors[0].get('homeAway') == 'home' else competitors[1]
                    away = competitors[1] if competitors[1].get('homeAway') == 'away' else competitors[0]
                    
                    print(f"🏠 Casa: {home.get('team', {}).get('displayName', 'N/A')}")
                    print(f"✈️  Visitante: {away.get('team', {}).get('displayName', 'N/A')}")
                    
                    # Records
                    if 'records' in home and home['records']:
                        print(f"   Casa record: {home['records'][0].get('summary', 'N/A')}")
                    if 'records' in away and away['records']:
                        print(f"   Visitante record: {away['records'][0].get('summary', 'N/A')}")
                
                # Status
                status = comp.get('status', {}).get('type', {})
                print(f"🔴 Status: {status.get('name', 'N/A')} ({status.get('description', 'N/A')})")
                
                # Transmissão
                broadcasts = comp.get('broadcasts', [])
                if broadcasts:
                    channels = [b.get('names', [''])[0] for b in broadcasts if b.get('names')]
                    print(f"📺 Transmissão: {', '.join(channels)}")
                else:
                    print(f"📺 Transmissão: N/A")
            
            print("\n" + "=" * 60)
            
            # Conta quantos são de hoje
            jogos_hoje = 0
            for event in events:
                try:
                    game_date = event.get('date')
                    game_time_utc = datetime.strptime(game_date, '%Y-%m-%dT%H:%M%z')
                    game_time_br = game_time_utc.astimezone(tz_br)
                    if game_time_br.date() == hoje.date():
                        jogos_hoje += 1
                except:
                    pass
            
            print(f"\n📊 RESUMO:")
            print(f"   Total de eventos: {len(events)}")
            print(f"   Jogos de hoje: {jogos_hoje}")
            
        else:
            print(f"❌ Erro HTTP: {response.status_code}")
            print(f"Resposta: {response.text[:500]}")
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    debug_nba()
