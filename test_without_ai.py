#!/usr/bin/env python3
"""
Teste sem IA - apenas com informações básicas dos scrapers
"""
import os
from dotenv import load_dotenv
from src.core.aggregator import GamesAggregator
from src.notifiers.telegram_notifier import TelegramNotifier

load_dotenv()

print("🏆 Sports Notifier - Teste SEM IA")
print("=" * 50)
print("(Vai enviar com informações básicas apenas)\n")

# Busca jogos SEM enriquecer com IA
agg = GamesAggregator(min_rating=6.0, enrich_with_ai=False)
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
        print("✅ Mensagem enviada!")
        print("📱 Verifique seu Telegram!")
    else:
        print("❌ Falha ao enviar")
else:
    print("\n📭 Nenhum jogo encontrado hoje")

print("\n" + "=" * 50)
print("💡 Para testar COM IA, configure GEMINI_API_KEY e rode: python3 main.py")
