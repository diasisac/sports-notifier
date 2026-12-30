#!/usr/bin/env python3
"""
Sports Notifier - Versão Scraper ESPN Brasil
MAIS CONFIÁVEL que APIs
"""
import os
import sys
from datetime import datetime, time, timedelta
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv
from src.core.espn_scraper import ESPNBrasilScraper
from src.core.standings_enricher import StandingsEnricher
from src.core.game_scorer import GameScorer
from src.core.context_enricher import ContextEnricher
from src.notifiers.telegram_notifier import TelegramNotifier
import pytz


def main():
    print("🏆 Sports Notifier - ESPN Brasil Scraper\n")
    
    load_dotenv()
    
    if not os.getenv('TELEGRAM_BOT_TOKEN') or not os.getenv('TELEGRAM_CHAT_ID'):
        print("❌ Telegram não configurado!")
        return 1
    
    timezone = pytz.timezone('America/Sao_Paulo')
    hoje = datetime.now(timezone)
    
    print(f"📅 {hoje.strftime('%d/%m/%Y %H:%M:%S %Z')}")
    print("=" * 60)
    
    # 1. Scrape ESPN Brasil
    print("\n🔍 Buscando jogos em ESPN.com.br...\n")
    
    try:
        scraper = ESPNBrasilScraper()
        raw_games = scraper.get_today_games()
    except Exception as e:
        print(f"❌ Erro: {e}")
        return 1
    
    print(f"\n📊 Total: {len(raw_games)} jogos")
    print("=" * 60)
    
    if not raw_games:
        print("\n📭 Nenhum jogo encontrado")
        
        notifier = TelegramNotifier(
            os.getenv('TELEGRAM_BOT_TOKEN'),
            os.getenv('TELEGRAM_CHAT_ID')
        )
        notifier.send_message("📭 Nenhum jogo hoje")
        return 0
    
    # 2. Filtra apenas não terminados
    print("\n🕐 Filtrando jogos não terminados...\n")
    
    inicio_dia = hoje.replace(hour=0, minute=0, second=0, microsecond=0)
    fim_dia = hoje.replace(hour=23, minute=59, second=59)
    amanha = (hoje + timedelta(days=1)).date()
    
    jogos_validos = []
    for game in raw_games:
        is_today = inicio_dia <= game.datetime <= fim_dia
        is_early_tomorrow_nba = (
            game.sport == 'NBA'
            and game.datetime.date() == amanha
            and time(0, 0) <= game.datetime.time().replace(tzinfo=None) <= time(1, 0)
        )
        if (is_today or is_early_tomorrow_nba) and game.status in ['scheduled', 'live']:
            jogos_validos.append(game)
            print(f"✅ {game.sport}: {game.home_team} vs {game.away_team} - {game.datetime.strftime('%H:%M')}")
        else:
            print(f"❌ {game.sport}: {game.home_team} vs {game.away_team} - {game.status}")
    
    print(f"\n📊 Válidos: {len(jogos_validos)}")
    print("=" * 60)
    
    if not jogos_validos:
        print("\n📭 Todos os jogos já terminaram")
        
        notifier = TelegramNotifier(
            os.getenv('TELEGRAM_BOT_TOKEN'),
            os.getenv('TELEGRAM_CHAT_ID')
        )
        notifier.send_message(f"📭 Sem jogos para hoje\nTodos já terminaram 🏁")
        return 0
    
    # 2.5. Enriquece com standings
    enricher = StandingsEnricher()
    jogos_validos = enricher.enrich_games(jogos_validos)
    print("=" * 60)
    
    # 3. Calcula notas
    print("\n🧮 Calculando notas...\n")
    
    scored_games = []
    for game in jogos_validos:
        score = GameScorer.calculate_score(game)
        label = GameScorer.get_rating_label(score)
        scored_games.append((game, score))
        print(f"[{score:.1f}] {label} - {game.sport}: {game.home_team} vs {game.away_team}")
    
    # Filtra pelo mínimo configurado
    min_rating = float(os.getenv('MIN_GAME_RATING', '6.0'))
    filtered_games = [(g, s) for g, s in scored_games if s >= min_rating]
    
    print(f"\n📊 Nota ≥{min_rating}: {len(filtered_games)}")
    print("=" * 60)
    
    if not filtered_games:
        print(f"\n📭 Nenhum jogo ≥{min_rating}")
        
        notifier = TelegramNotifier(
            os.getenv('TELEGRAM_BOT_TOKEN'),
            os.getenv('TELEGRAM_CHAT_ID')
        )
        notifier.send_message(
            f"📭 Nenhum jogaço hoje!\n\n"
            f"🎯 Critério: nota ≥{min_rating}\n\n"
            f"Aproveite para descansar! ⚽🏀🏈"
        )
        return 0
    
    # 4. Ordena separadamente por esporte
    sport_priority = ('FUTEBOL', 'NBA', 'NFL')
    games_by_sport = {sport: [] for sport in sport_priority}
    for game, score in filtered_games:
        if game.sport not in games_by_sport:
            games_by_sport[game.sport] = []
        games_by_sport[game.sport].append((game, score))

    ranked_games = []
    print("\n📋 Ordenação por esporte:\n")
    ordered_sports = sport_priority + tuple(
        sport for sport in games_by_sport if sport not in sport_priority
    )
    for sport in ordered_sports:
        ranked = sorted(
            games_by_sport.get(sport, []),
            key=lambda item: item[1],
            reverse=True,
        )
        if not ranked:
            continue
        print(f"{sport}:")
        for i, (game, score) in enumerate(ranked, 1):
            print(f"{i}. [{score:.1f}] {game.home_team} vs {game.away_team}")
        ranked_games.extend(ranked)
    
    print("=" * 60)
    
    # 5. Monta contexto apenas com os dados estruturados da ESPN
    print("\n📊 Montando contexto objetivo...\n")
    
    try:
        enricher = ContextEnricher()
    except Exception as e:
        print(f"❌ Erro ao preparar contexto: {e}")
        return 1
    
    final_games = []
    def enrich_ranked_game(item):
        raw_game, score = item
        print(f"   Enriquecendo: {raw_game.home_team} vs {raw_game.away_team}")
        return enricher.enrich_game(raw_game, score)

    with ThreadPoolExecutor(max_workers=4) as executor:
        for enriched_game in executor.map(enrich_ranked_game, ranked_games):
            final_games.append(enriched_game)
    
    print(f"\n✅ {len(final_games)} jogos enriquecidos")
    print("=" * 60)
    
    # 6. Envia
    print("\n📱 Enviando Telegram...\n")
    
    notifier = TelegramNotifier(
        os.getenv('TELEGRAM_BOT_TOKEN'),
        os.getenv('TELEGRAM_CHAT_ID')
    )
    
    success = notifier.send_games_list(final_games)
    
    if success:
        print("\n✅ Enviado!")
    else:
        print("\n❌ Erro ao enviar")
        return 1
    
    print("=" * 60)
    print("✨ Finalizado!\n")
    
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrompido")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
