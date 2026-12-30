from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional


@dataclass
class Game:
    """Modelo de dados para um jogo"""
    league: str  # Liga/Campeonato
    sport: str  # NFL, NBA, FUTEBOL
    home_team: str
    away_team: str
    datetime: datetime
    importance_score: float  # 0-10
    context: str  # Por que é importante
    stakes: str  # O que está em jogo
    venue: Optional[str] = None
    # Informações extras opcionais
    stars: Optional[str] = None  # Estrelas do jogo
    best_of_season: Optional[str] = None  # Melhores da temporada
    extra_context: Optional[str] = None  # Contexto adicional detalhado
    broadcast: Optional[str] = None  # Onde assistir
    unavailable_players: Optional[str] = None  # Jogadores fora
    unavailable_star_players: Optional[List[str]] = None
    unavailable_player_labels: Optional[List[str]] = None
    campaign: Optional[str] = None
    recent_results: Optional[str] = None
    head_to_head: Optional[str] = None
    home_team_abbreviation: Optional[str] = None
    away_team_abbreviation: Optional[str] = None
    
    def format_message(
        self,
        rank: Optional[int] = None,
        include_sport_header: bool = True,
    ) -> str:
        """Formata o jogo para mensagem de Telegram (formato compacto)"""
        rating_stars = self._get_rating_stars()

        message = ""
        if include_sport_header:
            message += f"{self._get_sport_emoji()} *{self.league}*\n"
        rank_label = self._rank_label(rank)
        message += (
            f"{rank_label} *{self.home_team.upper()} x {self.away_team.upper()}*\n"
            if rank_label
            else f"🏟️ *{self.home_team.upper()} x {self.away_team.upper()}*\n"
        )
        message += (
            f"{self._get_clock_emoji()} {self.datetime.strftime('%H:%M')} "
            f"• {rating_stars}\n"
        )

        if self.broadcast:
            message += f"📺 {self.broadcast}\n"

        structured_context = any(
            value is not None
            for value in (self.campaign, self.recent_results, self.head_to_head)
        )
        if structured_context:
            if self.campaign:
                message += f"\n📊 *CAMPANHA (ESPN)*\n{self.campaign}\n"
            if self.recent_results:
                message += f"\n🏁 *ÚLTIMOS 5 JOGOS*\n{self.recent_results}\n"
            if self.head_to_head:
                home_abbreviation = self.home_team_abbreviation or self.home_team
                away_abbreviation = self.away_team_abbreviation or self.away_team
                message += (
                    f"\n🤝 *CONFRONTOS ({home_abbreviation} x "
                    f"{away_abbreviation})*\n{self.head_to_head}\n"
                )
        else:
            if self.stakes:
                message += f"\n🎯 *Disputando:* {self.stakes}\n"
            context_text = self.extra_context if self.extra_context else self.context
            if context_text:
                message += f"\n📊 *Contexto:* {context_text}\n"

        if self.stars:
            message += "\n⭐ *ESTRELAS*\n"
            message += self._format_grouped_player_entries(
                self._split_star_entries(self.stars)
            ) + "\n"

        if self.unavailable_star_players:
            message += "\n⭐🚑 *ESTRELAS DESFALCADAS*\n"
            message += (
                self._format_grouped_player_entries(
                    self.unavailable_star_players
                )
                + "\n"
            )

        if self.unavailable_players or self.unavailable_player_labels is not None:
            unavailable = self.unavailable_player_labels or [
                name.strip()
                for name in (self.unavailable_players or "").split(",")
                if name.strip()
            ]
            team_abbreviations = tuple(
                team
                for team in (
                    self.home_team_abbreviation,
                    self.away_team_abbreviation,
                )
                if team
            )
            unavailable_by_team = {team: [] for team in team_abbreviations}
            unassigned = []
            for name in unavailable:
                team, _, _, _ = self._parse_player_label(name)
                if team in unavailable_by_team:
                    unavailable_by_team[team].append(name)
                else:
                    unassigned.append(name)

            player_groups = [
                players
                for players in unavailable_by_team.values()
                if players
            ]
            if unassigned:
                player_groups.append(unassigned)
            if player_groups:
                message += "\n🚑 *DESFALQUES*\n"
                message += "\n\n".join(
                    "\n".join(
                        self._format_player_detail(player)
                        for player in players
                    )
                    for players in player_groups
                ) + "\n"

        if self.best_of_season:
            message += f"\n🏆 *Melhores temporada:* {self.best_of_season}\n"
        
        return message

    @staticmethod
    def _rank_label(rank: Optional[int]) -> str:
        if rank is None:
            return ""
        rank_emojis = {
            1: "1️⃣",
            2: "2️⃣",
            3: "3️⃣",
            4: "4️⃣",
            5: "5️⃣",
            6: "6️⃣",
            7: "7️⃣",
            8: "8️⃣",
            9: "9️⃣",
            10: "🔟",
        }
        return rank_emojis.get(rank, f"{rank}.")

    def _get_clock_emoji(self) -> str:
        clock_emojis = (
            "🕛", "🕐", "🕑", "🕒", "🕓", "🕔",
            "🕕", "🕖", "🕗", "🕘", "🕙", "🕚",
        )
        hour = self.datetime.hour % 12
        return clock_emojis[hour]

    @staticmethod
    def _parse_player_label(label: str):
        if not label.startswith("[") or "]" not in label:
            return "", "", "", label
        tag, name = label[1:].split("]", 1)
        parts = tag.strip().split(maxsplit=1)
        team = parts[0] if parts else ""
        position_tag = parts[1] if len(parts) > 1 else ""
        if " #" in position_tag:
            position, jersey_number = position_tag.rsplit(" #", 1)
        else:
            position, jersey_number = position_tag, ""
        return team, position, jersey_number, name.strip()

    @classmethod
    def _format_player_detail(cls, entry: str) -> str:
        if " — " in entry:
            player_label, stats = entry.split(" — ", 1)
        elif entry.endswith(")") and " (" in entry:
            player_label, stats = entry.rsplit(" (", 1)
            stats = stats[:-1]
        else:
            player_label, stats = entry, ""

        team, position, jersey_number, name = cls._parse_player_label(player_label)
        jersey = f"#{jersey_number}" if jersey_number else ""
        heading = (
            f"{team} {name}{jersey} ({position})"
            if team and position
            else player_label
        )
        stat_lines = cls._format_stat_lines(stats)
        return "\n".join([heading, *stat_lines]) if stat_lines else heading

    @classmethod
    def _format_grouped_player_entries(cls, entries: List[str]) -> str:
        groups = {}
        team_order = []
        for entry in entries:
            player_label = entry.split(" — ", 1)[0]
            team, _, _, _ = cls._parse_player_label(player_label)
            if team not in groups:
                groups[team] = []
                team_order.append(team)
            groups[team].append(cls._format_player_detail(entry))
        return "\n\n".join(
            "\n".join(groups[team]) for team in team_order
        )

    @staticmethod
    def _format_stat_lines(stats: str) -> List[str]:
        if not stats.strip():
            return []
        translations = {
            "PPG": "pts",
            "RPG": "reb",
            "APG": "ast",
            "SPG": "rou",
            "BPG": "toc",
        }
        values = []
        for item in stats.split(","):
            item = item.strip()
            for source, target in translations.items():
                if item.endswith(source):
                    item = f"{item[:-len(source)].strip()} {target}"
                    break
            if item:
                values.append(item)
        return [
            " • ".join(values[index:index + 3])
            for index in range(0, len(values), 3)
        ]

    @staticmethod
    def _split_star_entries(stars: str) -> List[str]:
        entries = []
        start = 0
        parentheses_depth = 0
        for index, character in enumerate(stars):
            if character == "(":
                parentheses_depth += 1
            elif character == ")":
                parentheses_depth = max(0, parentheses_depth - 1)
            elif character == "," and parentheses_depth == 0:
                entry = stars[start:index].strip()
                if entry:
                    entries.append(entry)
                start = index + 1
        final_entry = stars[start:].strip()
        if final_entry:
            entries.append(final_entry)
        return entries
    
    def _get_sport_emoji(self) -> str:
        """Retorna emoji do esporte"""
        emojis = {
            'NFL': '🏈',
            'NBA': '🏀',
            'FUTEBOL': '⚽'
        }
        return emojis.get(self.sport, '🏆')
    
    def _get_rating_stars(self) -> str:
        """Retorna classificação baseado na nota"""
        if self.importance_score >= 8.5:
            return "🔥🔥🔥 IMPERDÍVEL!"
        elif self.importance_score >= 7.0:
            return "🔥🔥 JOGAÇO!"
        elif self.importance_score >= 5.5:
            return "🔥 BOM"
        elif self.importance_score >= 4.0:
            return "👍 PODE ASSISTIR"
        else:
            return "⚪ JOGO COMUM"


@dataclass
class DailySummary:
    """Resumo diário de jogos"""
    date: datetime
    games: list[Game]
    
    def format_message(self) -> str:
        """Formata resumo completo para WhatsApp"""
        message = f"🗓️ *JOGOS DE {self.date.strftime('%d/%m/%Y')}*\n"
        message += "=" * 30 + "\n\n"
        
        # Agrupa por esporte
        sports_games = {}
        for game in self.games:
            if game.sport not in sports_games:
                sports_games[game.sport] = []
            sports_games[game.sport].append(game)
        
        # Ordena jogos por nota (maior primeiro)
        for sport in sports_games:
            sports_games[sport].sort(key=lambda x: x.importance_score, reverse=True)
        
        # Formata por esporte
        for sport, games in sports_games.items():
            if games:
                emoji = games[0]._get_sport_emoji()
                message += f"\n{emoji} *{sport}* - {len(games)} jogo(s)\n"
                message += "-" * 30 + "\n\n"
                
                for game in games:
                    message += game.format_message()
                    message += "\n" + "=" * 30 + "\n\n"
        
        return message
