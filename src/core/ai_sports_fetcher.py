"""
AI Sports Fetcher - Busca jogos direto da IA (sem scraping)
VERSÃO ULTRA-RIGOROSA: Apenas jogos que REALMENTE valem a pena
"""
import os
import json
import re
from datetime import datetime, time, timedelta
from typing import List, Optional
import pytz
import google.generativeai as genai
import requests
from src.core.models import Game


class AISportsFetcher:
    """Busca jogos importantes diretamente da IA - CRITÉRIOS RIGOROSOS"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Inicializa o fetcher com Gemini
        
        Args:
            api_key: API key do Google Gemini
        """
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        self.timezone = pytz.timezone('America/Sao_Paulo')
        
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY não configurada!")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-3.5-flash-lite')
        print("✅ AI Sports Fetcher inicializado (modo RIGOROSO)")
    
    def get_today_games(self) -> List[Game]:
        """
        Busca APENAS os jogos que REALMENTE valem a pena assistir
        
        Returns:
            Lista com POUCOS jogos excelentes, ordenados por importância
        """
        hoje = datetime.now(self.timezone)
        data_str = hoje.strftime('%d/%m/%Y (%A)')
        
        print(f"🤖 Buscando APENAS jogaços do dia {data_str}...")
        print("⚠️  Modo RIGOROSO: Sem jogos medianos!")
        
        prompt = self._build_prompt(hoje)
        
        try:
            # Configuração com Google Search Grounding
            tools = [
                genai.protos.Tool(
                    google_search_retrieval=genai.protos.GoogleSearchRetrieval()
                )
            ]

            response = self.model.generate_content(
                prompt,
                tools=tools
            )
            
            games = self._parse_games(response.text, hoje)
            
            print(f"✅ IA retornou {len(games)} jogos")
            
            # Filtra APENAS jogos realmente bons (≥ 6.0) - SEM JOGOS MEDIANOS
            filtered = [g for g in games if g.importance_score >= 6.0]
            
            # Ordena por nota (melhor primeiro)
            filtered.sort(key=lambda x: x.importance_score, reverse=True)
            
            if len(filtered) == 0:
                print("📭 Nenhum jogo realmente bom hoje")
            else:
                print(f"🔥 {len(filtered)} jogos valem REALMENTE assistir (nota ≥6.0)")
                
            if len(games) - len(filtered) > 0:
                print(f"❌ {len(games) - len(filtered)} jogos medianos foram descartados")
            
            return filtered
        
        except Exception as e:
            print(f"❌ Erro ao buscar jogos com IA: {e}")
            return []
    
    def _build_prompt(self, data: datetime) -> str:
        """Monta o prompt ULTRA-RIGOROSO para buscar jogos"""
        
        data_str = data.strftime('%d/%m/%Y')
        dia_semana = data.strftime('%A')
        
        # Mapa de dias da semana em português
        dias = {
            'Monday': 'Segunda-feira',
            'Tuesday': 'Terça-feira',
            'Wednesday': 'Quarta-feira',
            'Thursday': 'Quinta-feira',
            'Friday': 'Sexta-feira',
            'Saturday': 'Sábado',
            'Sunday': 'Domingo'
        }
        dia_pt = dias.get(dia_semana, dia_semana)
        
        prompt = f"""Você é um especialista em esportes EXTREMAMENTE CRITERIOSO e SELETIVO.

**MISSÃO:** Liste APENAS os jogos que você pessoalmente NÃO perderia que acontecerão EXATAMENTE em {data_str} ({dia_pt}).

**CRITÉRIO DE DATA (INABALÁVEL):**
- APENAS jogos que acontecerão exatamente no dia {data_str}
- NÃO inclua jogos de ontem, amanhã ou outros dias
- Verifique DUAS VEZES a data antes de incluir

**CRITÉRIO DE VERACIDADE (FUNDAMENTAL):**
- NÃO invente resultados de jogos passados
- NÃO invente estatísticas ou placares
- Use APENAS dados REAIS e VERIFICÁVEIS da temporada atual
- Se não souber uma informação, deixe em branco
- Baseie-se em fatos, não em suposições
- Exemplo: Se não sabe quantos gols um jogador tem, não invente "10 gols"

**CRITÉRIO DE QUALIDADE (ULTRA-RIGOROSO):**
- NÃO inclua jogos medianos ou fracos
- APENAS jogos que você REALMENTE assistiria
- Se tiver QUALQUER dúvida, NÃO inclua
- Prefira retornar ZERO jogos do que incluir jogos medianos
- QUALIDADE > QUANTIDADE sempre!

**ESPORTES:**
1. 🏈 NFL
2. 🏀 NBA  
3. ⚽ FUTEBOL (Champions, Libertadores, Brasileirão, grandes ligas europeias)

**REGRAS FUNDAMENTAIS:**

1. **AMBOS OS TIMES DEVEM ESTAR BEM:**
   - Se um time está em 10º e outro em 3º → EXCLUIR
   - Ambos precisam ser top 5 para nota ≥7.0
   - Um time mal = jogo não vale

2. **ALGO IMPORTANTE EM JOGO:**
   - "Jogo da rodada" é genérico → EXCLUIR
   - Precisa ter impacto REAL (vaga, título, classificação)
   - "Times em boa fase" não basta

3. **POUCOS JOGOS É MELHOR:**
   - Ideal: 2-5 jogos no máximo
   - Se tiver 10+ jogos, você NÃO está sendo rigoroso
   - Se não houver jogos bons, retorne VAZIO

---JOGO---
ESPORTE: [NFL, NBA ou FUTEBOL]
LIGA: [Nome completo da liga]
MANDANTE: [Time da casa]
VISITANTE: [Time visitante]
HORARIO: [HH:MM 24h, Brasília UTC-3]
TRANSMISSAO: [Canais: "ESPN, Star+", "Band, YouTube", "Premiere FC"]
NOTA: [6.0 a 10.0 - SEJA RIGOROSO]
DISPUTANDO: [O que realmente está em jogo - específico, max 120 chars]
CONTEXTO: [Campanha e momento ATUAL de AMBOS os times - posições REAIS, sequências REAIS. NÃO INVENTE resultados ou stats! Max 150 chars]
ESTRELAS: [Jogadores principais. Se souber stats REAIS da temporada, inclua. Se não souber, apenas nomes. NÃO invente números! Max 200 chars]
MELHORES_TEMPORADA: [Líderes da liga ATUAIS. APENAS se souber stats REAIS. Se não souber, omita. NÃO invente! Max 150 chars]

**IMPORTANTE SOBRE DADOS:**
- Use APENAS informações REAIS e VERIFICÁVEIS
- NÃO invente placares, estatísticas ou resultados
- Se não souber um dado específico, omita ou seja genérico
- Exemplo BOM: "Flamengo líder, Palmeiras 2º"
- Exemplo RUIM: "Flamengo ganhou 3-1 do São Paulo" (se não sabe se foi 3-1)
- Exemplo RUIM: "Neymar tem 15 gols" (se não sabe quantos são exatamente)

**ESCALA DE NOTAS (ULTRA-RIGOROSA):**

**10.0 (1-2 POR ANO NO MUNDO):**
- Final Champions, Copa do Mundo, Super Bowl, Final NBA
- Se não for FINAL de competição MUNDIAL, não é 10.0

**9.0-9.5 (MÁX 1 POR MÊS):**
- Semifinais Champions/Libertadores/NBA Finals
- Clássicos DECISIVOS por título
- **OBRIGATÓRIO:** AMBOS times excelentes E jogo decisivo
- Se não for semi+ não dê 9+

**8.0-8.9 (RARO - MÁX 2-3 POR SEMANA):**
- Quartas Champions/Libertadores
- Playoffs NBA importantes
- **OBRIGATÓRIO:** AMBOS times top 4 E em boa fase
- Se um time não está top 4, máx 7.5

**7.0-7.9 (MUITO BOM):**
- Times top 3 se enfrentando
- Rodadas decisivas
- **OBRIGATÓRIO:** AMBOS com boa campanha
- Se um está mal, máx 6.5

**6.0-6.9 (BOM - MÍNIMO ACEITÁVEL):**
- Ambos times top 5 de grandes ligas
- Impacto real na classificação
- **Este é o MÍNIMO para incluir**
- Se não atingir 6.0, EXCLUIR

**ABAIXO DE 6.0 = NÃO INCLUIR**

**TESTE DO "EU ASSISTIRIA?"**
Antes de incluir qualquer jogo, pergunte:
- Eu largaria tudo para assistir? 
- Se "talvez" ou "depende" → EXCLUIR
- Apenas "SIM, COM CERTEZA!" entra

**EXEMPLOS DE JOGOS QUE NÃO DEVEM ENTRAR:**
❌ Times meio de tabela (12º vs 8º)
❌ Apenas um time está bem
❌ "Jogo interessante" sem especificar porquê
❌ Rivalidade mas ambos em má fase
❌ Fase de grupos sem grande importância
❌ Liga secundária
❌ Nada realmente em jogo

**EXEMPLO CORRETO (PODE INCLUIR):**
---JOGO---
ESPORTE: FUTEBOL
LIGA: UEFA Champions League
MANDANTE: Real Madrid
VISITANTE: Manchester City
HORARIO: 16:00
TRANSMISSAO: HBO Max, TNT Sports
NOTA: 9.2
DISPUTANDO: Semifinal - vaga na final, Real defende título europeu
CONTEXTO: Real 1º La Liga invicto há 10 jogos, City 1º Premier invicto há 15, melhor ataque Europa
ESTRELAS: Real: Vinicius Jr (8 gols Champions), Bellingham. City: Haaland (12 gols Champions)
MELHORES_TEMPORADA: Haaland artilheiro Champions (12 gols), Vinicius mais dribles Europa

**SUA MISSÃO:**
Liste APENAS jogos nota ≥6.0 que acontecerão exatamente em {data_str}.
Se não houver jogos excelentes, retorne VAZIO.
Seja IMPIEDOSAMENTE seletivo - é melhor sem jogos que jogos medianos!
"""
        
        return prompt
    
    def _parse_games(self, response_text: str, data_base: datetime) -> List[Game]:
        """Parseia a resposta da IA em objetos Game"""
        games = []
        
        # Divide por ---JOGO---
        blocos = response_text.split('---JOGO---')
        
        for bloco in blocos[1:]:  # Pula o primeiro (antes do primeiro ---JOGO---)
            try:
                game = self._parse_single_game(bloco, data_base)
                if game:
                    games.append(game)
            except Exception as e:
                print(f"   ⚠️  Erro ao parsear jogo: {e}")
                continue
        
        return games
    
    def _parse_single_game(self, bloco: str, data_base: datetime) -> Optional[Game]:
        """Parseia um bloco de jogo"""
        lines = [l.strip() for l in bloco.strip().split('\n') if l.strip()]
        
        data = {}
        for line in lines:
            if ':' in line:
                key, value = line.split(':', 1)
                data[key.strip()] = value.strip()
        
        # Valida campos obrigatórios
        required = ['ESPORTE', 'LIGA', 'MANDANTE', 'VISITANTE', 'HORARIO', 'NOTA']
        if not all(k in data for k in required):
            return None
        
        # Parse horário
        try:
            hora, minuto = data['HORARIO'].split(':')
            game_datetime = data_base.replace(
                hour=int(hora),
                minute=int(minuto),
                second=0,
                microsecond=0
            )
        except:
            game_datetime = data_base.replace(hour=20, minute=0, second=0, microsecond=0)
        
        # Parse nota
        try:
            nota_str = data['NOTA'].replace(',', '.')
            importance_score = float(nota_str)
        except:
            importance_score = 5.0
        
        # Cria o jogo
        return Game(
            league=data.get('LIGA', ''),
            sport=data.get('ESPORTE', ''),
            home_team=data.get('MANDANTE', ''),
            away_team=data.get('VISITANTE', ''),
            datetime=game_datetime,
            importance_score=importance_score,
            context=data.get('CONTEXTO', ''),
            stakes=data.get('DISPUTANDO', ''),
            stars=data.get('ESTRELAS'),
            best_of_season=data.get('MELHORES_TEMPORADA'),
            extra_context=data.get('CONTEXTO'),
            broadcast=data.get('TRANSMISSAO')
        )


