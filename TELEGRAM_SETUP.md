# 🤖 Setup Telegram - 3 Minutos

## Passo 1: Criar o Bot (1 minuto)

1. Abra o Telegram
2. Busque por: **@BotFather** (é o bot oficial do Telegram)
3. Clique em **Iniciar** ou envie `/start`
4. Envie o comando: `/newbot`
5. BotFather vai perguntar:
   - **Nome do bot:** `Sports Notifier` (pode ser qualquer nome)
   - **Username do bot:** `sports_notifier_bot` (precisa terminar com `_bot`)

6. ✅ **Pronto!** Você receberá uma mensagem tipo:

```
Done! Congratulations on your new bot.
You will find it at t.me/sports_notifier_bot

Use this token to access the HTTP API:
1234567890:ABCdefGHIjklMNOpqrsTUVwxyz

For a description of the Bot API, see this page: https://core.telegram.org/bots/api
```

7. **COPIE E GUARDE O TOKEN!** (é a linha com números e letras)

---

## Passo 2: Obter seu Chat ID (1 minuto)

### Método 1 - Usando outro bot (Mais Fácil):

1. No Telegram, busque: **@userinfobot**
2. Clique em **Iniciar**
3. Ele mostrará seu ID imediatamente

```
Id: 123456789
First name: Seu Nome
...
```

4. **COPIE SEU ID!**

### Método 2 - Manualmente:

1. Envie uma mensagem qualquer para SEU bot (aquele que você criou)
   - Busque por `@sports_notifier_bot` (ou o nome que você deu)
   - Envie: "Oi"

2. Abra esta URL no navegador (substitua SEU_TOKEN):
```
https://api.telegram.org/botSEU_TOKEN/getUpdates
```

3. Você verá algo tipo:
```json
{
  "ok": true,
  "result": [{
    "message": {
      "chat": {
        "id": 123456789,
        ...
      }
    }
  }]
}
```

4. **COPIE o número do "id"** (dentro de "chat")

---

## Passo 3: Configurar no Projeto (30 segundos)

### Localmente:

Edite o arquivo `.env`:

```bash
# Telegram
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789

# Configurações
MIN_GAME_RATING=6.0
TIMEZONE=America/Sao_Paulo
```

### No GitHub:

1. Vá em **Settings** → **Secrets and variables** → **Actions**
2. Clique **New repository secret**
3. Adicione:

```
Nome: TELEGRAM_BOT_TOKEN
Valor: 1234567890:ABCdefGHIjklMNOpqrsTUVwxyz

Nome: TELEGRAM_CHAT_ID
Valor: 123456789
```

---

## Passo 4: Testar! (30 segundos)

### Teste local:

```bash
python main.py
```

### Teste no GitHub:

1. Vá em **Actions**
2. Selecione **Sports Notifier**
3. Clique **Run workflow**
4. Aguarde ~1 minuto
5. ✅ **Recebeu a mensagem no Telegram?**

---

## 🎉 Pronto!

Agora você vai receber as notificações automaticamente no Telegram!

**Horários padrão:**
- 8h da manhã
- 12h
- 18h

(Horário de Brasília)

---

## 💡 Dicas

### Personalizar o bot:

Fale com @BotFather:
- `/setdescription` - Adicionar descrição
- `/setabouttext` - Texto "Sobre"
- `/setuserpic` - Foto do bot
- `/setcommands` - Comandos customizados

### Comandos úteis:

Você pode implementar comandos no bot depois:
- `/hoje` - Ver jogos de hoje
- `/amanha` - Ver jogos de amanhã
- `/config` - Configurar preferências

### Silenciar notificações:

No Telegram, clique no nome do bot → ⋮ → **Silenciar**
Você ainda recebe as mensagens, mas sem notificação sonora.

### Receber em um grupo:

1. Crie um grupo no Telegram
2. Adicione seu bot ao grupo
3. Use @userinfobot no grupo para pegar o Chat ID do grupo
4. Use esse Chat ID em vez do seu pessoal

---

## 🔧 Troubleshooting

### "Unauthorized" ou "Bot was blocked"

- Envie uma mensagem para o bot primeiro
- Verifique se o token está correto

### "Chat not found"

- Verifique se o Chat ID está correto
- Certifique-se de ter enviado uma mensagem para o bot primeiro

### "Não recebo mensagens"

- Token correto?
- Chat ID correto?
- Enviou `/start` para o bot?
- Veja os logs no terminal/GitHub Actions

---

## 🚀 Pronto para usar!

**Vantagens do Telegram:**
- ✅ 100% gratuito
- ✅ Sem limites
- ✅ Instantâneo
- ✅ Formatação rica
- ✅ Pode enviar imagens, botões, etc
- ✅ API oficial e estável
- ✅ Funciona sempre

**Próximos passos:**
1. Configure os secrets/env
2. Execute `python main.py`
3. Relaxe e receba os jogaços! ⚽🏀🏈
