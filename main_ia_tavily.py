#!/usr/bin/env python3
"""
Sports Notifier - Busca, avaliação e estruturação com Tavily
"""
import os
import sys

from dotenv import load_dotenv

from src.core.ai_sports_fetcher import TavilySportsFetcher
from src.notifiers.telegram_notifier import TelegramNotifier


def main():
    print("🏆 Sports Notifier AI + Tavily - Iniciando...\n")

    load_dotenv()

    missing = [
        name
        for name in ('TAVILY_API_KEY', 'TELEGRAM_BOT_TOKEN', 'TELEGRAM_CHAT_ID')
        if not os.getenv(name)
    ]
    if missing:
        print("❌ Configurações ausentes:")
        for name in missing:
            print(f"   - {name}")
        print("\nConfigure no .env ou GitHub Secrets.")
        return 1

    print("=" * 50)

    try:
        fetcher = TavilySportsFetcher()
        games = fetcher.get_today_games()
    except Exception as e:
        print(f"❌ Erro ao inicializar ou buscar jogos: {e}")
        return 1

    print("=" * 50)

    notifier = TelegramNotifier(
        os.getenv('TELEGRAM_BOT_TOKEN'),
        os.getenv('TELEGRAM_CHAT_ID'),
    )

    if not games:
        print("\n📭 Nenhum jogo confirmado foi encontrado para hoje.")
        notifier.send_message("📭 Nenhum jogaço confirmado foi encontrado hoje. ⚽🏀🏈")
        return 0

    print(f"\n🎯 {len(games)} jogos importantes encontrados!\n")

    for i, game in enumerate(games[:5], 1):
        print(f"{i}. [{game.importance_score}/10] {game.sport}")
        print(f"   {game.home_team} vs {game.away_team}")

    print("\n" + "=" * 50)
    print("📱 Enviando notificações pro Telegram...\n")

    if notifier.send_games_list(games):
        print("\n✅ Notificações enviadas com sucesso!")
        print("=" * 50)
        print("✨ Processo finalizado!\n")
        return 0

    print("\n❌ Erro ao enviar notificações")
    return 1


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
