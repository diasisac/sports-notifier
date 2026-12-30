#!/usr/bin/env python3
"""
Sports Notifier - Versão AI Only (sem scraping)
"""
import os
import sys
from dotenv import load_dotenv
from src.core.ai_sports_fetcher import AISportsFetcher
from src.notifiers.telegram_notifier import TelegramNotifier


def main():
    """Função principal - versão simplificada com IA"""
    print("🏆 Sports Notifier AI - Iniciando...\n")
    
    # Carrega variáveis de ambiente
    load_dotenv()
    
    # Verifica configurações
    if not os.getenv('GEMINI_API_KEY'):
        print("❌ GEMINI_API_KEY não configurada!")
        print("   Configure no .env ou GitHub Secrets")
        return 1
    
    if not os.getenv('TELEGRAM_BOT_TOKEN') or not os.getenv('TELEGRAM_CHAT_ID'):
        print("❌ Telegram não configurado!")
        print("   Configure TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID")
        return 1
    
    print("=" * 50)
    
    # Busca jogos com IA
    try:
        fetcher = AISportsFetcher()
        games = fetcher.get_today_games()
    except Exception as e:
        print(f"❌ Erro ao buscar jogos: {e}")
        return 1
    
    print("=" * 50)
    
    if not games:
        print("\n📭 Nenhum jogaço encontrado para hoje.")
        print("   (Critério rigoroso: apenas jogos realmente bons)")
        
        # Envia mensagem de "sem jogos"
        notifier = TelegramNotifier(
            os.getenv('TELEGRAM_BOT_TOKEN'),
            os.getenv('TELEGRAM_CHAT_ID')
        )
        notifier.send_message("📭 Nenhum jogaço hoje!\n\n🎯 Critério rigoroso ativado: apenas jogos que REALMENTE valem a pena.\n\nAproveite para descansar! ⚽🏀🏈")
        return 0
    
    print(f"\n🎯 {len(games)} jogos importantes encontrados!\n")
    
    # Mostra preview
    for i, game in enumerate(games[:5], 1):
        print(f"{i}. [{game.importance_score}/10] {game.sport}")
        print(f"   {game.home_team} vs {game.away_team}")
    
    # Envia notificações
    print("\n" + "=" * 50)
    print("📱 Enviando notificações pro Telegram...\n")
    
    notifier = TelegramNotifier(
        os.getenv('TELEGRAM_BOT_TOKEN'),
        os.getenv('TELEGRAM_CHAT_ID')
    )
    
    success = notifier.send_games_list(games)
    
    if success:
        print("\n✅ Notificações enviadas com sucesso!")
    else:
        print("\n❌ Erro ao enviar notificações")
        return 1
    
    print("=" * 50)
    print("✨ Processo finalizado!\n")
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
