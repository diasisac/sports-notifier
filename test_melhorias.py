#!/usr/bin/env python3
"""
Teste das melhorias implementadas
"""
from datetime import datetime
from unittest.mock import Mock, patch

from src.core.context_enricher import ContextEnricher
from src.core.espn_injuries import (
    InjuredPlayer,
    add_roster_jersey_numbers,
)
from src.core.espn_nba_schedule import fetch_nba_schedule
from src.core.models import Game
from src.core.player_labels import format_athlete_label, format_player_label
from src.core.sports_api_client import RawGame, TeamStanding
from src.core.standings_enricher import StandingsEnricher
from src.notifiers.telegram_notifier import TelegramNotifier
import pytz


def test_ordenacao():
    """Testa se ordenação por nota funciona"""
    print("🧪 Testando ordenação por importância...\n")
    
    tz = pytz.timezone('America/Sao_Paulo')
    hoje = datetime.now(tz)
    
    # Cria jogos com notas diferentes
    jogos = [
        Game(
            league="Brasileirão",
            sport="FUTEBOL",
            home_team="Time A",
            away_team="Time B",
            datetime=hoje,
            importance_score=5.5,
            context="Jogo mediano",
            stakes="Nada importante"
        ),
        Game(
            league="Champions League",
            sport="FUTEBOL",
            home_team="Time C",
            away_team="Time D",
            datetime=hoje,
            importance_score=9.5,
            context="Semifinal",
            stakes="Vaga na final"
        ),
        Game(
            league="NBA",
            sport="NBA",
            home_team="Lakers",
            away_team="Celtics",
            datetime=hoje,
            importance_score=8.0,
            context="Rivalidade",
            stakes="Liderança"
        ),
    ]
    
    # Ordena
    jogos_ordenados = sorted(jogos, key=lambda x: x.importance_score, reverse=True)
    
    print("Ordem esperada (maior → menor):")
    for i, jogo in enumerate(jogos_ordenados, 1):
        print(f"{i}. [{jogo.importance_score:.1f}] {jogo.home_team} vs {jogo.away_team}")
    
    # Valida
    assert jogos_ordenados[0].importance_score == 9.5, "Primeiro deve ser 9.5"
    assert jogos_ordenados[1].importance_score == 8.0, "Segundo deve ser 8.0"
    assert jogos_ordenados[2].importance_score == 5.5, "Terceiro deve ser 5.5"
    
    print("\n✅ Ordenação OK!\n")


def test_transmissao():
    """Testa se campo transmissão está presente"""
    print("🧪 Testando campo de transmissão...\n")
    
    tz = pytz.timezone('America/Sao_Paulo')
    hoje = datetime.now(tz)
    
    jogo = Game(
        league="NBA",
        sport="NBA",
        home_team="Lakers",
        away_team="Celtics",
        datetime=hoje,
        importance_score=8.5,
        context="Jogo importante",
        stakes="Liderança",
        broadcast="ESPN, Star+"
    )
    
    mensagem = jogo.format_message()
    
    print("Mensagem formatada:")
    print(mensagem)
    
    # Valida
    assert "📺" in mensagem, "Deve ter emoji de TV"
    assert "📺 ESPN, Star+" in mensagem
    assert "ESPN, Star+" in mensagem, "Deve ter canais"
    
    print("\n✅ Campo transmissão OK!\n")


def test_classificacao():
    """Testa classificação por nota"""
    print("🧪 Testando classificação por nota...\n")
    
    tz = pytz.timezone('America/Sao_Paulo')
    hoje = datetime.now(tz)
    
    testes = [
        (9.5, "🔥🔥🔥 IMPERDÍVEL!"),
        (8.0, "🔥🔥 JOGAÇO!"),
        (6.5, "🔥 BOM"),
        (4.5, "👍 PODE ASSISTIR"),
        (3.0, "⚪ JOGO COMUM"),
    ]
    
    for nota, esperado in testes:
        jogo = Game(
            league="Test",
            sport="FUTEBOL",
            home_team="A",
            away_team="B",
            datetime=hoje,
            importance_score=nota,
            context="test",
            stakes="test"
        )
        
        classificacao = jogo._get_rating_stars()
        print(f"Nota {nota:.1f} → {classificacao}")
        assert classificacao == esperado, f"Nota {nota} deveria ser '{esperado}' mas foi '{classificacao}'"
    
    print("\n✅ Classificação OK!\n")


