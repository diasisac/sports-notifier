#!/usr/bin/env python3
"""
Teste rápido - envia os jogos que encontrou
"""
import os
from dotenv import load_dotenv
from src.core.aggregator import GamesAggregator
from src.notifiers.telegram_notifier import TelegramNotifier

load_dotenv()

print("🏆 Sports Notifier - Teste Rápido")
print("=" * 50)

# Busca jogos
agg = GamesAggregator(min_rating=6.0)
games = agg.get_today_games()

print(f"\n✅ {len(games)} jogos encontrados!")

if games:
    print("\n📱 Enviando pro Telegram...")
    
    notifier = TelegramNotifier(
        bot_token=os.getenv('TELEGRAM_BOT_TOKEN'),
        chat_id=os.getenv('TELEGRAM_CHAT_ID')
    )
    
    success = notifier.send_games_list(games)
    
    if success:
        print("✅ Mensagem enviada com sucesso!")
        print("📱 Verifique seu Telegram!")
    else:
        print("❌ Falha ao enviar")
else:
    print("\n📭 Nenhum jogo encontrado hoje")
    print("   (pode ser que não tenha jogos importantes)")

print("\n" + "=" * 50)
