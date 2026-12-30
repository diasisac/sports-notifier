#!/usr/bin/env python3
"""
Script de validação - verifica se tudo está configurado corretamente
"""
import os
import sys
from pathlib import Path


def check_mark(condition: bool, message: str):
    """Print check mark ou X"""
    symbol = "✅" if condition else "❌"
    print(f"{symbol} {message}")
    return condition


def validate_structure():
    """Valida estrutura de arquivos"""
    print("\n📁 Validando estrutura de arquivos...")
    print("-" * 50)
    
    required_files = [
        "main.py",
        "requirements.txt",
        ".env.example",
        "src/__init__.py",
        "src/core/models.py",
        "src/core/aggregator.py",
        "src/scrapers/base_scraper.py",
        "src/scrapers/futebol_scraper.py",
        "src/scrapers/nba_scraper.py",
        "src/scrapers/nfl_scraper.py",
        "src/notifiers/whatsapp_notifier.py",
        ".github/workflows/notify.yml",
    ]
    
    all_ok = True
    for file in required_files:
        exists = Path(file).exists()
        all_ok &= check_mark(exists, f"{file}")
    
    return all_ok


def validate_env():
    """Valida variáveis de ambiente"""
    print("\n🔐 Validando configurações (arquivo .env)...")
    print("-" * 50)
    
    if not Path(".env").exists():
        print("⚠️  Arquivo .env não encontrado")
        print("   Copie .env.example para .env e configure!")
        return False
    
    # Carrega .env
    from dotenv import load_dotenv
    load_dotenv()
    
    whatsapp_phone = os.getenv('WHATSAPP_PHONE')
    whatsapp_key = os.getenv('WHATSAPP_API_KEY')
    telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
    telegram_chat = os.getenv('TELEGRAM_CHAT_ID')
    
    has_whatsapp = whatsapp_phone and whatsapp_key
    has_telegram = telegram_token and telegram_chat
    
    check_mark(has_whatsapp, "WhatsApp configurado")
    check_mark(has_telegram, "Telegram configurado (opcional)")
    
    if not has_whatsapp and not has_telegram:
        print("\n❌ Configure ao menos WhatsApp OU Telegram!")
        return False
    
    return True


def validate_dependencies():
    """Valida dependências Python"""
    print("\n📦 Validando dependências Python...")
    print("-" * 50)
    
    required_packages = {
        'playwright': 'Playwright',
        'bs4': 'BeautifulSoup4',
        'requests': 'Requests',
        'dotenv': 'python-dotenv',
        'pytz': 'pytz',
    }
    
    all_ok = True
    for package, name in required_packages.items():
        try:
            __import__(package)
            check_mark(True, f"{name} instalado")
        except ImportError:
            check_mark(False, f"{name} NÃO instalado")
            all_ok = False
    
    return all_ok


def validate_playwright():
    """Valida instalação do Playwright"""
    print("\n🌐 Validando Playwright browsers...")
    print("-" * 50)
    
    try:
        from playwright.sync_api import sync_playwright
        
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
                browser.close()
                check_mark(True, "Chromium instalado e funcionando")
                return True
            except Exception as e:
                check_mark(False, f"Chromium não funciona: {e}")
                print("   Execute: playwright install chromium")
                return False
    except Exception as e:
        check_mark(False, f"Playwright não configurado: {e}")
        return False


def test_scraper_import():
    """Testa se scrapers podem ser importados"""
    print("\n🔍 Testando importação dos scrapers...")
    print("-" * 50)
    
    scrapers = [
        ('src.scrapers.futebol_scraper', 'FutebolScraper'),
        ('src.scrapers.nba_scraper', 'NBAScraper'),
        ('src.scrapers.nfl_scraper', 'NFLScraper'),
    ]
    
    all_ok = True
    for module, class_name in scrapers:
        try:
            mod = __import__(module, fromlist=[class_name])
            getattr(mod, class_name)
            check_mark(True, f"{class_name} OK")
        except Exception as e:
            check_mark(False, f"{class_name} erro: {e}")
            all_ok = False
    
    return all_ok


def test_notifier_import():
    """Testa se notifiers podem ser importados"""
    print("\n📱 Testando importação dos notifiers...")
    print("-" * 50)
    
    try:
        from src.notifiers.whatsapp_notifier import WhatsAppNotifier, TelegramNotifier
        check_mark(True, "WhatsAppNotifier OK")
        check_mark(True, "TelegramNotifier OK")
        return True
    except Exception as e:
        check_mark(False, f"Erro: {e}")
        return False


def main():
    """Executa todas as validações"""
    print("=" * 50)
    print("🔍 VALIDAÇÃO DO SPORTS NOTIFIER")
    print("=" * 50)
    
    results = []
    
    # Estrutura
    results.append(("Estrutura", validate_structure()))
    
    # Dependências
    results.append(("Dependências", validate_dependencies()))
    
    # Playwright
    results.append(("Playwright", validate_playwright()))
    
    # Imports
    results.append(("Scrapers", test_scraper_import()))
    results.append(("Notifiers", test_notifier_import()))
    
    # Configuração (.env é opcional para validação)
    env_ok = validate_env()
    if not env_ok:
        print("\n⚠️  Configure o .env para testar localmente")
        print("   Para GitHub Actions, configure os Secrets")
    
    # Resumo
    print("\n" + "=" * 50)
    print("📊 RESUMO")
    print("=" * 50)
    
    all_ok = all(ok for _, ok in results)
    
    for name, ok in results:
        status = "✅ OK" if ok else "❌ FALHOU"
        print(f"{status:12} - {name}")
    
    print("=" * 50)
    
    if all_ok:
        print("\n🎉 Tudo certo! Pronto para usar!")
        print("\n📝 Próximos passos:")
        print("   1. Configure o .env (se ainda não fez)")
        print("   2. Teste localmente: python test_local.py")
        print("   3. Teste de verdade: python main.py")
        print("   4. Configure GitHub Secrets e faça push!")
        return 0
    else:
        print("\n❌ Corrija os erros acima antes de continuar")
        print("\n💡 Dica: Execute setup.sh ou setup.bat para instalar tudo")
        return 1


if __name__ == '__main__':
    sys.exit(main())
