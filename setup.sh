#!/bin/bash

# Script de setup para Sports Notifier

echo "⚽🏀🏈 Sports Notifier - Setup"
echo "=============================="
echo ""

# Verifica Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado!"
    echo "   Instale Python 3.11+ primeiro"
    exit 1
fi

echo "✅ Python encontrado: $(python3 --version)"

# Cria ambiente virtual
echo ""
echo "📦 Criando ambiente virtual..."
python3 -m venv venv

# Ativa ambiente virtual
source venv/bin/activate

# Instala dependências
echo ""
echo "📥 Instalando dependências..."
pip install --upgrade pip
pip install -r requirements.txt

# Instala Playwright browsers
echo ""
echo "🌐 Instalando navegadores do Playwright..."
playwright install chromium
playwright install-deps chromium

# Cria .env se não existir
if [ ! -f .env ]; then
    echo ""
    echo "📝 Criando arquivo .env..."
    cp .env.example .env
    echo "⚠️  IMPORTANTE: Edite o arquivo .env com suas credenciais!"
fi

echo ""
echo "=============================="
echo "✅ Setup concluído!"
echo ""
echo "📋 Próximos passos:"
echo ""
echo "1. Configure o CallMeBot no WhatsApp:"
echo "   - Adicione +34 644 44 32 69 nos contatos"
echo "   - Envie: 'I allow callmebot to send me messages'"
echo "   - Guarde a API Key"
echo ""
echo "2. Edite o arquivo .env com suas credenciais"
echo ""
echo "3. Teste localmente:"
echo "   source venv/bin/activate"
echo "   python test_local.py"
echo ""
echo "4. Se funcionou, rode o real:"
echo "   python main.py"
echo ""
echo "5. Configure no GitHub:"
echo "   - Faça push do código"
echo "   - Adicione os Secrets"
echo "   - Veja SETUP.md para detalhes"
echo ""
echo "=============================="
