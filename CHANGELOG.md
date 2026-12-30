# Changelog

Todas as mudanças notáveis neste projeto serão documentadas aqui.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/),
e este projeto adere ao [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [1.0.0] - 2024-01-15

### 🎉 Lançamento Inicial

#### ✨ Adicionado

- Sistema completo de scraping para 3 esportes:
  - ⚽ Futebol (Brasileiro e Internacional)
  - 🏀 NBA
  - 🏈 NFL
- Classificação automática de jogos (nota 0-10)
- Análise de contexto e importância
- Notificações via WhatsApp (CallMeBot)
- Notificações via Telegram (alternativa)
- GitHub Actions para automação
- Suporte a múltiplos horários de notificação
- Configuração via variáveis de ambiente
- Scripts de setup para Linux/Windows
- Documentação completa:
  - README.md
  - QUICKSTART.md
  - SETUP.md
  - EXPAND.md
  - CHECKLIST.md
  - CONTRIBUTING.md

#### 🛠️ Técnico

- Arquitetura modular e extensível
- Base scraper abstrata para novos esportes
- Sistema de modelos de dados (dataclasses)
- Agregador de múltiplas fontes
- Suporte a múltiplos notificadores
- Tratamento de timezones (pytz)
- Scraping com Playwright (headless)
- Parse HTML com BeautifulSoup4

---

## [Unreleased] - Próximas Features

### 🚀 Planejado

- [ ] Testes automatizados (pytest)
- [ ] Scraper de Fórmula 1
- [ ] Scraper de MMA/UFC
- [ ] Dashboard web com GitHub Pages
- [ ] Histórico de jogos em SQLite
- [ ] Filtro por times favoritos
- [ ] Lembretes 30min antes do jogo
- [ ] Integração com Discord
- [ ] Notificações via email
- [ ] Live scores durante jogos
- [ ] Estatísticas mensais
- [ ] Multi-idioma (EN, ES)
- [ ] Links de streaming legal

### 🤔 Em Consideração

- [ ] Machine Learning para melhorar análise
- [ ] API REST própria
- [ ] Mobile app (React Native)
- [ ] Integração com Google Calendar
- [ ] Sistema de comentários/avaliações
- [ ] Odds de apostas (apenas informativo)
- [ ] Comparação de odds
- [ ] Chat/comunidade de usuários

---

## Como Contribuir

Veja [CONTRIBUTING.md](CONTRIBUTING.md) para detalhes sobre como contribuir.

## Versionamento

- **Major** (X.0.0): Mudanças incompatíveis com versões anteriores
- **Minor** (0.X.0): Novas funcionalidades compatíveis
- **Patch** (0.0.X): Correções de bugs

## Links

- [Repositório](https://github.com/seu-usuario/sports-notifier)
- [Issues](https://github.com/seu-usuario/sports-notifier/issues)
- [Releases](https://github.com/seu-usuario/sports-notifier/releases)
