#!/usr/bin/env python3
"""
Teste específico do GE Agenda
"""
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time

print("⚽ TESTANDO GE GLOBO AGENDA DE FUTEBOL")
print("=" * 60)

with sync_playwright() as p:
    print("\n🌐 Iniciando navegador...")
    browser = p.chromium.launch(headless=False)  # Deixa visível pra você ver
    page = browser.new_page()
    
    print("📡 Acessando https://ge.globo.com/agenda/#/futebol ...")
    page.goto('https://ge.globo.com/agenda/#/futebol', wait_until='networkidle')
    
    print("⏳ Aguardando conteúdo carregar (5 segundos)...")
    time.sleep(5)
    
    print("📸 Tirando screenshot...")
    page.screenshot(path='ge_agenda.png', full_page=True)
    print("   Salvo em: ge_agenda.png")
    
    print("\n🔍 Analisando HTML...")
    html = page.content()
    soup = BeautifulSoup(html, 'html.parser')
    
    print(f"   📄 Tamanho do HTML: {len(html):,} caracteres")
    
    # Testa vários seletores
    print("\n🎯 Testando seletores:")
    
    seletores = [
        ('.partida-item', 'Partida item'),
        ('.item-jogo', 'Item jogo'),
        ('[class*="jogo"]', 'Contém "jogo"'),
        ('[class*="partida"]', 'Contém "partida"'),
        ('[data-game]', 'Data game'),
        ('.game-card', 'Game card'),
        ('article', 'Articles'),
        ('[class*="card"]', 'Contém "card"'),
    ]
    
    for seletor, nome in seletores:
        elementos = soup.select(seletor)
        print(f"   {nome:20} ({seletor:30}): {len(elementos):3} elementos")
    
    # Mostra as classes presentes
    print("\n📋 Classes CSS encontradas (primeiras 20):")
    all_classes = set()
    for tag in soup.find_all(class_=True):
        if isinstance(tag['class'], list):
            all_classes.update(tag['class'])
        else:
            all_classes.add(tag['class'])
    
    for i, cls in enumerate(list(all_classes)[:20], 1):
        print(f"   {i:2}. {cls}")
    
    # Busca por texto que parece jogo
    print("\n🔎 Buscando padrões de jogos no texto...")
    texto = page.inner_text('body')
    
    linhas_com_vs = [l for l in texto.split('\n') if ' x ' in l or ' vs ' in l]
    print(f"   Linhas com 'x' ou 'vs': {len(linhas_com_vs)}")
    
    if linhas_com_vs:
        print("\n   Primeiros 5 matches:")
        for i, linha in enumerate(linhas_com_vs[:5], 1):
            print(f"   {i}. {linha.strip()[:80]}")
    
    print("\n" + "=" * 60)
    print("✅ Análise concluída!")
    print("\nVerifique:")
    print("  1. ge_agenda.png - veja se tem jogos na página")
    print("  2. Classes CSS acima - qual se repete nos jogos?")
    print("=" * 60)
    
    input("\n⏸️  Pressione ENTER para fechar o navegador...")
    browser.close()
