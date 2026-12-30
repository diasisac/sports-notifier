# 🚀 Como Expandir o Projeto

Este projeto foi feito para ser facilmente expansível. Aqui estão algumas ideias:

## 📰 Bot de Notícias Esportivas

Crie um novo workflow `.github/workflows/news.yml`:

```yaml
name: Sports News

on:
  schedule:
    - cron: '0 12 * * *'  # 9h BR, diariamente
  workflow_dispatch:

jobs:
  send-news:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: |
          pip install -r requirements.txt
          playwright install chromium
          python news_bot.py
        env:
          WHATSAPP_PHONE: ${{ secrets.WHATSAPP_PHONE }}
          WHATSAPP_API_KEY: ${{ secrets.WHATSAPP_API_KEY }}
```

Depois crie `news_bot.py`:

```python
from src.scrapers.base_scraper import BaseScraper
from src.notifiers.whatsapp_notifier import WhatsAppNotifier
import os

class NewsScraper(BaseScraper):
    def scrape_top_news(self):
        self.page.goto('https://ge.globo.com/')
        # ... scrape notícias
        return news_list

# Use o notificador
notifier = WhatsAppNotifier(
    os.getenv('WHATSAPP_PHONE'),
    os.getenv('WHATSAPP_API_KEY')
)
# ... envie notícias
```

## 📊 Bot de Resultados

Envie resultados dos jogos do dia anterior:

```python
# results_bot.py
from src.scrapers.base_scraper import BaseScraper

class ResultsScraper(BaseScraper):
    def scrape_yesterday_results(self):
        # Busca resultados de ontem
        pass
```

Workflow em `.github/workflows/results.yml` rodando às 7h da manhã.

## 🎾 Adicionar Mais Esportes

### Exemplo: Adicionar Tênis

Crie `src/scrapers/tennis_scraper.py`:

```python
from src.scrapers.base_scraper import BaseScraper
from src.core.models import Game

class TennisScraper(BaseScraper):
    def scrape_today_games(self):
        self.page.goto('https://www.atptour.com/')
        # ... scrape jogos
        
        return [
            Game(
                league='ATP 1000',
                sport='TÊNIS',
                home_team='Djokovic',
                away_team='Nadal',
                datetime=game_time,
                importance_score=9.5,
                context='Final de Masters 1000',
                stakes='Título importante no circuito'
            )
        ]
```

Adicione no `src/core/aggregator.py`:

```python
from src.scrapers.tennis_scraper import TennisScraper

# No método get_today_games():
with TennisScraper() as scraper:
    tennis_games = scraper.scrape_today_games()
    all_games.extend(tennis_games)
```

## 🏎️ Fórmula 1 / MMA / Outros

Mesmo padrão! Crie um scraper e adicione ao agregador.

## 💬 Múltiplos Destinatários

### Opção 1: Lista de números (CallMeBot Premium?)

CallMeBot gratuito é 1 número por vez. Para múltiplos:

```python
# Em whatsapp_notifier.py
class MultiWhatsAppNotifier:
    def __init__(self, phones_and_keys):
        self.notifiers = [
            WhatsAppNotifier(phone, key) 
            for phone, key in phones_and_keys
        ]
    
    def send_to_all(self, message):
        for notifier in self.notifiers:
            notifier.send_message(message)
```

### Opção 2: Telegram Channel/Group

Crie um canal no Telegram e adicione o bot como admin:

```python
# Envia para canal público
chat_id = '@seu_canal'  # Em vez de chat_id numérico
```

## 📈 Dashboard Web

Use GitHub Pages para mostrar jogos do dia:

```python
# generate_dashboard.py
import json
from src.core.aggregator import GamesAggregator

agg = GamesAggregator()
games = agg.get_today_games()

# Gera JSON
with open('docs/games.json', 'w') as f:
    json.dump([vars(g) for g in games], f)

# Gera HTML
html = """
<!DOCTYPE html>
<html>
<head><title>Sports Today</title></head>
<body>
    <h1>🏆 Jogos de Hoje</h1>
    <div id="games"></div>
    <script>
        fetch('games.json')
            .then(r => r.json())
            .then(games => {
                // Renderiza jogos
            });
    </script>
</body>
</html>
"""
with open('docs/index.html', 'w') as f:
    f.write(html)
```

