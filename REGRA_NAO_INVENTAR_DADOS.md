# ✅ Regra Anti-Invenção de Dados

## 🎯 Nova Regra Fundamental

### Problema Identificado
IA às vezes inventa:
- ❌ Resultados de jogos passados
- ❌ Estatísticas falsas ("Fulano tem 25 gols")
- ❌ Placares fictícios ("Ganhou 3-1")
- ❌ Sequências inventadas ("Invicto há 10 jogos")

### Solução Implementada
**REGRA:** Use APENAS informações REAIS e VERIFICÁVEIS

---

## 📋 Instruções Adicionadas ao Prompt

### No Critério de Veracidade:
```
**CRITÉRIO DE VERACIDADE (FUNDAMENTAL):**
- NÃO invente resultados de jogos passados
- NÃO invente estatísticas ou placares
- Use APENAS dados REAIS e VERIFICÁVEIS da temporada atual
- Se não souber uma informação, deixe em branco
- Baseie-se em fatos, não em suposições
- Exemplo: Se não sabe quantos gols um jogador tem, não invente "10 gols"
```

### Nos Campos de Dados:
```
CONTEXTO: [... posições REAIS, sequências REAIS. NÃO INVENTE resultados ou stats!]
ESTRELAS: [Se souber stats REAIS, inclua. Se não souber, apenas nomes. NÃO invente números!]
MELHORES_TEMPORADA: [APENAS se souber stats REAIS. Se não souber, omita. NÃO invente!]
```

### Seção Específica Sobre Dados:
```
**IMPORTANTE SOBRE DADOS:**
- Use APENAS informações REAIS e VERIFICÁVEIS
- NÃO invente placares, estatísticas ou resultados
- Se não souber um dado específico, omita ou seja genérico
- Exemplo BOM: "Flamengo líder, Palmeiras 2º"
- Exemplo RUIM: "Flamengo ganhou 3-1 do São Paulo" (se não sabe se foi 3-1)
- Exemplo RUIM: "Neymar tem 15 gols" (se não sabe quantos são exatamente)
```

---

## ✅ Exemplos Corretos vs Incorretos

### CONTEXTO - Como Descrever Times

#### ❌ ERRADO (Inventando dados):
```
"Flamengo invicto há 10 jogos, Palmeiras com 8 vitórias seguidas"
(Se não sabe se são exatamente 10 e 8)

"Real Madrid venceu último clássico por 3-1"
(Se não sabe o placar exato)

"Lakers ganharam últimos 7 jogos em casa"
(Se não verificou)
```

#### ✅ CORRETO (Dados genéricos mas verdadeiros):
```
"Flamengo em ótima fase, Palmeiras também invicto recentemente"
(Genérico, mas não inventa números)

"Real Madrid venceu último clássico"
(Verdade, sem inventar placar)

"Lakers com boa campanha em casa"
(Fato, sem inventar sequência específica)
```

#### ✅ MELHOR (Dados específicos SE SOUBER):
```
"Flamengo 1º com 65pts, Palmeiras 2º com 62pts"
(Apenas se esses forem os números REAIS verificados)

"Real Madrid 1º La Liga, City 1º Premier League"
(Posições gerais são mais fáceis de verificar)
```

---

### ESTRELAS - Como Listar Jogadores

#### ❌ ERRADO:
```
"Neymar (25 gols), Mbappé (20 gols)"
(Inventou os números)

"LeBron média de 28pts, Davis 25pts/12reb"
(Números fictícios)
```

#### ✅ CORRETO (Sem stats):
```
"Neymar, Mbappé, Messi"
(Apenas nomes, sem inventar)

"LeBron James, Anthony Davis"
(Seguro - não inventa números)
```

#### ✅ MELHOR (Com stats SE SOUBER):
```
"Neymar artilheiro do time, Mbappé vice"
(Genérico mas provavelmente verdade)

"LeBron lidera time em pontos, Davis em rebotes"
(Fatos gerais, sem números inventados)
```

---

### MELHORES_TEMPORADA - Líderes da Liga

#### ❌ ERRADO:
```
"Haaland lidera com 36 gols, Kane 28 gols"
(Inventou números específicos)
```

#### ✅ CORRETO:
```
"Haaland lidera artilharia"
(Fato geral, sem número inventado)

[Campo vazio se não souber]
(Melhor vazio que inventado)
```

#### ✅ MELHOR:
```
"Haaland artilheiro, Salah vice-artilheiro"
(Fatos gerais sem números específicos)
```

---

## 🎯 Níveis de Especificidade

### Nível 1: Genérico Seguro (SEMPRE OK)
```
"Time em boa fase"
"Líder do campeonato"
"Campanha excelente"
"Invicto recentemente"
"Artilheiro do time"
```

