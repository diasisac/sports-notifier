# ✅ Checklist de Setup

Use este checklist para garantir que tudo está configurado corretamente.

## 📋 Pré-requisitos

- [ ] Python 3.11+ instalado
- [ ] Git instalado
- [ ] Conta no GitHub
- [ ] WhatsApp ou Telegram instalado

---

## 🔧 Setup Local (Opcional - para testar)

### Instalar Dependências

- [ ] Clone/fork o repositório
- [ ] Execute `./setup.sh` (Linux/Mac) ou `setup.bat` (Windows)
  - OU manualmente:
    - [ ] `pip install -r requirements.txt`
    - [ ] `playwright install chromium`

### Configurar Credenciais

- [ ] Copie `.env.example` para `.env`
- [ ] Configure WhatsApp:
  - [ ] Adicione `+34 644 44 32 69` nos contatos
  - [ ] Envie: `I allow callmebot to send me messages`
  - [ ] Receba sua API Key
  - [ ] Adicione no `.env`: `WHATSAPP_PHONE` e `WHATSAPP_API_KEY`
- [ ] OU configure Telegram:
  - [ ] Fale com @BotFather
  - [ ] Crie bot com `/newbot`
  - [ ] Pegue token e chat_id
  - [ ] Adicione no `.env`

### Testar Localmente

- [ ] Execute: `python validate.py` (valida setup)
- [ ] Execute: `python test_local.py` (testa scrapers sem enviar)
- [ ] Execute: `python main.py` (envia de verdade!)
- [ ] ✅ Recebeu a mensagem no WhatsApp/Telegram?

---

## 🚀 Setup GitHub Actions (Automação)

### Preparar Repositório

- [ ] Faça fork OU crie novo repositório
- [ ] Clone localmente (se ainda não fez)
- [ ] Adicione todos os arquivos do projeto
- [ ] Commit: `git add . && git commit -m "Initial commit"`
- [ ] Push: `git push origin main`

### Configurar Secrets

No GitHub, vá em **Settings** → **Secrets and variables** → **Actions**:

- [ ] Adicione `WHATSAPP_PHONE` (ex: 5511999999999)
- [ ] Adicione `WHATSAPP_API_KEY` (sua chave do CallMeBot)
- [ ] OU adicione `TELEGRAM_BOT_TOKEN` e `TELEGRAM_CHAT_ID`

### Ativar GitHub Actions

- [ ] Vá em **Actions** no repositório
- [ ] Se aparecer botão "I understand...", clique nele
- [ ] Veja se o workflow "Sports Notifier" aparece

### Testar Workflow

- [ ] Clique em "Sports Notifier"
- [ ] Clique "Run workflow" → "Run workflow"
- [ ] Aguarde executar (~1-2 minutos)
- [ ] ✅ Workflow passou (verde)?
- [ ] ✅ Recebeu mensagem no WhatsApp/Telegram?

### Verificar Logs (se falhou)

- [ ] Clique na execução com erro
- [ ] Veja os logs de cada step
- [ ] Identifique o erro:
  - Secrets errados? → Configure de novo
  - Sem jogos hoje? → Normal, tente outro dia
  - Scraper falhou? → Pode ser mudança no site

---

## 🎨 Customização (Opcional)

### Horários

Edite `.github/workflows/notify.yml`:

- [ ] Ajuste os `cron` para seus horários preferidos
- [ ] Lembre-se: GitHub usa UTC (Brasil = UTC -3h)
- [ ] Commit e push

### Nota Mínima

No workflow:

- [ ] Mude `MIN_GAME_RATING` (5.0 = todos, 9.0 = só decisões)
- [ ] Commit e push

### Adicionar Mais Esportes

- [ ] Crie novo scraper em `src/scrapers/`
- [ ] Adicione no `src/core/aggregator.py`
- [ ] Teste e commit

---

## 🐛 Troubleshooting

### "Não recebi mensagem"

- [ ] Enviou a mensagem de autorização pro CallMeBot?
- [ ] Número está correto? (com código do país, sem +)
- [ ] API Key correta?
- [ ] Esperou 2-3 minutos? (pode ter delay)
- [ ] Tente reenviar a autorização

### "Workflow falhou"

- [ ] Veja os logs no GitHub Actions
- [ ] Secrets configurados corretamente?
- [ ] Python e dependências OK? (deveria estar no CI)
- [ ] Sites mudaram? (abra uma issue)

### "Recebo mensagem vazia"

- [ ] Pode não ter jogos importantes hoje
- [ ] Reduza `MIN_GAME_RATING` para 4.0 ou 5.0
- [ ] Veja logs: podem ter erros nos scrapers

### "Muitas mensagens"

- [ ] Aumente `MIN_GAME_RATING` para 8.0 ou 9.0
- [ ] Reduza quantidade de horários no cron
- [ ] Filtre por esportes específicos (customize o código)

---

## 🎯 Checklist Final

Antes de considerar "pronto":

- [ ] ✅ Projeto instalado e funcionando localmente
- [ ] ✅ Recebeu mensagem de teste local
- [ ] ✅ GitHub Actions configurado
- [ ] ✅ Secrets adicionados corretamente
- [ ] ✅ Workflow rodou com sucesso
- [ ] ✅ Recebeu mensagem automática do GitHub
- [ ] ✅ Horários ajustados para sua preferência
- [ ] ✅ Nota mínima ajustada

---

## 🎉 Pronto!

Agora você vai receber automaticamente os melhores jogos do dia!

**Próximos passos:**
- ⭐ Dê uma star no repositório
- 🔄 Compartilhe com amigos
- 🚀 Expanda com novas features (veja EXPAND.md)
- 🐛 Encontrou bug? Abra uma issue
- 💡 Teve ideia? Abra uma PR!

---

**📅 Data do último check:** ___________

**✅ Status:** [ ] Funcionando perfeitamente!