def test_modelo_completo():
    """Testa modelo Game completo"""
    print("🧪 Testando modelo Game completo...\n")
    
    tz = pytz.timezone('America/Sao_Paulo')
    hoje = datetime.now(tz)
    
    jogo = Game(
        league="Champions League",
        sport="FUTEBOL",
        home_team="Real Madrid",
        away_team="Manchester City",
        datetime=hoje,
        importance_score=9.2,
        context="Semifinal da Champions, Real defende título",
        stakes="Vaga na final da Champions League",
        stars="Real: Vinicius Jr (8 gols), Bellingham. City: Haaland (12 gols)",
        best_of_season="Haaland lidera artilharia (36 gols), Vinicius melhor driblador",
        broadcast="HBO Max, TNT Sports"
    )
    
    # Verifica campos
    assert jogo.broadcast == "HBO Max, TNT Sports"
    assert jogo.importance_score == 9.2
    assert jogo.stars is not None
    assert jogo.best_of_season is not None
    
    # Formata mensagem
    mensagem = jogo.format_message()
    
    # Valida presença de seções
    assert "📺 HBO Max, TNT Sports" in mensagem
    assert "🎯 *Disputando:*" in mensagem
    assert "📊 *Contexto:*" in mensagem
    assert "⭐ *ESTRELAS*" in mensagem
    assert "🏆 *Melhores temporada:*" in mensagem
    assert "🔥🔥🔥 IMPERDÍVEL!" in mensagem
    
    print("Mensagem completa:")
    print("-" * 50)
    print(mensagem)
    print("-" * 50)
    
    print("\n✅ Modelo completo OK!\n")


def test_layout_telegram_ranqueado():
    tz = pytz.timezone('America/Sao_Paulo')
    game = Game(
        league="NBA - Temporada regular",
        sport="NBA",
        home_team="Timberwolves",
        away_team="Nuggets",
        datetime=tz.localize(datetime(2026, 12, 31, 18, 0)),
        importance_score=6.0,
        context="",
        stakes="Temporada regular",
        broadcast="Prime Video",
        stars=(
            "[MIN Guard #1] LaMelo Ball (18.8), "
            "[MIN Forward #3] Jaden McDaniels (17.6 PPG, 6.4 RPG, 3.8 APG), "
            "[DEN Center #15] Nikola Jokic "
            "(23.5 PPG, 9.9 RPG, 8.9 APG, 1.5 SPG, 0.7 BPG)"
        ),
        campaign=(
            "MIN 22-12 (64.7%) *POS* 3 • *CONF* Oeste\n"
            "DEN 18-13 (58.1%) *POS* 4 • *CONF* Oeste"
        ),
        recent_results=(
            "Timberwolves\n✅ 113-101 Nuggets\n❌ 104-105 Warriors\n\n"
            "Nuggets\n❌ 101-113 Timberwolves"
        ),
        head_to_head="2026 113-101 ✅ MIN (Temporada regular)",
        home_team_abbreviation="MIN",
        away_team_abbreviation="DEN",
        unavailable_players="Anthony Edwards",
        unavailable_player_labels=["[MIN Forward #1] Anthony Edwards"],
        unavailable_star_players=[
            "[MIN Forward #1] Anthony Edwards — 33.3 pts, 4.8 reb, 3.5 ast"
        ],
    )
    notifier = TelegramNotifier("token", "chat")
    sent_messages = []
    notifier.send_message = lambda message: sent_messages.append(message) or True

    notifier._send_sport_in_batches("NBA", "🏀", [game])
    message = sent_messages[0]

    assert "🏀 *NBA • Temporada regular*" in message
    assert "📅 31/12\n" in message
    assert "Do melhor para o menos" not in message
    assert "1️⃣ *TIMBERWOLVES x NUGGETS*" in message
    assert "🕕 18:00 • 🔥 BOM" in message
    assert "🏁 *ÚLTIMOS 5 JOGOS*\nTimberwolves\n✅ 113-101 Nuggets" in message
    assert "MIN 22-12 (64.7%) *POS* 3 • *CONF* Oeste" in message
    assert "🤝 *CONFRONTOS (MIN x DEN)*" in message
    assert (
        "MIN LaMelo Ball#1 (Guard)\n18.8\n"
        "MIN Jaden McDaniels#3 (Forward)\n"
        "17.6 pts • 6.4 reb • 3.8 ast\n\n"
        "DEN Nikola Jokic#15 (Center)\n"
        "23.5 pts • 9.9 reb • 8.9 ast\n1.5 rou • 0.7 toc"
    ) in message
    assert "MIN Anthony Edwards#1 (Forward)\n33.3 pts • 4.8 reb • 3.5 ast" in message
    assert "DEN Nenhum informado" not in message


