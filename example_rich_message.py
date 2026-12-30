#!/usr/bin/env python3
"""
Exemplo de como usar as novas informações no template
"""
from datetime import datetime
import pytz
from src.core.models import Game

# Exemplo de como criar um jogo com todas as informações
timezone = pytz.timezone('America/Sao_Paulo')

game = Game(
    league='NFL - Monday Night Football',
    sport='NFL',
    home_team='New York Giants (1º NFC East, 8-5-1, seed 3)',
    away_team='Detroit Lions (2º NFC North, 11-3, seed 5)',
    datetime=datetime.now(timezone).replace(hour=22, minute=15),
    importance_score=8.0,
    
    # Contexto resumido (usado se extra_context não existir)
    context='Monday Night com Lions donos do ataque mais produtivo',
    
    # O que está em jogo
    stakes='Giants defendem liderança da NFC East; Lions tentam igualar os Bears',
    
    # Informações extras opcionais:
    
    # Contexto detalhado
    extra_context='Monday Night com os Lions donos do ataque mais produtivo em jardas da liga; Giants sem os dois cornerbacks titulares e com J.J. McCarthy, terceiro QB da temporada.',
    
    # Estrelas do jogo
    stars='Malik Nabers (84 rec, 1.011 jardas) e Cam Skattebo (745 jardas corridas) pelos Giants; Jahmyr Gibbs (1.470 jardas, 21 TDs totais) e Jared Goff (3.740 jardas, 24 TDs) pelos Lions.',
    
    # Melhores da temporada
    best_of_season='Jordan Love lidera em jardas de passe (4.147), James Cook em jardas corridas (1.497), Jahmyr Gibbs em TDs corridos (19).',
    
    venue='MetLife Stadium, East Rutherford, NJ'
)

# Mostra como fica formatado
print("=" * 60)
print("EXEMPLO DE MENSAGEM FORMATADA:")
print("=" * 60)
print()
print(game.format_message())
print()
print("=" * 60)
print("\n💡 Os campos 'stars', 'best_of_season' e 'extra_context' são opcionais!")
print("   Se não tiver, usa só o 'context' e 'stakes' básicos.\n")
