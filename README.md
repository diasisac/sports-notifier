# ⚽🏀🏈 Sports Notifier

**Receba notificações automáticas dos melhores jogos do dia no Telegram/WhatsApp - 100% GRATUITO!**

## 🎯 O que faz?

- Busca automaticamente os principais jogos de **NFL**, **NBA** e **FUTEBOL** (BR + Internacional)
- Classifica cada jogo com nota de **0 a 10**
- Explica **por que** o jogo é importante
- Informa **o que está em jogo**
- Envia tudo via **WhatsApp** ou **Telegram**
- Roda automaticamente no **GitHub Actions** (gratuito)

## ⚡ Quick Start

### 1. Configure o WhatsApp

Veja o guia completo em **[SETUP.md](SETUP.md)**

**TL;DR:**
1. Adicione `+34 644 44 32 69` nos contatos como "CallMeBot"
2. Envie: `I allow callmebot to send me messages`
3. Guarde sua API Key

### 2. Configure os Secrets no GitHub

```
WHATSAPP_PHONE = 5511999999999
WHATSAPP_API_KEY = sua_api_key
```

### 3. Pronto! 🎉

O bot vai rodar automaticamente às **8h**, **12h** e **18h** (horário de Brasília).

## 📱 Exemplo de Notificação

```
🏆 JOGOS DE HOJE 🏆

🔥 IMPERDÍVEIS 🔥
=========================

⚽ Libertadores
🏟️ Flamengo vs Palmeiras
🕐 15/01 às 21:30
⭐ Nota: 9.5/10 🔥🔥🔥 IMPERDÍVEL!

📊 Por que é jogaço:
Jogo de Libertadores | Clássico entre grandes times | Fase eliminatória

🎯 Em jogo: Eliminação direta - quem perde está fora

=========================
```

## 🛠️ Tecnologias

- **Python 3.11+**
- **Playwright** (scraping headless)
- **BeautifulSoup4** (parse HTML)
- **GitHub Actions** (automação)
- **CallMeBot API** (WhatsApp gratuito)

## 🔧 Customização

### Mudar horários

Edite `.github/workflows/notify.yml`:

```yaml
schedule:
  - cron: '0 11 * * *'  # 8h BR
  - cron: '0 15 * * *'  # 12h BR  
  - cron: '0 21 * * *'  # 18h BR
```

### Ajustar nota mínima

No workflow, mude `MIN_GAME_RATING`:

```yaml
MIN_GAME_RATING: 7.0  # Apenas jogaços nota 7+
```

### Adicionar mais esportes

Crie um novo scraper em `src/scrapers/` seguindo o padrão dos existentes!

## 🧪 Testar Localmente

```bash
pip install -r requirements.txt
playwright install chromium
cp .env.example .env
# Edite o .env com suas credenciais
python main.py
```

## 📊 Arquitetura

```
sports-notifier/
├── src/
│   ├── scrapers/          # Scrapers por esporte
│   │   ├── futebol_scraper.py
│   │   ├── nba_scraper.py
│   │   └── nfl_scraper.py
│   ├── notifiers/         # Canais de notificação
│   │   └── whatsapp_notifier.py
│   └── core/              # Lógica principal
│       ├── models.py
│       └── aggregator.py
├── .github/workflows/     # GitHub Actions
│   └── notify.yml
└── main.py               # Entry point
```

## 🚀 Próximas Features

- [ ] Notícias esportivas do dia
- [ ] Resultados em tempo real
- [ ] Estatísticas dos times
- [ ] Dashboard web
- [ ] Suporte a mais esportes (MLB, NHL, MMA, Fórmula 1)

Cada feature pode ser um bot diferente usando a mesma base!

## 📝 Licença

MIT - Use como quiser!

## 🤝 Contribuindo

PRs são bem-vindos! Especialmente:
- Novos scrapers de esportes
- Melhorias na análise de importância
- Novos canais de notificação
- Correções de bugs

---

**Feito com ⚽ para nunca perder um jogaço!**