def test_posicao_e_conferencia_espn():
    response = Mock()
    response.json.return_value = {
        "children": [{
            "name": "Western Conference",
            "abbreviation": "West",
            "standings": {
                "entries": [{
                    "team": {"id": "11", "displayName": "Houston Rockets"},
                    "stats": [
                        {"name": "playoffSeed", "value": 3},
                        {"name": "wins", "value": 22},
                        {"name": "losses", "value": 11},
                        {"name": "winPercent", "value": 0.667},
                    ],
                }],
            },
        }],
    }
    enricher = StandingsEnricher()
    with patch.object(enricher.s, "get", return_value=response):
        standings = enricher._league_standings("basketball/nba")

    rockets = standings["11"]
    assert rockets.position == 3
    assert rockets.conference == "Oeste"
    assert rockets.wins == 22
    assert rockets.win_percentage == 0.667
    assert ContextEnricher._format_team_info("NBA", "HOU", rockets) == (
        "HOU 22-11 (66.7%) *POS* 3 • *CONF* Oeste"
    )


def test_enriquecimento_standings_nba_e_nfl():
    tz = pytz.timezone("America/Sao_Paulo")
    for sport, enrich_method in (("NBA", "_nba"), ("NFL", "_nfl")):
        game = RawGame(
            sport=sport,
            league=sport,
            home_team="Houston Rockets",
            away_team="Dallas Mavericks",
            datetime=tz.localize(datetime(2027, 1, 1, 20, 0)),
            status="scheduled",
        )
        home_standing = TeamStanding(
            position=3,
            team_name="Houston Rockets",
            wins=22,
            losses=11,
            win_percentage=0.667,
            conference="Oeste",
        )
        away_standing = TeamStanding(
            position=5,
            team_name="Dallas Mavericks",
            wins=20,
            losses=11,
            win_percentage=0.645,
            conference="Oeste",
        )
        response = Mock()
        response.json.return_value = {
            "events": [{
                "competitions": [{
                    "competitors": [
                        {
                            "homeAway": "home",
                            "team": {"id": "11", "displayName": "Houston Rockets"},
                        },
                        {
                            "homeAway": "away",
                            "team": {"id": "6", "displayName": "Dallas Mavericks"},
                        },
                    ],
                }],
            }],
        }
        enricher = StandingsEnricher()
        with (
            patch.object(
                enricher,
                "_league_standings",
                return_value={"11": home_standing, "6": away_standing},
            ),
            patch.object(enricher.s, "get", return_value=response),
        ):
            getattr(enricher, enrich_method)([game], "20270101")

        assert game.home_standing is home_standing
        assert game.away_standing is away_standing


