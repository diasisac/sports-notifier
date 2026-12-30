#!/usr/bin/env python3
"""
Script de teste local - não envia mensagens
"""
from src.core.aggregator import GamesAggregator


def test_scrapers():
    """Testa todos os scrapers sem enviar notificações"""
    
    print("=" * 60)
    print("🧪 TESTE LOCAL DOS SCRAPERS")
    print("=" * 60)
    print("\n⚠️  Este teste NÃO envia mensagens!\n")
    
    # Testa com rating baixo para pegar mais jogos
    aggregator = GamesAggregator(min_rating=4.0)
    
    print("🔍 Buscando jogos...")
    print("-" * 60)
    
    games = aggregator.get_today_games()
    
    print("\n" + "=" * 60)
    print(f"📊 RESULTADO: {len(games)} jogos encontrados")
    print("=" * 60)
    
    if not games:
        print("\n❌ Nenhum jogo encontrado!")
        print("\nPossíveis motivos:")
        print("  1. Não há jogos importantes hoje")
        print("  2. Sites mudaram estrutura HTML")
        print("  3. Problemas de conexão")
        return
    
    # Agrupa por esporte
    sports = {}
    for game in games:
        if game.sport not in sports:
            sports[game.sport] = []
        sports[game.sport].append(game)
    
    # Mostra resumo por esporte
    print()
    for sport, sport_games in sports.items():
        emoji = sport_games[0]._get_sport_emoji()
        print(f"\n{emoji} {sport}: {len(sport_games)} jogo(s)")
        print("-" * 60)
        
        # Ordena por nota
        sport_games.sort(key=lambda x: x.importance_score, reverse=True)
        
        for i, game in enumerate(sport_games[:5], 1):
            stars = game._get_rating_stars()
            print(f"\n  {i}. [{game.importance_score}/10] {stars}")
            print(f"     {game.league}")
            print(f"     {game.home_team} vs {game.away_team}")
            print(f"     {game.datetime.strftime('%d/%m às %H:%M')}")
            print(f"     📝 {game.context[:80]}...")
    
    # Preview da mensagem
    print("\n" + "=" * 60)
    print("📱 PREVIEW DA MENSAGEM (primeiros 3 jogos)")
    print("=" * 60)
    
    top_games = games[:3]
    
    message = "🏆 *JOGOS DE HOJE* 🏆\n\n"
    message += "🔥 *PRINCIPAIS* 🔥\n"
    message += "=" * 25 + "\n\n"
    
    for game in top_games:
        message += game.format_message() + "\n"
    
    print(message)
    
    print("=" * 60)
    print("✅ Teste concluído!")
    print("\n💡 Para enviar de verdade, use: python main.py")
    print("=" * 60)


if __name__ == '__main__':
    try:
        test_scrapers()
    except KeyboardInterrupt:
        print("\n\n⚠️  Teste interrompido")
    except Exception as e:
        print(f"\n❌ Erro no teste: {e}")
        import traceback
        traceback.print_exc()
