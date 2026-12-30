#!/usr/bin/env python3
"""Testa extração de horário"""
import re
from bs4 import BeautifulSoup

html = '''<div class="ScoreCell__Time ScoreboardScoreCell__Time ScoreCell__Time--default clr-gray-03">21:30</div>'''

soup = BeautifulSoup(html, 'html.parser')
status_div = soup.find('div', class_='ScoreCell__Time')

if status_div:
    status_text = status_div.get_text(strip=True).lower()
    print(f'✅ Texto extraído: [{status_text}]')
    
    time_match = re.search(r'(\d{1,2}):(\d{2})', status_text)
    if time_match:
        hour = int(time_match.group(1))
        minute = int(time_match.group(2))
        print(f'✅ Horário capturado: {hour}:{minute:02d}')
    else:
        print('❌ Regex não encontrou')
else:
    print('❌ Div não encontrada')