No workflow:
```yaml
- name: Deploy to GitHub Pages
  uses: peaceiris/actions-gh-pages@v3
  with:
    github_token: ${{ secrets.GITHUB_TOKEN }}
    publish_dir: ./docs
```

## 🤖 Integrar com Discord

```python
import requests

class DiscordNotifier:
    def __init__(self, webhook_url):
        self.webhook_url = webhook_url
    
    def send_message(self, message):
        payload = {
            'content': message,
            'username': 'Sports Bot'
        }
        requests.post(self.webhook_url, json=payload)
```

Crie um webhook no Discord e use!

## 📧 Email Notifications

```python
import smtplib
from email.mime.text import MIMEText

class EmailNotifier:
    def __init__(self, smtp_host, smtp_user, smtp_pass, to_email):
        # ... config
        pass
    
    def send_message(self, subject, body):
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = self.smtp_user
        msg['To'] = self.to_email
        
        with smtplib.SMTP(self.smtp_host, 587) as server:
            server.starttls()
            server.login(self.smtp_user, self.smtp_pass)
            server.send_message(msg)
```

Use Gmail SMTP gratuito!

## 🔔 Push Notifications (PWA)

Crie um mini PWA que registra service worker e recebe notificações via web push.

## 🎨 Personalização de Mensagens

Crie templates diferentes:

```python
# src/core/templates.py

TEMPLATE_COMPACT = """
{emoji} {league}
{home} vs {away} - {time}
Nota: {score}/10
"""

TEMPLATE_DETAILED = """
{emoji} *{league}*
🏟️ {home} vs {away}
🕐 {datetime}
⭐ Nota: {score}/10

📊 *Por que assistir:*
{context}

🎯 *Em jogo:* {stakes}
"""

def format_game(game, template='detailed'):
    if template == 'compact':
        return TEMPLATE_COMPACT.format(...)
    return TEMPLATE_DETAILED.format(...)
```

## 🌍 Multi-idioma

```python
# src/core/i18n.py

TRANSLATIONS = {
    'pt-BR': {
        'games_today': '🏆 JOGOS DE HOJE',
        'importance': 'Nota',
        # ...
    },
    'en': {
        'games_today': '🏆 TODAY\'S GAMES',
        'importance': 'Rating',
        # ...
    }
}

def t(key, lang='pt-BR'):
    return TRANSLATIONS[lang][key]
```

## 🧪 Testes Automatizados

Crie `tests/test_scrapers.py`:

```python
import pytest
from src.scrapers.futebol_scraper import FutebolScraper

def test_futebol_scraper():
    with FutebolScraper() as scraper:
        games = scraper.scrape_today_games()
        assert isinstance(games, list)
        # ... mais testes
```

Adicione no workflow:
```yaml
- name: Run tests
  run: pytest tests/
```

## 📦 Pacote PyPI

Transforme em um pacote instalável:

```bash
pip install sports-notifier
sports-notifier --config config.yml
```

## 🎁 Mais Ideias

- **Histórico:** Salve jogos passados em SQLite
- **Estatísticas:** "Você assistiu X jogaços este mês"
- **Favoritos:** Filtre apenas seus times favoritos
- **Odds:** Adicione odds de apostas (apenas informativo)
- **Streaming:** Links onde assistir legalmente
- **Calendário:** Exporte para Google Calendar
- **Reminder:** Notificação 30min antes do jogo
- **Live Score:** Updates durante o jogo

---

**💡 Sua ideia não está aqui?**

A arquitetura modular permite qualquer expansão. Basta:

1. Criar um novo scraper em `src/scrapers/`
2. Criar um notificador em `src/notifiers/` (se necessário)
3. Criar um workflow em `.github/workflows/`
4. Pronto!

**Happy Coding! ⚽🏀🏈**