def test_numero_camisa_desfalque_busca_elenco():
    response = Mock()
    response.json.return_value = {
        "athletes": [
            {
                "position": "offense",
                "items": [{"id": "4712863", "jersey": "18"}],
            },
        ],
    }
    player = InjuredPlayer(
        name="Mouhamed Gueye",
        athlete_id="4712863",
        team_abbreviation="ATL",
        position_abbreviation="F",
        sport="NBA",
    )
    with patch(
        "src.core.espn_injuries.requests.get",
        return_value=response,
    ):
        enriched = add_roster_jersey_numbers(
            "basketball/nba",
            "test-team-roster",
            [player],
        )

    assert enriched[0].display_label == "[ATL Forward #18] Mouhamed Gueye"


def test_contexto_jogadores_identificados():
    tz = pytz.timezone('America/Sao_Paulo')
    hoje = datetime.now(tz)
    raw_game = RawGame(
        sport="NBA",
        league="NBA",
        home_team="Warriors",
        away_team="Lakers",
        datetime=hoje,
        status="scheduled",
        stars="[GS Point Guard] Stephen Curry (30.0 PPG), [LAL Center] Anthony Davis (25.0 PPG)",
        unavailable_players="Stephen Curry",
        unavailable_star_players=["[GS Point Guard] Stephen Curry — 30.0 pts"],
        unavailable_player_labels=["[GS Point Guard] Stephen Curry"],
        home_team_abbreviation="GS",
        away_team_abbreviation="LAL",
    )

    def recent_results(game, team, current_year):
        if team[1] == "Warriors":
            return "Warriors: ✅ 113-101 Lakers, ❌ 104-105 Celtics"
        return "Lakers: sem resultados concluídos encontrados"

    with patch.object(ContextEnricher, "_recent_results", side_effect=recent_results):
        formatted = ContextEnricher().enrich_game(raw_game, 6.0).format_message()

    assert format_player_label("Stephen Curry", "GS", "PG", "NBA") == (
        "[GS Point Guard] Stephen Curry"
    )
    assert format_player_label("Cooper Flagg", "DAL", "F", "NBA", "32") == (
        "[DAL Forward #32] Cooper Flagg"
    )
    assert format_athlete_label(
        {
            "fullName": "Cooper Flagg",
            "jersey": "32",
            "position": {"abbreviation": "F"},
        },
        "DAL",
        "NBA",
    ) == "[DAL Forward #32] Cooper Flagg"
    assert "⭐ *ESTRELAS*\nLAL Anthony Davis (Center)\n25.0 pts" in formatted
    assert (
        "⭐🚑 *ESTRELAS DESFALCADAS*\n"
        "GS Stephen Curry (Point Guard)\n30.0 pts"
    ) in formatted
    assert "Warriors\n✅ 113-101 Lakers\n❌ 104-105 Celtics" in formatted
    assert "Lakers\nsem resultados concluídos encontrados" in formatted
    assert "🤝 *CONFRONTOS (GS x LAL)*" in formatted
    assert "📊 *CAMPANHA (ESPN)*\nGS: campanha indisponível" in formatted
    assert "LAL Nenhum informado" not in formatted
    assert "Stephen Curry (30.0 PPG)" not in formatted
    assert not any(line.startswith("• ") for line in formatted.splitlines())


