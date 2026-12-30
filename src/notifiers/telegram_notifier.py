import requests
from typing import List
from src.core.models import Game, DailySummary


class TelegramNotifier:
    """
    Notificador via Telegram Bot (100% gratuito e estável)
    
    Setup:
    1. Fale com @BotFather no Telegram
    2. Crie um bot com /newbot
    3. Pegue o token
    4. Envie uma mensagem para seu bot
    5. Use @userinfobot para pegar seu chat_id
    """
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
        self.max_message_length = 4000
    
    def send_message(self, message: str) -> bool:
        """Envia mensagem via Telegram"""
        try:
            url = f"{self.base_url}/sendMessage"
            
            # Telegram suporta markdown
            payload = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'Markdown'
            }
            
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code == 200:
                print(f"✅ Mensagem enviada via Telegram")
                return True
            else:
                print(f"❌ Erro Telegram: {response.text}")
                return False
        
        except Exception as e:
            print(f"❌ Exceção Telegram: {e}")
            return False
    
    def send_games_list(self, games: List[Game]) -> bool:
        """Envia jogos separados por esporte, ordenados por importância (melhor primeiro)"""
        if not games:
            return self.send_message("📭 Nenhum jogaço programado para hoje.")

        sport_priority = ('FUTEBOL', 'NBA', 'NFL')
        sports_games = {sport: [] for sport in sport_priority}

        for game in games:
            if game.sport not in sports_games:
                sports_games[game.sport] = []
            sports_games[game.sport].append(game)
        
        # Ordena cada esporte por nota (maior primeiro)
        for sport in sports_games:
            sports_games[sport].sort(key=lambda x: x.importance_score, reverse=True)
        
        # Envia uma mensagem por esporte
        all_success = True
        
        sport_emojis = {
            'FUTEBOL': '⚽',
            'NBA': '🏀',
            'NFL': '🏈',
        }
        ordered_sports = sport_priority + tuple(
            sport for sport in sports_games if sport not in sport_priority
        )
        for sport in ordered_sports:
            sport_games = sports_games.get(sport, [])
            if sport_games:
                success = self._send_sport_in_batches(
                    sport,
                    sport_emojis.get(sport, '🏆'),
                    sport_games,
                )
                all_success = all_success and success
        
        return all_success
    
    def _send_sport_in_batches(self, sport_name: str, emoji: str, games: List[Game]) -> bool:
        """Divide um esporte em mensagens menores que o limite do Telegram."""
        batches = []
        current = []
        current_length = 0
        content_limit = self.max_message_length - 250

        for rank, game in enumerate(games, 1):
            game_text = (
                game.format_message(rank=rank, include_sport_header=False)
                + "\n━━━━━━━━━━━━━━\n"
            )
            for fragment in self._split_text(game_text, content_limit):
                if current and current_length + len(fragment) > content_limit:
                    batches.append(current)
                    current = []
                    current_length = 0
                current.append(fragment)
                current_length += len(fragment)

        if current:
            batches.append(current)

        all_success = True
        total_batches = len(batches)

        for batch_num, batch in enumerate(batches, 1):
            season_types = {
                game.stakes for game in games if game.stakes
            }
            season_label = (
                f" • {next(iter(season_types))}"
                if len(season_types) == 1
                else ""
            )
            message = f"{emoji} *{sport_name}{season_label}*\n"
            if total_batches > 1:
                message = f"{emoji} *{sport_name}{season_label} - Parte {batch_num}/{total_batches}*\n"
            message += (
                f"📅 {games[0].datetime.strftime('%d/%m')}\n"
                "━━━━━━━━━━━━━━\n"
            )
            message += "".join(batch)

            if len(message) > self.max_message_length:
                raise ValueError(
                    f"Mensagem de {sport_name} excede o limite do Telegram "
                    "mesmo após a divisão."
                )

            all_success = self.send_message(message) and all_success

        return all_success

    @staticmethod
    def _split_text(text: str, max_length: int) -> List[str]:
        """Divide texto longo sem descartar conteúdo, preferindo quebras naturais."""
        fragments = []
        while len(text) > max_length:
            split_at = text.rfind("\n", 0, max_length + 1)
            if split_at < max_length // 2:
                split_at = text.rfind(" ", 0, max_length + 1)
            if split_at < max_length // 2:
                split_at = max_length
            else:
                split_at += 1
            fragments.append(text[:split_at])
            text = text[split_at:]
        if text:
            fragments.append(text)
        return fragments
    
    def send_daily_summary(self, summary: DailySummary) -> bool:
        """Envia resumo diário"""
        message = summary.format_message()
        return self.send_message(message)
    
    def send_game(self, game: Game) -> bool:
        """Envia um único jogo"""
        message = "🚨 *JOGO IMPORTANTE HOJE!* 🚨\n\n"
        message += game.format_message()
        return self.send_message(message)

