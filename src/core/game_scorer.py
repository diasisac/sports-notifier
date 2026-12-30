"""
Game Scorer - Calcula nota de importância dos jogos no código
Fórmula: (qualidade * 7) + (equilíbrio * 3) + bônus
"""
from typing import Tuple
from src.core.sports_api_client import RawGame, TeamStanding


class GameScorer:
    """Calcula nota de importância baseado em dados objetivos"""

    _REGULAR_SCORE_CEILING = 5.9

    @staticmethod
    def _apply_campaign_gap_limit(nota: float, game: RawGame) -> float:
        if GameScorer._star_absence_count(game)[0]:
            return nota

        if (
            not game.home_standing
            or not game.away_standing
            or game.home_standing.win_percentage is None
            or game.away_standing.win_percentage is None
        ):
            return nota

        campaign_gap = abs(
            game.home_standing.win_percentage
            - game.away_standing.win_percentage
        )
        if campaign_gap + 1e-9 >= 0.30:
            return min(nota, GameScorer._REGULAR_SCORE_CEILING)
        return nota

    @staticmethod
    def _star_absence_count(game: RawGame) -> Tuple[int, bool]:
        impactful_absences = {
            summary.partition(" — ")[0].strip().casefold()
            for summary in (game.unavailable_star_players or [])
            if summary.strip()
        }
        if impactful_absences:
            return len(impactful_absences), True

        unavailable = [
            name.strip()
            for name in (game.unavailable_players or "").split(",")
            if name.strip()
        ]
        if not unavailable:
            return 0, False

        stars = [
            name.split(" (", 1)[0].strip()
            for name in (game.stars or "").split(",")
            if name.strip()
        ]
        if not stars:
            return 0, False

        important_out = {
            name.casefold()
            for name in unavailable
            if any(name == star or name in star or star in name for star in stars)
        }
        return len(important_out), False

    @staticmethod
    def _apply_unavailability_penalty(nota: float, game: RawGame) -> float:
        important_out, stats_verified = GameScorer._star_absence_count(game)
        if not important_out:
            return nota
        if stats_verified:
            return nota - important_out
        return nota - min(2.5, 1.0 + (0.5 * (important_out - 1)))

    @staticmethod
    def _apply_nba_back_to_back_penalty(nota: float, game: RawGame) -> float:
        teams_on_back_to_back = int(game.home_back_to_back) + int(game.away_back_to_back)
        return nota - (0.5 * teams_on_back_to_back)
    
    @staticmethod
    def calculate_score(game: RawGame) -> float:
        """
        Calcula nota de 0-10 baseado em win% e equilíbrio
        """
        if game.sport == 'NBA':
            score = GameScorer._score_nba(game)
        elif game.sport == 'NFL':
            score = GameScorer._score_nfl(game)
        elif game.sport == 'SOCCER':
            score = GameScorer._score_football(game)
        else:
            score = 5.0

        if score == 5.9 and GameScorer._star_absence_count(game)[0] > 0:
            return 6.0
        return score
    
    @staticmethod
    def _score_nba(game: RawGame) -> float:
        """
        NBA: (qualidade * 7.5) + (equilíbrio * 2.5)
        Ajustado para penalizar times fracos mesmo quando equilibrados
        """
        if not game.home_standing or not game.away_standing:
            nota = GameScorer._apply_unavailability_penalty(5.0, game)
            nota = GameScorer._apply_nba_back_to_back_penalty(nota, game)
            return round(min(10.0, max(0.0, nota)), 1)
        
        home_pct = game.home_standing.win_percentage or 0
        away_pct = game.away_standing.win_percentage or 0
        
        # Qualidade: média do aproveitamento (0-1)
        qualidade = (home_pct + away_pct) / 2
        
        # Equilíbrio: quanto menor a diferença, mais equilibrado (0-1)
        equilibrio = 1 - abs(home_pct - away_pct)
        
        # Nota base: qualidade * 7.5 + equilíbrio * 2.5
        nota = (qualidade * 7.5) + (equilibrio * 2.5)
        
        # Bônus: rivalidade (+0.5)
        if game.is_rivalry:
            nota += 0.5
        
        # Bônus: playoffs abril-junho (+0.5)
        month = game.datetime.month
        if 4 <= month <= 6:
            nota += 0.5

        nota = GameScorer._apply_unavailability_penalty(nota, game)
        nota = GameScorer._apply_nba_back_to_back_penalty(nota, game)
        nota = GameScorer._apply_campaign_gap_limit(nota, game)
        return round(min(10.0, max(0.0, nota)), 1)
    
    @staticmethod
    def _score_nfl(game: RawGame) -> float:
        """
        NFL: (qualidade * 7.5) + (equilíbrio * 2.5)
        """
        if not game.home_standing or not game.away_standing:
            return round(
                min(
                    10.0,
                    max(
                        0.0,
                        GameScorer._apply_unavailability_penalty(6.0, game),
                    ),
                ),
                1,
            )
        
        home_pct = game.home_standing.win_percentage or 0
        away_pct = game.away_standing.win_percentage or 0
        
        qualidade = (home_pct + away_pct) / 2
        equilibrio = 1 - abs(home_pct - away_pct)
        
        nota = (qualidade * 7.5) + (equilibrio * 2.5)
        
        # Bônus: rivalidade (+0.5)
        if game.is_rivalry:
            nota += 0.5
        
        # Bônus: playoffs janeiro-fevereiro (+1.0)
        month = game.datetime.month
        if month in [1, 2]:
            nota += 1.0
        elif month == 12:
            nota += 0.5
        nota = GameScorer._apply_unavailability_penalty(nota, game)
        nota = GameScorer._apply_campaign_gap_limit(nota, game)
        return round(min(10.0, max(0.0, nota)), 1)
    
    @staticmethod
    def _score_football(game: RawGame) -> float:
        """
        Prioriza confrontos que afetam diretamente título, vagas continentais ou rebaixamento.
        """
        score = 4.5
        league_name = game.league.lower()

        if "final" in league_name:
            score += 4.0
        elif "semi" in league_name:
            score += 3.0
        elif "quart" in league_name:
            score += 2.0
        elif "oitav" in league_name:
            score += 1.0

        if game.home_standing and game.away_standing:
            home_rank = game.home_standing.position or 999
            away_rank = game.away_standing.position or 999
            home_points = game.home_standing.points
            away_points = game.away_standing.points
            point_gap = (
                abs(home_points - away_points)
                if home_points is not None and away_points is not None
                else None
            )
            rank_gap = abs(home_rank - away_rank)

            if point_gap is not None and point_gap <= 6:
                if home_rank <= 2 and away_rank <= 2:
                    score += 3.5
                elif home_rank <= 4 and away_rank <= 4:
                    score += 2.0
                elif (
                    3 <= home_rank <= 7
                    and 3 <= away_rank <= 7
                    and rank_gap <= 2
                ):
                    score += 1.5
                elif (
                    5 <= home_rank <= 8
                    and 5 <= away_rank <= 8
                    and rank_gap <= 2
                ):
                    score += 1.0
                elif home_rank >= 16 and away_rank >= 16 and rank_gap <= 2:
                    score += 1.5

        if game.is_rivalry:
            score += 1.0

        score = GameScorer._apply_unavailability_penalty(score, game)
        return round(min(10.0, max(0.0, score)), 1)
    
    @staticmethod
    def get_rating_label(score: float) -> str:
        """Retorna label da nota"""
        if score >= 8.5:
            return "🔥🔥🔥 IMPERDÍVEL!"
        elif score >= 8.0:
            return "🔥🔥 JOGAÇO!"
        elif score >= 7.0:
            return "🔥 MUITO BOM"
        elif score >= 6.0:
            return "👍 BOM"
        else:
            return "⚪ REGULAR"
