# ✅ VERSÃO FINAL - Sports Notifier

## 🎯 Arquitetura Final

```
1. ESPN Brasil Scraper (espn_scraper.py)
   ↓ Busca jogos de ESPN.com.br/nba/resultados e /nfl/resultados
   
2. Conversão Timezone (America/Sao_Paulo)
   ↓ Horários já em Brasília
   
3. Filtros
   ↓ Apenas hoje + não terminados
   
4. GameScorer (game_scorer.py)
   ↓ Calcula nota NO CÓDIGO (objetivo)
   
5. Filtro ≥6.0
   ↓ Apenas jogos que valem a pena
   
6. Ordenação
   ↓ Maior nota → menor
   
7. Tavily (context_enricher.py)
   ↓ Enriquece APENAS contexto
   
8. Telegram
   ↓ Envia ao usuário
```

## 🚀 Como Usar

```bash
# 1. Configure .env
TELEGRAM_BOT_TOKEN=seu_token
TELEGRAM_CHAT_ID=seu_chat_id
TAVILY_API_KEY=sua_chave_tavily
MIN_GAME_RATING=6.0

# 2. Instale dependências
pip install -r requirements.txt

# 3. Execute
python main_scraper.py
```

## ✅ O Que Foi Implementado

1. ✅ **Scraper ESPN Brasil** - Rápido e preciso
2. ✅ **Horários convertidos** - America/Sao_Paulo
3. ✅ **Filtro de data/status** - Apenas hoje + não terminados
4. ✅ **Nota no código** - GameScorer com fórmulas objetivas
5. ✅ **Avaliação de AMBOS times** - Notas consideram os dois
6. ✅ **Ordenação** - Melhor → menor
7. ✅ **Tavily para contexto** - IA apenas descreve
8. ✅ **Validação completa** - Datas e horários verificados

## 📊 Fórmulas de Nota

### NBA
```
Base: 5.0
+ Qualidade (máx +3.0): win% dos times
+ Equilíbrio (máx +1.5): diferença pequena
+ Rivalidade: +1.5
+ Período (máx +1.0): playoffs = +1.0
- Penalidade: time <35% = -1.5
```

### NFL
```
Base: 5.0
+ Qualidade (máx +3.0): win% dos times
+ Equilíbrio (máx +1.5): diferença pequena
+ Rivalidade: +2.0 (NFL tem rivalidades fortes)
+ Período (máx +2.0): playoffs = +2.0
- Penalidade: time <30% = -2.0
```

## 🔧 Arquivos Principais

- `main_scraper.py` - Orquestrador principal
- `src/core/espn_scraper.py` - Scraper ESPN Brasil
- `src/core/game_scorer.py` - Cálculo de notas
- `src/core/context_enricher.py` - Tavily para contexto
- `src/notifiers/telegram_notifier.py` - Envio Telegram

## ✅ Pronto!

**Execute:** `python main_scraper.py`
