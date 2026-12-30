#!/bin/bash

echo "🏆 Sports Notifier - Setup e Teste Local"
echo "========================================="
echo ""

# Instala dependências do sistema
echo "📦 Instalando python3-venv..."
sudo apt update
sudo apt install -y python3-venv python3-pip

# Cria ambiente virtual
echo ""
echo "🔧 Criando ambiente virtual..."
python3 -m venv venv

# Ativa ambiente virtual
echo "✅ Ativando ambiente virtual..."
source venv/bin/activate

# Instala dependências Python
echo ""
echo "📥 Instalando dependências Python..."
pip install --upgrade pip
pip install -r requirements.txt

# Instala Playwright browsers
echo ""
echo "🌐 Instalando navegadores do Playwright..."
playwright install chromium
playwright install-deps chromium

# Testa
echo ""
echo "========================================="
echo "🧪 TESTANDO O BOT AGORA!"
echo "========================================="
echo ""

python3 main.py

echo ""
echo "========================================="
echo "✅ Teste concluído!"
echo ""
echo "📱 Você recebeu a mensagem no Telegram?"
echo ""
echo "Se sim: Tudo funcionando! 🎉"
echo "Se não: Verifique os logs acima para erros"
echo "========================================="
