#!/usr/bin/env python3
"""
Debug dos scrapers - mostra o que está acontecendo
"""
from playwright.sync_api import sync_playwright
import time

def test_futebol():
    print("\n⚽ TESTANDO SCRAPER DE FUTEBOL")
    print("=" * 50)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # headless=False para ver o navegador
        page = browser.new_page()
        
        print("📡 Acessando GE.com...")
        page.goto('https://ge.globo.com/futebol/agenda/', wait_until='domcontentloaded')
        
        print("⏳ Aguardando 3 segundos...")
        time.sleep(3)
        
        # Tira screenshot
        page.screenshot(path='debug_ge.png')
        print("📸 Screenshot salvo: debug_ge.png")
        
        # Mostra o HTML
        html = page.content()
        print(f"\n📄 Tamanho do HTML: {len(html)} caracteres")
        
        # Busca elementos
        jogos = page.query_selector_all('.jogo-ao-vivo, .jogo-agendado')
        print(f"🎯 Elementos encontrados: {len(jogos)}")
        
        if len(jogos) == 0:
            print("\n⚠️  Nenhum jogo encontrado!")
            print("Vou tentar outros seletores...")
            
            # Tenta outros seletores
            alt1 = page.query_selector_all('[class*="jogo"]')
            print(f"   Tentativa 1 (*jogo*): {len(alt1)} elementos")
            
            alt2 = page.query_selector_all('[class*="partida"]')
            print(f"   Tentativa 2 (*partida*): {len(alt2)} elementos")
            
            alt3 = page.query_selector_all('article')
            print(f"   Tentativa 3 (article): {len(alt3)} elementos")
        
        browser.close()

def test_nba():
    print("\n🏀 TESTANDO SCRAPER DE NBA")
    print("=" * 50)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        print("📡 Acessando ESPN NBA...")
        page.goto('https://www.espn.com.br/nba/agenda', wait_until='domcontentloaded')
        
        print("⏳ Aguardando 3 segundos...")
        time.sleep(3)
        
        page.screenshot(path='debug_nba.png')
        print("📸 Screenshot salvo: debug_nba.png")
        
        html = page.content()
        print(f"\n📄 Tamanho do HTML: {len(html)} caracteres")
        
        jogos = page.query_selector_all('.Table__TR')
        print(f"🎯 Elementos encontrados: {len(jogos)}")
        
        if len(jogos) == 0:
            print("\n⚠️  Nenhum jogo encontrado!")
            alt1 = page.query_selector_all('tr')
            print(f"   Tentativa 1 (tr): {len(alt1)} elementos")
        
        browser.close()

if __name__ == '__main__':
    print("🔍 DEBUG DOS SCRAPERS")
    print("=" * 50)
    print("\nEste script vai:")
    print("1. Abrir o navegador (você vai ver)")
    print("2. Acessar os sites")
    print("3. Tirar screenshots")
    print("4. Mostrar o que encontrou")
    print("\n" + "=" * 50)
    
    try:
        test_futebol()
        test_nba()
        
        print("\n" + "=" * 50)
        print("✅ Debug concluído!")
        print("\nVerifique:")
        print("  - debug_ge.png (Globo Esporte)")
        print("  - debug_nba.png (ESPN NBA)")
        print("=" * 50)
    
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()
