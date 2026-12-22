---
paths:
  - "slides/**"
  - ".claude/skills/slides/**"
---

# Títulos de palestra e de parte

Título de palestra é anunciado a uma plateia. **Nome de capítulo ou subtítulo da Codificação é bem-vindo**, na capa e nas partes ("Lei de Destruição", "Flagelos destruidores"): situa a plateia no texto de Kardec. O que não serve é heading *estrutural* da wiki ("Ensino de Kardec", "Desdobramentos", "Análise por eixos") nem rótulo de verbete ("Dor: Rigidez"). "Parte 1" sem nome não é título.

**Padrões, em ordem de preferência**:
1. **Palavra de Jesus ou Kardec, verbatim**, incluindo o nome do capítulo ou subtítulo da Codificação — "Bem-aventurados os misericordiosos"; "Ajuda-te a ti mesmo, que o céu te ajudará"; "Lei de Destruição".
2. **Cena + tese** — "'Atire a primeira pedra': a indulgência não é fraqueza, é justiça".
3. **Afirmação contestável** (default para partes) — "Ninguém é irrecuperável"; "O futuro jamais se fecha".

**Antipadrões**: "X e Y" ("Expiação e arrependimento"); telegráfico com dois-pontos ("Dor: Rigidez"); parte sem nome; nominalização abstrata ("A tríade", "O excesso íntimo"); título que repete a pergunta-ponte seguinte.

**Comprimento**: capa ≤ ~12 palavras; parte ≤ ~8.

Validação: `validate_candidates.py --tipo titulo|secao` antes de propor; `<!-- skill: renomear título da parte -->` é obrigatório; o CI (`slide_titulos`) barra parte sem nome e avisa quando a parte repete um heading `##` da página wiki (em geral estrutural; subtítulo da Codificação em `###` passa). Capa igual ao H1 da wiki é permitida.
