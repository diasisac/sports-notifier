@echo off
REM Setup para Windows

echo ⚽🏀🏈 Sports Notifier - Setup (Windows)
echo ==============================
echo.

REM Verifica Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado!
    echo    Instale Python 3.11+ primeiro: https://python.org
    pause
    exit /b 1
)

echo ✅ Python encontrado
python --version

REM Cria ambiente virtual
echo.
echo 📦 Criando ambiente virtual...
python -m venv venv

REM Ativa ambiente virtual
call venv\Scripts\activate.bat

REM Instala dependências
echo.
echo 📥 Instalando dependências...
pip install --upgrade pip
pip install -r requirements.txt

REM Instala Playwright browsers
echo.
echo 🌐 Instalando navegadores do Playwright...
playwright install chromium

REM Cria .env se não existir
if not exist .env (
    echo.
    echo 📝 Criando arquivo .env...
    copy .env.example .env
    echo ⚠️  IMPORTANTE: Edite o arquivo .env com suas credenciais!
)

echo.
echo ==============================
echo ✅ Setup concluído!
echo.
echo 📋 Próximos passos:
echo.
echo 1. Configure o CallMeBot no WhatsApp:
echo    - Adicione +34 644 44 32 69 nos contatos
echo    - Envie: 'I allow callmebot to send me messages'
echo    - Guarde a API Key
echo.
echo 2. Edite o arquivo .env com suas credenciais
echo.
echo 3. Teste localmente:
echo    venv\Scripts\activate
echo    python test_local.py
echo.
echo 4. Se funcionou, rode o real:
echo    python main.py
echo.
echo 5. Configure no GitHub:
echo    - Faça push do código
echo    - Adicione os Secrets
echo    - Veja SETUP.md para detalhes
echo.
echo ==============================
pause
