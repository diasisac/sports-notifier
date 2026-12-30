"""
AI Enricher - Enriquece informações dos jogos usando Gemini
"""
import os
from typing import Optional
import google.generativeai as genai
from src.core.models import Game


class AIEnricher:
    """Enriquece informações de jogos usando IA"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Inicializa o enricher com Gemini
        
        Args:
            api_key: API key do Google Gemini (opcional, pega do env)
        """
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        
        if self.api_key:
            genai.configure(api_key=self.api_key)
            # Usa gemini-3.5-flash-lite (recomendado para novos usuários)
            self.model = genai.GenerativeModel('gemini-3.5-flash-lite')
            self.enabled = True
            print("✅ AI Enricher ativado (Gemini 3.5 Flash Lite)")
        else:
            self.enabled = False
            print("⚠️  AI Enricher desativado (sem GEMINI_API_KEY)")
    
    def enrich_game(self, game: Game) -> Game:
        """
        Enriquece um jogo com informações geradas por IA
        
        Args:
            game: Jogo básico
            
        Returns:
            Jogo enriquecido com contexto, estrelas, etc
        """
        if not self.enabled:
            return game
        
        try:
            # Monta o prompt para a IA
            prompt = self._build_prompt(game)
            
            # Chama a IA
            response = self.model.generate_content(prompt)
            
            # Parseia a resposta
            enriched_data = self._parse_response(response.text)
            
            # Atualiza a NOTA (importância avaliada pela IA)
            if enriched_data.get('importance_score'):
                game.importance_score = enriched_data['importance_score']
                print(f"   📊 IA avaliou: {game.importance_score}/10")
            
            # Atualiza os outros campos
            if enriched_data.get('extra_context'):
                game.extra_context = enriched_data['extra_context']
            
            if enriched_data.get('stakes'):
                game.stakes = enriched_data['stakes']
            
            if enriched_data.get('stars'):
                game.stars = enriched_data['stars']
            
            if enriched_data.get('best_of_season'):
                game.best_of_season = enriched_data['best_of_season']
            
            print(f"   ✨ IA enriqueceu: {game.home_team} vs {game.away_team}")
            
        except Exception as e:
            print(f"   ⚠️  Erro ao enriquecer com IA: {e}")
        
        return game
    
    def _build_prompt(self, game: Game) -> str:
        """Monta o prompt para a IA"""
        
        prompt = f"""Você é um especialista em {game.sport} e está criando uma notificação sobre um jogo importante.

**JOGO:**
- Liga: {game.league}
- Times: {game.home_team} vs {game.away_team}
- Data: {game.datetime.strftime('%d/%m/%Y às %H:%M')}
- Esporte: {game.sport}

**TAREFA:**
Você precisa fazer 2 coisas:

1. **AVALIAR A IMPORTÂNCIA** do jogo e dar uma nota de 0 a 10
2. **GERAR INFORMAÇÕES** sobre o jogo

Analise o jogo considerando:
- Posição dos times na tabela/classificação atual
- Momento dos times (sequências de vitórias/derrotas)
- O que está realmente em jogo (classificação, título, eliminação, etc)
- Rivalidade e histórico do confronto
- Fase da competição (início, meio, final, playoffs, etc)
- Lesões ou desfalques importantes
- Impacto do resultado para ambos os times

**CRITÉRIOS DE NOTA:**
- 10.0-8.5: Jogo IMPERDÍVEL (finais, decisões, confrontos diretos decisivos)
- 8.4-7.0: JOGAÇO (times fortes, muito em jogo, rivalidades)
- 6.9-5.5: BOM (jogo interessante, times competitivos)
- 5.4-4.0: PODE ASSISTIR (jogo regular, algum interesse)
- < 4.0: COMUM/FRACO (pouco em jogo, times fracos)

Responda EXATAMENTE neste formato:

NOTA: [número de 0 a 10 com 1 casa decimal, ex: 8.5]

DISPUTANDO: [Em 1-2 frases curtas e objetivas, explique o que está em jogo para cada time. MAX 120 caracteres]

CONTEXTO: [Em 1-2 frases curtas, adicione contexto relevante - lesões, sequências, momento dos times. MAX 150 caracteres]

ESTRELAS: [Liste os 2-3 principais jogadores de CADA TIME com estatísticas atuais da temporada. Formato: "Time A: Jogador1 (stat), Jogador2 (stat). Time B: Jogador3 (stat)". MAX 200 caracteres]

MELHORES_TEMPORADA: [Liste APENAS os 2-3 líderes GERAIS da liga nas principais estatísticas (artilheiros, assistências, MVP candidatos). Formato: "Líder1 (stat), Líder2 (stat)". MAX 150 caracteres]

**IMPORTANTE:**
- Seja EXTREMAMENTE CONCISO - respeite os limites de caracteres
- Use dados reais e atualizados quando possível
- Para NBA: pontos/jogo, rebotes, assistências, candidatos a MVP
- Para NFL: jardas, touchdowns, QBs principais, candidatos a MVP
- Para Futebol: gols, assistências, artilheiros, líderes de campeonato
- Use abreviações quando necessário para economizar espaço
- NÃO invente dados - se não souber, seja genérico mas realista
- Foque no que torna este jogo interessante
"""
        
        return prompt
    
    def _parse_response(self, response_text: str) -> dict:
        """Parseia a resposta da IA"""
        result = {}
        
        try:
            lines = response_text.strip().split('\n')
            current_field = None
            current_content = []
            
            for line in lines:
                line = line.strip()
                
                if line.startswith('NOTA:'):
                    # Extrai a nota
                    try:
                        nota_str = line.replace('NOTA:', '').strip()
                        # Remove qualquer texto extra, pega só o número
                        nota_str = nota_str.split()[0].replace(',', '.')
                        result['importance_score'] = float(nota_str)
                    except:
                        pass
                
                elif line.startswith('DISPUTANDO:'):
                    if current_field and current_content:
                        result[current_field] = ' '.join(current_content).strip()
                    current_field = 'stakes'
                    current_content = [line.replace('DISPUTANDO:', '').strip()]
                
                elif line.startswith('CONTEXTO:'):
                    if current_field and current_content:
                        result[current_field] = ' '.join(current_content).strip()
                    current_field = 'extra_context'
                    current_content = [line.replace('CONTEXTO:', '').strip()]
                
                elif line.startswith('ESTRELAS:'):
                    if current_field and current_content:
                        result[current_field] = ' '.join(current_content).strip()
                    current_field = 'stars'
                    current_content = [line.replace('ESTRELAS:', '').strip()]
                
                elif line.startswith('MELHORES_TEMPORADA:'):
                    if current_field and current_content:
                        result[current_field] = ' '.join(current_content).strip()
                    current_field = 'best_of_season'
                    current_content = [line.replace('MELHORES_TEMPORADA:', '').strip()]
                
                elif line and current_field:
                    current_content.append(line)
            
            # Adiciona o último campo
            if current_field and current_content:
                result[current_field] = ' '.join(current_content).strip()
        
        except Exception as e:
            print(f"   ⚠️  Erro ao parsear resposta da IA: {e}")
        
        return result
    
    def enrich_games_batch(self, games: list[Game], max_games: int = 5) -> list[Game]:
        """
        Enriquece múltiplos jogos (limita quantidade para não gastar muita API)
        
        Args:
            games: Lista de jogos
            max_games: Máximo de jogos para enriquecer (economizar API)
        
        Returns:
            Lista de jogos enriquecidos
        """
        if not self.enabled:
            return games
        
        # Enriquece apenas os mais importantes (top X por nota)
        games_sorted = sorted(games, key=lambda x: x.importance_score, reverse=True)
        
        enriched = []
        for i, game in enumerate(games_sorted):
            if i < max_games:
                enriched.append(self.enrich_game(game))
            else:
                enriched.append(game)
        
        # Retorna na ordem original de importância
        return sorted(enriched, key=lambda x: x.importance_score, reverse=True)
