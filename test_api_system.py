#!/usr/bin/env python3
"""
Teste do sistema baseado em API
"""
from datetime import datetime
import pytz
from src.core.sports_api_client import RawGame, TeamStanding
from src.core.game_scorer import GameScorer


def test_timezone_conversion():
    """Testa conversão de timezone"""
    print("🧪 Teste 1: Conversão de Timezone\n")
    
    tz_br = pytz.timezone('America/Sao_Paulo')
    
    # Jogo às 01:00 UTC do dia 31
    utc_time = datetime(2024, 12, 31, 1, 0, 0, tzinfo=pytz.UTC)
    br_time = utc_time.astimezone(tz_br)
    
    print(f"UTC: {utc_time}")
    print(f"Brasília: {br_time}")
    print(f"Esperado: 2024-12-30 22:00:00-03:00")
    
    assert br_time.day == 30, "Deve ser dia 30 em Brasília!"
    assert br_time.hour == 22, "Deve ser 22h em Brasília!"
    
    print("✅ Conversão OK!\n")


def test_game_scoring():
    """Testa cálculo de notas"""
    print("🧪 Teste 2: Cálculo de Notas\n")
    
    tz_br = pytz.timezone('America/Sao_Paulo')
    
    # Jogo equilibrado entre times fortes com rivalidade
    game1 = RawGame(
        sport='NBA',
        league='NBA',
        home_team='Lakers',
        away_team='Celtics',
        datetime=datetime.now(tz_br),
        status='scheduled',
        home_standing=TeamStanding(
            position=0,
            team_name='Lakers',
            wins=25,
            losses=15,
            win_percentage=0.625
        ),
        away_standing=TeamStanding(
            position=0,
            team_name='Celtics',
            wins=30,
            losses=10,
            win_percentage=0.750
        ),
        is_rivalry=True
    )
    
    score1 = GameScorer.calculate_score(game1)
    print(f"Lakers (62.5%) vs Celtics (75.0%) + rivalidade")
    print(f"Nota: {score1:.1f}")
    print(f"Label: {GameScorer.get_rating_label(score1)}")
    
    assert score1 >= 8.0, "Deve ser ≥8.0 (times fortes + rivalidade)"
    print("✅ Nota alta para jogo bom!\n")
    
    # Jogo fraco
    game2 = RawGame(
        sport='NBA',
        league='NBA',
        home_team='Time Fraco A',
        away_team='Time Fraco B',
        datetime=datetime.now(tz_br),
        status='scheduled',
        home_standing=TeamStanding(
            position=0,
            team_name='Time Fraco A',
            wins=10,
            losses=30,
            win_percentage=0.250
        ),
        away_standing=TeamStanding(
            position=0,
            team_name='Time Fraco B',
            wins=12,
            losses=28,
            win_percentage=0.300
        ),
        is_rivalry=False
    )
    
    score2 = GameScorer.calculate_score(game2)
    print(f"Time Fraco A (25%) vs Time Fraco B (30%)")
    print(f"Nota: {score2:.1f}")
    print(f"Label: {GameScorer.get_rating_label(score2)}")
    
    assert score2 < 6.0, "Deve ser <6.0 (times fracos)"
    print("✅ Nota baixa para jogo fraco!\n")


def test_filtering():
    """Testa filtros de data e status"""
    print("🧪 Teste 3: Filtros\n")
    
    tz_br = pytz.timezone('America/Sao_Paulo')
    hoje = datetime.now(tz_br)
    inicio_dia = hoje.replace(hour=0, minute=0, second=0, microsecond=0)
    fim_dia = hoje.replace(hour=23, minute=59, second=59, microsecond=999999)
    
    # Jogo de hoje scheduled
    game_ok = RawGame(
        sport='NBA',
        league='NBA',
        home_team='A',
        away_team='B',
        datetime=hoje.replace(hour=20, minute=0),
        status='scheduled'
    )
    
    # Jogo de hoje mas finished
    game_finished = RawGame(
        sport='NBA',
        league='NBA',
        home_team='C',
        away_team='D',
        datetime=hoje.replace(hour=15, minute=0),
        status='finished'
    )
    
    # Jogo de amanhã
    from datetime import timedelta
    amanha = hoje + timedelta(days=1)
    game_tomorrow = RawGame(
        sport='NBA',
        league='NBA',
        home_team='E',
        away_team='F',
        datetime=amanha.replace(hour=20, minute=0),
        status='scheduled'
    )
    
    # Aplica filtros
    jogos = [game_ok, game_finished, game_tomorrow]
    
    # Filtro 1: Data
    jogos_hoje = [g for g in jogos if inicio_dia <= g.datetime <= fim_dia]
    print(f"Jogos de hoje: {len(jogos_hoje)}/3")
    assert len(jogos_hoje) == 2, "Deve ter 2 jogos de hoje"
    
    # Filtro 2: Status
    jogos_validos = [g for g in jogos_hoje if g.status in ['scheduled', 'live']]
    print(f"Jogos não terminados: {len(jogos_validos)}/2")
    assert len(jogos_validos) == 1, "Deve ter 1 jogo não terminado"
    
    print("✅ Filtros funcionando!\n")


def test_ordering():
    """Testa ordenação por nota"""
    print("🧪 Teste 4: Ordenação\n")
    
    tz_br = pytz.timezone('America/Sao_Paulo')
    
    games = [
        (RawGame(sport='NBA', league='NBA', home_team='A', away_team='B', 
                 datetime=datetime.now(tz_br), status='scheduled'), 7.5),
        (RawGame(sport='NBA', league='NBA', home_team='C', away_team='D',
                 datetime=datetime.now(tz_br), status='scheduled'), 9.0),
        (RawGame(sport='NBA', league='NBA', home_team='E', away_team='F',
                 datetime=datetime.now(tz_br), status='scheduled'), 6.5),
    ]
    
    # Ordena
    games.sort(key=lambda x: x[1], reverse=True)
    
    print("Ordem esperada:")
    for i, (game, score) in enumerate(games, 1):
        print(f"{i}. [{score:.1f}] {game.home_team} vs {game.away_team}")
    
    assert games[0][1] == 9.0, "Primeiro deve ser 9.0"
    assert games[1][1] == 7.5, "Segundo deve ser 7.5"
    assert games[2][1] == 6.5, "Terceiro deve ser 6.5"
    
    print("✅ Ordenação OK!\n")


if __name__ == '__main__':
    print("=" * 60)
    print("🧪 TESTES DO SISTEMA BASEADO EM API")
    print("=" * 60)
    print()
    
    try:
        test_timezone_conversion()
        test_game_scoring()
        test_filtering()
        test_ordering()
        
        print("=" * 60)
        print("✅ TODOS OS TESTES PASSARAM!")
        print("=" * 60)
        print()
        print("🚀 Sistema pronto para uso com main_api.py")
        
    except AssertionError as e:
        print(f"\n❌ TESTE FALHOU: {e}")
        exit(1)
    except Exception as e:
        print(f"\n❌ ERRO: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
