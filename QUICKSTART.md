# ⚡ Quickstart - 5 minutos para começar

## 🎯 Objetivo

Receber notificações automáticas dos melhores jogos do dia no WhatsApp gratuitamente.

## 📱 Passo 1: Configure o WhatsApp (2 min)

1. **Salve o contato:**
   - Número: `+34 644 44 32 69`
   - Nome: `CallMeBot`

2. **Envie a mensagem de autorização:**
   - Abra o WhatsApp
   - Envie para o contato salvo: `I allow callmebot to send me messages`

3. **Receba sua API Key:**
   - Você receberá uma mensagem tipo: `Your API key is: 123456`
   - **GUARDE ESSE NÚMERO!**

## 🔧 Passo 2: Configure o GitHub (3 min)

### 2.1. Fork/Clone este repositório

```bash
# Ou faça fork pelo GitHub
git clone https://github.com/seu-usuario/sports-notifier
cd sports-notifier
```

### 2.2. Adicione os Secrets

No GitHub:

1. Vá em **Settings** → **Secrets and variables** → **Actions**
2. Clique **New repository secret**
3. Adicione:

```
Nome: WHATSAPP_PHONE
Valor: 5511999999999  (seu número com código do país, sem espaços ou +)

Nome: WHATSAPP_API_KEY
Valor: 123456  (a API key que você recebeu)
```

## 🚀 Passo 3: Ative o GitHub Actions

1. Vá na aba **Actions** do repositório
2. Se aparecer um botão verde "I understand my workflows", clique nele
3. Pronto! O bot já está ativo!

## ✅ Testando

### Testar agora (não esperar o cron):

1. Vá em **Actions**
2. Clique em **Sports Notifier** (workflow)
3. Clique em **Run workflow** → **Run workflow**
4. Aguarde ~1 minuto
5. Verifique seu WhatsApp! 📱

## 📅 Horários Automáticos

Por padrão, você receberá notificações:
- **8h da manhã** - Resumo do dia
- **12h** - Atualização
- **18h** - Lembretes da noite

### Mudar horários:

Edite `.github/workflows/notify.yml`:

```yaml
schedule:
  # Formato cron: minuto hora dia mês dia_semana
  # Horário em UTC (Brasil = UTC -3)
  
  - cron: '0 11 * * *'  # 8h BR
  - cron: '0 15 * * *'  # 12h BR
  - cron: '0 21 * * *'  # 18h BR
```

**Exemplos:**
- `0 10 * * *` = 7h BR
- `0 22 * * *` = 19h BR  
- `0 11 * * 0,6` = 8h BR só sábado/domingo
- `0 21 * * 1-5` = 18h BR só dias úteis

## 🎚️ Customizar

### Nota mínima (quantos jogos receber):

No workflow, mude `MIN_GAME_RATING`:

```yaml
env:
  MIN_GAME_RATING: 7.0  # Apenas nota 7+
```

- `5.0` = Muitos jogos (todos com alguma importância)
- `7.0` = Jogos bons
- `8.0` = Apenas jogaços
- `9.0` = Raríssimos, só decisões

## 🐛 Problemas?

### "Não recebi mensagem"

1. ✅ Enviou a mensagem de autorização corretamente?
2. ✅ Número está com código do país? (55 para BR)
3. ✅ API Key correta nos secrets?
4. ✅ Esperou 1-2 minutos? (CallMeBot pode ter delay)

### "Erro no GitHub Actions"

1. Veja os logs em **Actions** → clique na execução → veja o erro
2. Pode ser que não tenha jogos importantes hoje
3. Sites mudaram estrutura (abra uma issue!)

### "Recebo mensagens vazias"

- Normal em alguns dias sem jogos importantes
- Reduza `MIN_GAME_RATING` para 5.0 ou 4.0

## 🔄 Alternativa: Telegram

Se WhatsApp não funcionar, use Telegram (mais estável):

1. Fale com [@BotFather](https://t.me/botfather)
2. Digite `/newbot` e siga instruções
3. Guarde o **token**
4. Envie uma mensagem para seu bot
5. Acesse: `https://api.telegram.org/bot<TOKEN>/getUpdates`
6. Pegue o `chat_id`

Adicione os secrets:
```
TELEGRAM_BOT_TOKEN = seu_token
TELEGRAM_CHAT_ID = seu_chat_id
```

## 🎉 Pronto!

Agora você vai receber os melhores jogos automaticamente!

---

**📚 Mais detalhes:** Veja [SETUP.md](SETUP.md)

**🐛 Bug?** Abra uma issue

**⭐ Gostou?** Dê uma star no repo!
