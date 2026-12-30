# 🤝 Contribuindo

Obrigado por considerar contribuir com o Sports Notifier! 

## 🎯 Como Contribuir

### 🐛 Reportar Bugs

Encontrou um bug? Abra uma [issue](../../issues/new) com:

- Descrição clara do problema
- Passos para reproduzir
- Comportamento esperado vs atual
- Screenshots/logs se possível
- Versão do Python e OS

### 💡 Sugerir Features

Tem uma ideia? Adoraríamos ouvir!

1. Verifique se já não existe uma issue similar
2. Abra uma nova issue descrevendo:
   - O que você quer adicionar
   - Por que seria útil
   - Como você imagina funcionando

### 🔧 Enviar Pull Requests

1. **Fork o repositório**

2. **Clone seu fork**
   ```bash
   git clone https://github.com/seu-usuario/sports-notifier
   cd sports-notifier
   ```

3. **Crie uma branch**
   ```bash
   git checkout -b feature/minha-feature
   # ou
   git checkout -b fix/meu-bugfix
   ```

4. **Faça suas mudanças**
   - Escreva código limpo e legível
   - Adicione comentários quando necessário
   - Siga o estilo do código existente

5. **Teste suas mudanças**
   ```bash
   python validate.py
   python test_local.py
   ```

6. **Commit**
   ```bash
   git add .
   git commit -m "feat: adiciona scraper de tênis"
   # ou
   git commit -m "fix: corrige parse de horário da NBA"
   ```

7. **Push e abra PR**
   ```bash
   git push origin feature/minha-feature
   ```
   
   Depois abra um Pull Request no GitHub!

## 📝 Convenções de Código

### Python

- Use Python 3.11+
- Siga PEP 8
- Use type hints quando possível
- Docstrings para classes e funções públicas

```python
def scrape_games(sport: str) -> List[Game]:
    """
    Scrape jogos de um esporte específico.
    
    Args:
        sport: Nome do esporte (NFL, NBA, FUTEBOL)
    
    Returns:
        Lista de objetos Game
    """
    pass
```

### Commits

Use conventional commits:

- `feat:` - Nova feature
- `fix:` - Correção de bug
- `docs:` - Apenas documentação
- `style:` - Formatação, sem mudança de código
- `refactor:` - Refatoração de código
- `test:` - Adiciona testes
- `chore:` - Manutenção

Exemplos:
```
feat: adiciona scraper para Fórmula 1
fix: corrige timezone para horário de Brasília
docs: atualiza guia de setup
```

## 🏗️ Arquitetura

### Adicionar Novo Esporte

1. Crie `src/scrapers/novo_esporte_scraper.py`:

```python
from src.scrapers.base_scraper import BaseScraper
from src.core.models import Game
from typing import List

class NovoEsporteScraper(BaseScraper):
    def scrape_today_games(self) -> List[Game]:
        self.page.goto('https://site-do-esporte.com')
        # ... sua lógica
        return games
```

2. Adicione em `src/core/aggregator.py`:

```python
from src.scrapers.novo_esporte_scraper import NovoEsporteScraper

# No método get_today_games():
with NovoEsporteScraper() as scraper:
    games = scraper.scrape_today_games()
    all_games.extend(games)
```

3. Teste e abra PR!

### Adicionar Novo Notificador

1. Crie em `src/notifiers/`:

```python
class NovoNotificador:
    def send_message(self, message: str) -> bool:
        # ... implementação
        return True
```

2. Use em `main.py`

3. Documente no README/SETUP

## 🧪 Testes

Atualmente não temos suite completa de testes, mas você pode:

```bash
# Validar estrutura
python validate.py

# Testar scrapers (sem enviar)
python test_local.py

# Teste real
python main.py
```

**PRs com testes são muito bem-vindos!**

## 📚 Documentação

Ao adicionar features:

- Atualize o README.md se necessário
- Adicione em EXPAND.md se for extensão
- Atualize SETUP.md se mudar configuração
- Adicione comentários no código

## 🎨 Áreas que Precisam de Ajuda

### Alta Prioridade

- [ ] Testes automatizados (pytest)
- [ ] Mais scrapers de esportes
- [ ] Melhorar análise de importância
- [ ] Rate limiting para APIs
- [ ] Retry logic para scrapers

### Média Prioridade

- [ ] Dashboard web
- [ ] Histórico de jogos
- [ ] Suporte a mais idiomas
- [ ] Notificações via email
- [ ] Discord/Slack integration

### Features Avançadas

- [ ] ML para classificar importância
- [ ] Live scores
- [ ] Estatísticas dos times
- [ ] Calendário pessoal
- [ ] Mobile app

## 🏆 Reconhecimento

Contribuidores serão:

- Listados no README
- Mencionados no CHANGELOG
- Receber nosso reconhecimento eterno! ❤️

## ❓ Dúvidas?

- Abra uma [issue](../../issues)
- Ou envie um email (se tiver configurado)

---

**Obrigado por contribuir! 🎉**
