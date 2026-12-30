#!/usr/bin/env python3
"""
Sports Notifier - Notificações automáticas de jogos importantes
"""
import os
import sys
from dotenv import load_dotenv
from src.core.aggregator import GamesAggregator
from src.notifiers.telegram_notifier import TelegramNotifier


def main():
    """Função principal"""
    print("🏆 Sports Notifier - Iniciando...\n")
    
    # Carrega variáveis de ambiente
    load_dotenv()
    
    # Configurações
    min_rating = float(os.getenv('MIN_GAME_RATING', '6.0'))
    
    # Inicializa agregador
    aggregator = GamesAggregator(min_rating=min_rating)
    
    # Busca jogos
    print("=" * 50)
    games = aggregator.get_today_games()
    print("=" * 50)
    
    if not games:
        print("\n📭 Nenhum jogaço encontrado para hoje.")
        return
    
    print(f"\n🎯 {len(games)} jogos importantes encontrados!\n")
    
    # Mostra preview dos jogos
    for i, game in enumerate(games[:5], 1):
        print(f"\n{i}. {game.sport} - {game.league}")
        print(f"   {game.home_team} vs {game.away_team}")
        print(f"   Nota: {game.importance_score}/10 ⭐")
    
    # Envia notificações
    print("\n" + "=" * 50)
    print("📱 Enviando notificações...\n")
    
    # Telegram
    telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
    telegram_chat = os.getenv('TELEGRAM_CHAT_ID')
    
    if telegram_token and telegram_chat:
        print("📲 Enviando via Telegram...")
        notifier = TelegramNotifier(telegram_token, telegram_chat)
        success = notifier.send_games_list(games)
        
        if success:
            print("✅ Telegram enviado com sucesso!")
        else:
            print("❌ Falha ao enviar Telegram")
    else:
        print("⚠️  Telegram não configurado!")
        print("   Configure TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID no .env")
    
    print("\n" + "=" * 50)
    print("✨ Processo finalizado!\n")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrompido pelo usuário")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Erro fatal: {e}")
        sys.exit(1)