class TavilySportsFetcher:
    """Busca, avalia e estrutura jogos esportivos usando exclusivamente Tavily."""

    def __init__(self, tavily_api_key: Optional[str] = None):
        self.tavily_api_key = tavily_api_key or os.getenv('TAVILY_API_KEY')
        self.timezone = pytz.timezone(os.getenv('TIMEZONE', 'America/Sao_Paulo'))

        if not self.tavily_api_key:
            raise ValueError("TAVILY_API_KEY não configurada!")

    def get_today_games(self) -> List[Game]:
        hoje = datetime.now(self.timezone)
        data_str = hoje.strftime('%d/%m/%Y (%A)')
        iso_date = hoje.strftime('%Y-%m-%d')
        tomorrow = hoje.date() + timedelta(days=1)
        iso_tomorrow = tomorrow.isoformat()

        print(f"🔎 Buscando APENAS jogaços do dia {data_str} com Tavily...")
        sports = (
            "NFL",
            "NBA",
            "FUTEBOL",
        )
        games = []

        for sport in sports:
            query = f"""
Hoje é {iso_date} ({data_str}). Também considere jogos de {iso_tomorrow} somente se começarem entre 00:00 e 01:00 (horário de Brasília), inclusive.

**CRITÉRIO RIGOROSO:** Liste APENAS jogos de {sport} que REALMENTE valem a pena assistir, confirmados para hoje ou para o intervalo permitido do próximo dia.

**REGRAS INQUEBRÁVEIS:**
1. Inclua jogos de hoje ({iso_date}) e de {iso_tomorrow} apenas entre 00:00 e 01:00; nenhum outro dia ou horário de amanhã
2. AMBOS os times devem estar bem (top 5 das ligas)
3. Algo IMPORTANTE deve estar em jogo
4. Se tiver dúvida, NÃO incluir
5. Prefira ZERO jogos a jogos medianos
6. **NÃO INVENTE dados**: Use apenas informações REAIS e VERIFICÁVEIS
7. **NÃO INVENTE resultados** de jogos passados ou estatísticas
8. Se não souber um dado, omita ou seja genérico

Avalie RIGOROSAMENTE de 0 a 10:
- AMBOS times precisam ter boa campanha atual
- Fase da competição importa muito
- O que está em jogo precisa ser REAL
- Seja criterioso - poucos jogos é melhor

Responda APENAS em JSON array válido:
[
  {{
    "sport": "{sport}",
    "league": "nome da liga",
    "date": "YYYY-MM-DD",
    "home_team": "mandante",
    "away_team": "visitante",
    "time": "HH:MM",
    "importance_score": 8.5,
    "stakes": "o que realmente está em jogo - específico",
    "context": "campanha e momento ATUAL de AMBOS times com posições e stats atuais",
    "stars": "principais jogadores com estatísticas ATUAIS da temporada",
    "best_of_season": "líderes ATUAIS da liga",
    "broadcast": "canais de transmissão"
  }}
]

Se não houver jogos que REALMENTE valem a pena hoje, responda [].
NÃO inclua jogos medianos. Seja EXTREMAMENTE seletivo.
"""
            try:
                response = requests.post(
                    'https://api.tavily.com/search',
                    json={
                        'api_key': self.tavily_api_key,
                        'query': query,
                        'search_depth': 'advanced',
                        'topic': 'news',
                        'days': 2,
                        'max_results': 20,
                        'include_answer': 'advanced',
                        'include_raw_content': True,
                    },
                    timeout=30,
                )
                response.raise_for_status()
                data = response.json()
            except Exception as e:
                print(f"   ⚠️  Falha na busca Tavily de {sport}: {e}")
                continue

            answer = data.get('answer', '')
            parsed = self._parse_answer(answer, hoje)
            games.extend(parsed)
            if len(parsed) > 0:
                print(f"   ✅ Tavily: {len(parsed)} jogo(s) de {sport}")

        games = self._deduplicate(games)
        
        # Filtro RIGOROSO: apenas ≥6.0
        filtered = [g for g in games if g.importance_score >= 6.0]
        
        # Ordena por nota (melhor primeiro)
        filtered.sort(key=lambda g: g.importance_score, reverse=True)

        if len(filtered) == 0:
            print("📭 Tavily: Nenhum jogaço encontrado")
        else:
            print(f"🔥 Tavily: {len(filtered)} jogos valem assistir (≥6.0)")
            
        if len(games) - len(filtered) > 0:
            print(f"❌ {len(games) - len(filtered)} jogos medianos descartados")
            
        return filtered

    def _parse_answer(self, answer: str, hoje: datetime) -> List[Game]:
        if not answer:
            return []

        try:
            payload = json.loads(answer)
        except json.JSONDecodeError:
            match = re.search(r'\[[\s\S]*\]', answer)
            if not match:
                return []
            try:
                payload = json.loads(match.group(0))
            except json.JSONDecodeError:
                return []

        if not isinstance(payload, list):
            return []

        games = []
        for item in payload:
            if not isinstance(item, dict):
                continue

            try:
                home_team = str(item['home_team']).strip()
                away_team = str(item['away_team']).strip()
                if not home_team or not away_team:
                    continue

                hour, minute = self._parse_time(str(item.get('time', '20:00')))
                score = float(item['importance_score'])
                game_date = datetime.strptime(
                    str(item.get('date', hoje.date().isoformat())),
                    '%Y-%m-%d',
                ).date()
            except (KeyError, TypeError, ValueError):
                continue

            is_today = game_date == hoje.date()
            is_early_tomorrow = (
                game_date == hoje.date() + timedelta(days=1)
                and time(hour, minute) <= time(1, 0)
            )
            if not (is_today or is_early_tomorrow):
                continue

            game_datetime = self.timezone.localize(datetime.combine(game_date, time(hour, minute)))
            context = str(item.get('context', '')).strip()
            raw_sport = str(item.get('sport', '')).strip().lower()
            sport_names = {
                'basquete': 'NBA',
                'basketball': 'NBA',
                'nba': 'NBA',
                'nfl': 'NFL',
                'football': 'NFL',
                'futebol': 'FUTEBOL',
                'soccer': 'FUTEBOL',
            }
            sport = sport_names.get(raw_sport, raw_sport.upper())
            if not sport:
                continue

            stars = item.get('stars')
            if not isinstance(stars, str) or not stars.strip():
                stars = None

            best_of_season = item.get('best_of_season')
            if not isinstance(best_of_season, str) or not best_of_season.strip():
                best_of_season = None

            broadcast = item.get('broadcast')
            if not isinstance(broadcast, str) or not broadcast.strip():
                broadcast = None

            games.append(Game(
                league=str(item.get('league', '')).strip(),
                sport=sport,
                home_team=home_team,
                away_team=away_team,
                datetime=game_datetime,
                importance_score=max(0.0, min(10.0, score)),
                context=context,
                stakes=str(item.get('stakes', '')).strip(),
                stars=stars,
                best_of_season=best_of_season,
                extra_context=context or None,
                broadcast=broadcast,
            ))

        return games

    @staticmethod
    def _parse_time(value: str):
        match = re.match(r'^(\d{1,2})h(?:(\d{2}))?$', value.strip().lower())
        if match:
            hour = min(23, max(0, int(match.group(1))))
            minute = int(match.group(2) or 0)
            minute = min(59, max(0, minute))
            return hour, minute

        match = re.match(r'^(\d{1,2}):(\d{2})$', value.strip())
        if not match:
            return 20, 0
        hour = min(23, max(0, int(match.group(1))))
        minute = min(59, max(0, int(match.group(2))))
        return hour, minute

    @staticmethod
    def _deduplicate(games: List[Game]) -> List[Game]:
        unique = []
        seen = set()
        for game in games:
            key = (
                game.sport.upper(),
                game.home_team.casefold(),
                game.away_team.casefold(),
                game.datetime.strftime('%Y%m%d%H:%M'),
            )
            if key not in seen:
                seen.add(key)
                unique.append(game)
        return unique