### Nível 2: Dados Gerais Verificáveis (OK se tiver certeza)
```
"1º lugar na tabela"
"3º colocado"
"Classificado para próxima fase"
"Lidera artilharia"
```

### Nível 3: Números Específicos (APENAS SE VERIFICADO)
```
"65 pontos"
"28 gols marcados"
"Invicto há 10 jogos"
"3-1 no último confronto"
```

**REGRA:** Se tiver qualquer dúvida, use Nível 1 ou 2!

---

## 📊 Checklist de Validação

Ao receber notificação, verifique:

### Contexto:
- [ ] Não tem números muito específicos sem fonte
- [ ] Não tem placares de jogos passados
- [ ] Descrições fazem sentido
- [ ] Posições são críveis

### Estrelas:
- [ ] Nomes estão corretos
- [ ] Se tiver stats, fazem sentido
- [ ] Não tem números absurdos

### Melhores Temporada:
- [ ] Artilheiros fazem sentido
- [ ] Não tem stats obviamente falsas
- [ ] Ou está vazio (OK!)

---

## 🔍 Como a IA Deve Proceder

### Passo 1: Buscar Informação
- Google Search Grounding busca dados atuais

### Passo 2: Validar Certeza
- "Tenho certeza deste dado?" 
  - SIM → Pode usar número específico
  - NÃO → Use descrição genérica

### Passo 3: Escolher Nível
- Certeza alta → Nível 3 (números)
- Certeza média → Nível 2 (posições)
- Certeza baixa → Nível 1 (genérico)

### Passo 4: Nunca Inventar
- Se não sabe → Omitir ou ser genérico
- NUNCA chutar números
- NUNCA inventar placares
- NUNCA fabricar sequências

---

## ✅ Benefícios Desta Regra

### Para o Usuário:
✅ Informações confiáveis
✅ Sem dados falsos
✅ Pode confiar nas notificações
✅ Não será enganado

### Para o Sistema:
✅ Mais credibilidade
✅ Menos reclamações
✅ Dados verificáveis
✅ Qualidade > Precisão falsa

---

## 🎓 Filosofia

> **"É melhor uma descrição GENÉRICA mas VERDADEIRA**
> **do que um número ESPECÍFICO mas INVENTADO."**

> **"Se não sabe, não invente. Seja honesto."**

> **"Usuário prefere menos detalhes REAIS**
> **do que muitos detalhes FALSOS."**

---

## 📝 Exemplos Práticos Completos

### Exemplo 1: Champions League

#### ❌ ERRADO (Inventando):
```
CONTEXTO: Real Madrid invicto há 15 jogos, City ganhou últimos 8 por 3+ gols
ESTRELAS: Vinicius (12 gols Champions), Haaland (15 gols Champions)
```

#### ✅ CORRETO (Genérico):
```
CONTEXTO: Real Madrid em excelente fase, City também invicto recentemente
ESTRELAS: Vinicius Jr, Haaland liderando artilharias
```

#### ✅ MELHOR (Específico SE SOUBER):
```
CONTEXTO: Real Madrid 1º La Liga, City 1º Premier, ambos invictos
ESTRELAS: Vinicius artilheiro Real, Haaland artilheiro City
```

---

### Exemplo 2: Brasileirão

#### ❌ ERRADO:
```
CONTEXTO: Flamengo 1º com 65pts (10V-2E-1D), Palmeiras 2º 62pts (9V-3E-1D)
ESTRELAS: Pedro (18 gols), Arrascaeta (10 gols). Palmeiras: Endrick (8 gols)
```
(Muito específico sem verificação)

#### ✅ CORRETO:
```
CONTEXTO: Flamengo líder, Palmeiras vice-líder, confronto direto pelo título
ESTRELAS: Pedro artilheiro Flamengo, Endrick destaque Palmeiras
```

#### ✅ MELHOR (SE VERIFICADO):
```
CONTEXTO: Flamengo 1º lugar, Palmeiras 2º, diferença pequena na tabela
ESTRELAS: Pedro e Endrick artilheiros dos respectivos times
```

---

## 🎯 Resumo

✅ **Nova regra implementada:** NÃO inventar dados
✅ **Prompt atualizado:** Instruções claras sobre veracidade
✅ **Níveis de especificidade:** Genérico → Geral → Específico
✅ **Filosofia:** Verdade > Detalhes falsos

**Resultado:** Notificações CONFIÁVEIS e HONESTAS

---

**Implementado:** 30/12/2024
**Status:** ✅ Regra ativa em todos os prompts
**Versão:** 2.3 (Ultra-Rigorosa + Anti-Invenção)
