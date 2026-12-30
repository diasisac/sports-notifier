#!/usr/bin/env python3
from datetime import datetime
import pytz

tz = pytz.timezone('America/Sao_Paulo')
agora = datetime.now(tz)

print(f"Data do sistema: {agora}")
print(f"Ano: {agora.year}")
print(f"Formato ESPN: {agora.strftime('%Y%m%d')}")
print(f"\n⚠️  Se o ano está errado (2026), ajuste manualmente:")
print(f"URL correta: https://www.espn.com.br/nba/resultados/_/data/20241230")
