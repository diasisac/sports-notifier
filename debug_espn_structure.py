import requests
from bs4 import BeautifulSoup
from datetime import datetime

# Testar com data de hoje (mesmo que seja 2026 no sistema)
today = datetime.now().strftime('%Y%m%d')
url = f'https://www.espn.com.br/nba/resultados/_/data/{today}'

print(f'Testando URL: {url}')
response = requests.get(url, timeout=10)
print(f'Status: {response.status_code}')

soup = BeautifulSoup(response.content, 'html.parser')

# Verificar estrutura
print(f'\nTabelas encontradas: {len(soup.find_all("table"))}')
print(f'Divs com classe "Table": {len(soup.find_all("div", class_="Table"))}')
print(f'Divs com classe contendo "Card": {len(soup.find_all("div", class_=lambda x: x and "Card" in x))}')
print(f'Sections encontradas: {len(soup.find_all("section"))}')

# Mostrar primeiras classes encontradas
divs = soup.find_all('div', limit=50)
classes = [div.get('class') for div in divs if div.get('class')]
print(f'\nPrimeiras classes de divs encontradas:')
for i, cls in enumerate(classes[:15]):
    print(f'  {i+1}. {cls}')

# Procurar por elementos que possam conter jogos
print(f'\nProcurando elementos com "game" ou "match":')
game_elements = soup.find_all(class_=lambda x: x and any(keyword in str(x).lower() for keyword in ['game', 'match', 'event', 'score']))
print(f'Elementos encontrados: {len(game_elements)}')
if game_elements:
    print(f'Primeiras classes: {[e.get("class") for e in game_elements[:5]]}')

# Salvar HTML para análise
with open('espn_debug.html', 'w', encoding='utf-8') as f:
    f.write(soup.prettify())
print(f'\nHTML salvo em espn_debug.html para análise')
