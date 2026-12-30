# 🚀 Setup Sports Notifier

## 1️⃣ Configurar WhatsApp (CallMeBot - 100% Gratuito)

### Passo a passo:

1. **Adicione o número nos contatos:**
   - Número: `+34 644 44 32 69`
   - Nome: `CallMeBot`

2. **Envie uma mensagem:**
   - Abra o WhatsApp
   - Envie para o número salvo: `I allow callmebot to send me messages`
   - Aguarde receber sua **API Key**

3. **Guarde sua API Key:**
   - Você receberá algo como: `Your API key is: 123456`
   - Guarde esse número!

## 2️⃣ Configurar GitHub Secrets

No seu repositório do GitHub:

1. Vá em **Settings** → **Secrets and variables** → **Actions**
2. Clique em **New repository secret**
3. Adicione os seguintes secrets:

```
WHATSAPP_PHONE = seu_numero_com_ddd (ex: 5511999999999)
WHATSAPP_API_KEY = sua_api_key_do_callmebot
```

### Opcional: Telegram (mais estável)

Se preferir usar Telegram ao invés de WhatsApp:

1. Fale com [@BotFather](https://t.me/botfather)
2. Digite `/newbot` e siga instruções
3. Guarde o **token** do bot
4. Envie uma mensagem qualquer para seu bot
5. Acesse: `https://api.telegram.org/bot<SEU_TOKEN>/getUpdates`
6. Pegue o `chat_id` no JSON

Adicione os secrets:
```
TELEGRAM_BOT_TOKEN = seu_token_do_botfather
TELEGRAM_CHAT_ID = seu_chat_id
```

## 3️⃣ Personalizar Horários

Edite `.github/workflows/notify.yml`:

```yaml
schedule:
  # Formato: minuto hora dia mês dia-da-semana (UTC)
  # Brasil = UTC -3h
  
  - cron: '0 11 * * *'  # 8h BR (11h UTC)
  - cron: '0 15 * * *'  # 12h BR (15h UTC)
  - cron: '0 21 * * *'  # 18h BR (21h UTC)
```

**Exemplos:**
- `0 10 * * *` = 7h da manhã BR
- `0 14 * * *` = 11h da manhã BR
- `0 22 * * *` = 19h BR
- `0 11 * * 0,6` = 8h BR apenas sábado e domingo
- `0 21 * * 1-5` = 18h BR apenas dias úteis

## 4️⃣ Ajustar Nota Mínima

No arquivo `.github/workflows/notify.yml`, altere:

```yaml
env:
  MIN_GAME_RATING: 6.0  # Mude para 7.0, 8.0 etc
```

Ou crie um secret `MIN_GAME_RATING` no GitHub.

## 5️⃣ Testar Localmente

```bash
# Clone o repo
git clone <seu-repo>
cd sports-notifier

# Instale dependências
pip install -r requirements.txt
playwright install chromium

# Configure .env
cp .env.example .env
# Edite o .env com suas credenciais

# Execute
python main.py
```

## 6️⃣ Testar no GitHub

1. Vá em **Actions** no seu repositório
2. Selecione **Sports Notifier**
3. Clique em **Run workflow**
4. Aguarde a execução
5. Verifique seu WhatsApp/Telegram!

## 🔧 Troubleshooting

### Não recebo mensagens no WhatsApp

1. Confirme que enviou a mensagem de autorização corretamente
2. Verifique se o número está com código do país (55 para Brasil)
3. API Key correta nos secrets?
4. Tente reenviar a mensagem de autorização para o CallMeBot

### Erro nos scrapers

- Sites podem ter mudado estrutura HTML
- Verifique os logs no GitHub Actions
- Aguarde alguns minutos e tente novamente

### Telegram não funciona

1. Verifique se enviou mensagem para o bot primeiro
2. Token correto?
3. Chat ID correto? (use /getUpdates)

## 📝 Limites

### CallMeBot (WhatsApp):
- Gratuito ✅
- ~1500 caracteres por mensagem
- Pode ter delay de alguns minutos
- Sem limite diário oficial

### Telegram:
- Gratuito ✅
- Até 4096 caracteres
- Instantâneo
- Sem limites para uso pessoal

## 🎯 Próximos Passos

Expandir para:
- ✅ Notícias esportivas
- ✅ Resultados em tempo real  
- ✅ Estatísticas dos times
- ✅ Múltiplos idiomas
- ✅ Dashboard web

Cada feature pode ser um bot/workflow separado!