def test_ultimos_confrontos_diretos():
    tz = pytz.timezone('America/Sao_Paulo')
    game = RawGame(
        sport="NBA",
        league="NBA",
        home_team="Timberwolves",
        away_team="Nuggets",
        datetime=tz.localize(datetime(2026, 12, 31, 18, 0)),
        status="scheduled",
        home_team_id="1",
        away_team_id="2",
        season_year=2026,
        home_team_abbreviation="MIN",
        away_team_abbreviation="DEN",
    )

    def matchup_event(year, month, day, home_score, away_score, event_id):
        return {
            "id": event_id,
            "date": f"{year}-{month:02d}-{day:02d}T20:00:00Z",
            "season": {"type": {"name": "Regular Season"}},
            "competitions": [{
                "status": {"type": {"completed": True}},
                "competitors": [
                    {
                        "team": {
                            "id": "1",
                            "shortDisplayName": "Timberwolves",
                            "abbreviation": "MIN",
                        },
                        "score": str(home_score),
                    },
                    {
                        "team": {
                            "id": "2",
                            "shortDisplayName": "Nuggets",
                            "abbreviation": "DEN",
                        },
                        "score": str(away_score),
                    },
                ],
            }],
        }

    schedules = {
        2026: [
            matchup_event(2026, 12, 1, 110, 100, "g1"),
            matchup_event(2026, 11, 1, 105, 103, "g2"),
        ],
        2025: [
            matchup_event(2025, 12, 1, 100, 99, "g3"),
            matchup_event(2025, 11, 1, 98, 102, "g4"),
            matchup_event(2025, 10, 1, 120, 115, "g5"),
        ],
    }

    enricher = ContextEnricher()
    with patch.object(
        enricher,
        "_team_schedule_events",
        side_effect=lambda sport_path, team_id, team_name, year: schedules.get(year, []),
    ):
        results = enricher._head_to_head_results(game, 2026)

    result_lines = results.splitlines()
    assert "Últimos confrontos diretos" in result_lines[0]
    assert len(result_lines[1:]) == 5
    assert result_lines[1] == "01/12/2026 110-100 ✅ MIN (Temporada regular)"
    assert result_lines[-1] == "01/10/2025 120-115 ✅ MIN (Temporada regular)"

    recent_events = [
        matchup_event(2026, 7, day, 100 + day, 99, f"recent-{day}")
        for day in range(1, 7)
    ]
    with patch.object(enricher, "_team_schedule_events", return_value=recent_events):
        recent_results = enricher._recent_results(
            game,
            (game.home_team_id, game.home_team),
            2026,
        )
    assert recent_results.startswith(
        "Timberwolves: ✅ 106-99 Nuggets, ✅ 105-99 Nuggets"
    )
    assert recent_results.count(" Nuggets") == 5


def test_status_intervalo_nba_e_ao_vivo():
    tz = pytz.timezone('America/Sao_Paulo')
    requested_date = tz.localize(datetime(2026, 12, 31, 12, 0))
    event = {
        "date": "2026-12-31T21:00:00Z",
        "season": {"year": 2026, "type": {"name": "Regular Season"}},
        "competitions": [{
            "status": {"type": {"name": "STATUS_HALFTIME"}},
            "competitors": [
                {
                    "homeAway": "home",
                    "team": {
                        "id": "1",
                        "displayName": "Minnesota Timberwolves",
                        "shortDisplayName": "Timberwolves",
                        "abbreviation": "MIN",
                    },
                },
                {
                    "homeAway": "away",
                    "team": {
                        "id": "2",
                        "displayName": "Denver Nuggets",
                        "shortDisplayName": "Nuggets",
                        "abbreviation": "DEN",
                    },
                },
            ],
        }],
    }
    response = Mock()
    response.json.return_value = {"events": [event]}

    with (
        patch("src.core.espn_nba_schedule.requests.get", return_value=response),
        patch(
            "src.core.espn_nba_schedule.fetch_team_unavailable_players",
            return_value=None,
        ),
    ):
        games = fetch_nba_schedule(requested_date, tz)

    assert len(games) == 1
    assert games[0].status == "live"


if __name__ == '__main__':
    print("=" * 60)
    print("🧪 TESTE DAS MELHORIAS - SPORTS NOTIFIER")
    print("=" * 60)
    print()
    
    try:
        test_ordenacao()
        test_transmissao()
        test_classificacao()
        test_modelo_completo()
        test_layout_telegram_ranqueado()
        test_posicao_e_conferencia_espn()
        test_enriquecimento_standings_nba_e_nfl()
        test_numero_camisa_desfalque_busca_elenco()
        test_contexto_jogadores_identificados()
        test_ultimos_confrontos_diretos()
        test_status_intervalo_nba_e_ao_vivo()
        
        print("=" * 60)
        print("✅ TODOS OS TESTES PASSARAM!")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n❌ TESTE FALHOU: {e}")
        exit(1)
    except Exception as e:
        print(f"\n❌ ERRO: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
