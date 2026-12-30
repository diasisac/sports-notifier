#!/usr/bin/env python3
"""
Sports Notifier - Versão API
Busca jogos de APIs reais, calcula nota no código, IA apenas para contexto
"""
import os
import sys
from datetime import datetime, timedelta
from dotenv import load_dotenv
from src.core.sports_api_client import SportsAPIClient
from src.core.game_scorer import GameScorer
from src.core.context_enricher import ContextEnricher
from src.notifiers.telegram_notifier import TelegramNotifier
import pytz


def main():
    """Função principal - Versão API"""
    print("🏆 Sports Notifier API - Iniciando...\n")
    
    # Carrega variáveis de ambiente
    load_dotenv()
    
    # Verifica configurações
    if not os.getenv('GEMINI_API_KEY'):
        print("❌ GEMINI_API_KEY não configurada!")
        return 1
    
    if not os.getenv('TELEGRAM_BOT_TOKEN') or not os.getenv('TELEGRAM_CHAT_ID'):
        print("❌ Telegram não configurado!")
        return 1
    
    timezone = pytz.timezone('America/Sao_Paulo')
    hoje = datetime.now(timezone)
    
    print(f"📅 Data/Hora atual: {hoje.strftime('%d/%m/%Y %H:%M:%S %Z')}")
    print("=" * 60)
    
    # 1. Busca jogos das APIs
    print("\n🔍 ETAPA 1: Buscando jogos das APIs esportivas...\n")
    
    try:
        api_client = SportsAPIClient()
        raw_games = api_client.get_today_games()
    except Exception as e:
        print(f"❌ Erro ao buscar jogos: {e}")
        return 1
    
    print(f"\n📊 Total de jogos encontrados: {len(raw_games)}")
    print("=" * 60)
    
    if not raw_games:
        print("\n📭 Nenhum jogo encontrado nas APIs.")
        
        notifier = TelegramNotifier(
            os.getenv('TELEGRAM_BOT_TOKEN'),
            os.getenv('TELEGRAM_CHAT_ID')
        )
        notifier.send_message("📭 Nenhum jogo encontrado hoje nas APIs esportivas.")
        return 0
    
    # 2. Converte horários e filtra (apenas hoje + não terminados)
    print("\n🕐 ETAPA 2: Convertendo horários para America/Sao_Paulo e filtrando...\n")
    
    # Define início e fim do dia
    inicio_dia = hoje.replace(hour=0, minute=0, second=0, microsecond=0)
    fim_dia = hoje.replace(hour=23, minute=59, second=59, microsecond=999999)
    
    print(f"Período considerado: {inicio_dia.strftime('%d/%m/%Y %H:%M')} a {fim_dia.strftime('%d/%m/%Y %H:%M')}")
    
    jogos_hoje = []
    for game in raw_games:
        # Horário já está em America/Sao_Paulo (convertido na API)
        if inicio_dia <= game.datetime <= fim_dia:
            # Filtra: apenas scheduled ou live (não finished)
            if game.status in ['scheduled', 'live']:
                jogos_hoje.append(game)
                print(f"✅ {game.sport}: {game.home_team} vs {game.away_team} - {game.datetime.strftime('%H:%M')} ({game.status})")
            else:
                print(f"❌ {game.sport}: {game.home_team} vs {game.away_team} - TERMINADO (ignorado)")
        else:
            dia_jogo = game.datetime.strftime('%d/%m/%Y')
            print(f"❌ {game.sport}: {game.home_team} vs {game.away_team} - {dia_jogo} (não é hoje)")
    
    print(f"\n📊 Jogos de hoje (não terminados): {len(jogos_hoje)}")
    print("=" * 60)
    
    if not jogos_hoje:
        print("\n📭 Nenhum jogo de hoje que ainda não terminou.")
        
        notifier = TelegramNotifier(
            os.getenv('TELEGRAM_BOT_TOKEN'),
            os.getenv('TELEGRAM_CHAT_ID')
        )
        notifier.send_message(
            f"📭 Nenhum jogo para hoje ({hoje.strftime('%d/%m/%Y')})\n\n"
            f"Ou todos já terminaram. 🏁"
        )
        return 0
    
    # 3. Calcula notas no código
    print("\n🧮 ETAPA 3: Calculando notas de importância (no código)...\n")
    
    scored_games = []
    for game in jogos_hoje:
        score = GameScorer.calculate_score(game)
        label = GameScorer.get_rating_label(score)
        scored_games.append((game, score))
        print(f"[{score:.1f}] {label} - {game.sport}: {game.home_team} vs {game.away_team}")
    
    # Filtra: apenas ≥6.0
    min_rating = float(os.getenv('MIN_GAME_RATING', '6.0'))
    filtered_games = [(g, s) for g, s in scored_games if s >= min_rating]
    
    print(f"\n📊 Jogos com nota ≥{min_rating}: {len(filtered_games)}")
    print("=" * 60)
    
    if not filtered_games:
        print(f"\n📭 Nenhum jogo atingiu nota mínima de {min_rating}.")
        
        notifier = TelegramNotifier(
            os.getenv('TELEGRAM_BOT_TOKEN'),
            os.getenv('TELEGRAM_CHAT_ID')
        )
        notifier.send_message(
            f"📭 Nenhum jogaço hoje!\n\n"
            f"🎯 Critério: nota ≥{min_rating}\n"
            f"📊 {len(scored_games)} jogos encontrados, mas nenhum atingiu a nota mínima.\n\n"
            f"Aproveite para descansar! ⚽🏀🏈"
        )
        return 0
    
    # 4. Ordena por nota (maior → menor)
    filtered_games.sort(key=lambda x: x[1], reverse=True)
    
    print("\n📋 Ordenação final (maior nota → menor):\n")
    for i, (game, score) in enumerate(filtered_games, 1):
        print(f"{i}. [{score:.1f}] {game.sport}: {game.home_team} vs {game.away_team}")
    
    print("=" * 60)
    
    # 5. IA escreve apenas o contexto
    print("\n🤖 ETAPA 4: IA escrevendo contexto dos jogos...\n")
    
    try:
        enricher = ContextEnricher()
    except Exception as e:
        print(f"❌ Erro ao inicializar IA: {e}")
        return 1
    
    final_games = []
    for raw_game, score in filtered_games:
        print(f"   Enriquecendo: {raw_game.home_team} vs {raw_game.away_team}...")
        enriched_game = enricher.enrich_game(raw_game, score)
        if enriched_game:
            final_games.append(enriched_game)
    
    print(f"\n✅ {len(final_games)} jogos enriquecidos")
    print("=" * 60)
    
    # 6. Mostra saída completa
    print("\n📺 ETAPA 5: Saída Final - Jogos de Hoje\n")
    print("=" * 60)
    
    for i, game in enumerate(final_games, 1):
        print(f"\n{i}. {game.sport} - {game.league}")
        print(f"   {game.home_team} vs {game.away_team}")
        print(f"   📅 {game.datetime.strftime('%d/%m/%Y %H:%M %Z')}")
        print(f"   📊 Nota: {game.importance_score:.1f} - {GameScorer.get_rating_label(game.importance_score)}")
        print(f"   📺 Transmissão: {game.broadcast or 'N/A'}")
        print(f"   📝 Contexto: {game.context}")
    
    print("\n" + "=" * 60)
    
    # 7. Comparação com API (validação)
    print("\n🔍 ETAPA 6: Validação de Datas e Horários\n")
    
    for game in final_games:
        # Re-busca na API para comparar (simplificado)
        print(f"✅ {game.home_team} vs {game.away_team}")
        print(f"   Data: {game.datetime.strftime('%d/%m/%Y')} (hoje = {hoje.strftime('%d/%m/%Y')})")
        print(f"   Hora: {game.datetime.strftime('%H:%M %Z')}")
        
        # Valida que é hoje
        if game.datetime.date() == hoje.date():
            print(f"   ✅ Confirmado: É hoje!")
        else:
            print(f"   ⚠️  ALERTA: Data diferente!")
    
    print("=" * 60)
    
    # 8. Envia notificações
    print("\n📱 ETAPA 7: Enviando notificações pro Telegram...\n")
    
    notifier = TelegramNotifier(
        os.getenv('TELEGRAM_BOT_TOKEN'),
        os.getenv('TELEGRAM_CHAT_ID')
    )
    
    success = notifier.send_games_list(final_games)
    
    if success:
        print("\n✅ Notificações enviadas com sucesso!")
    else:
        print("\n❌ Erro ao enviar notificações")
        return 1
    
    print("=" * 60)
    print("✨ Processo finalizado!\n")
    
    # Resumo final
    print("📊 RESUMO:")
    print(f"   - Jogos encontrados: {len(raw_games)}")
    print(f"   - Jogos de hoje (não terminados): {len(jogos_hoje)}")
    print(f"   - Jogos nota ≥{min_rating}: {len(filtered_games)}")
    print(f"   - Enviados: {len(final_games)}")
    print("=" * 60 + "\n")
    
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrompido pelo usuário")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Erro fatal: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
