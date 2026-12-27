---
tipo: sintese
fontes: [meta]
tags: [estatisticas, meta, grafo, vocabulario]
atualizado_em: 2026-12-25
status: ativo
buscas: [estatísticas wiki isabel, estatísticas do grafo da wiki, páginas órfãs da wiki, sugestões de expansão da wiki, quantas páginas tem a wiki isabel, referências não resolvidas wiki]
---

# Estatísticas da wiki

## Pergunta motivadora

Como a wiki IsAbel está distribuída entre obras, conceitos e entidades? Quais são os nós centrais do grafo, quais páginas estão isoladas, que termos dominam o vocabulário, e como é o ritmo de ingestão ao longo do tempo? Esta página é **regenerada automaticamente** — serve como painel para orientar expansões, backlinks faltantes e possíveis novos conceitos.

> Gerado em **2026-12-25** por `.claude/skills/stats/scripts/stats_wiki.py`.

## Resumo executivo

- Páginas na wiki: **1094**
- Arquivos em `raw/`: **2225**
- Nós no grafo: **1080** · Arestas: **9488**
- Componentes fracamente conexos: **1** (maior: 1080 nós)
- Páginas órfãs (sem backlinks): **39**
- Vocabulário único (após stopwords): **47987** termos
- Entradas em `log.md`: **297**
- Razão conceitos/questões: **205:22** (9.3)
- Questões únicas do LE citadas: **512/1019** (50.2%)
- Wikilinks não resolvidos (freq ≥ 5): **0** targets

## Cobertura por tipo

| Diretório | Páginas |
|-----------|---------|
| `wiki/obras/` | 146 |
| `wiki/conceitos/` | 205 |
| `wiki/personalidades/` | 225 |
| `wiki/questoes/` | 22 |
| `wiki/aprofundamentos/` | 21 |
| `wiki/sinteses/` | 21 |
| `wiki/divergencias/` | 23 |
| `wiki/biblia/` | 288 |
| `wiki/index.md/` | 1 |
| `wiki/pentateuco/` | 136 |
| `wiki/trilhas/` | 6 |

### Status

| Status | Páginas |
|--------|---------|
| `ativo` | 912 |
| `rascunho` | 160 |
| `aberta` | 21 |
| `concluída` | 1 |

## Cobertura doutrinária

Referências únicas do Pentateuco efetivamente citadas pela wiki (`(LE, q. N)`, `(ESE, cap. X, item Y)`, etc.). Mede o quanto da codificação já foi ancorado em páginas próprias.

| Obra | Unidade | Citadas | Total | Cobertura |
|------|---------|--------:|------:|----------:|
| LE | questões | 512 | 1019 | 50.2% |
| ESE | capítulos | 28 | 28 | 100.0% |
| Gênese | capítulos | 16 | 18 | 88.9% |
| LM | capítulos | 32 | 36 | 88.9% |
| C&I | capítulos | 19 | 19 | 100.0% |

Referências `cap./item` únicas: ESE **202**, Gênese **107**, LM **37**, C&I **19**.

### Cobertura do LE por bloco de 100 questões

```
   1– 100  █████████████████············   57/100 (57%)
 101– 200  ██████████████···············   48/100 (48%)
 201– 300  █████████████················   44/100 (44%)
 301– 400  ████████·····················   27/100 (27%)
 401– 500  █████████····················   32/100 (32%)
 501– 600  ███████████··················   38/100 (38%)
 601– 700  ███████████████████··········   66/100 (66%)
 701– 800  ████████████████████████·····   83/100 (83%)
 801– 900  ██████████████████···········   62/100 (62%)
 901–1000  ████████████·················   43/100 (43%)
1001–1019  ██████████████████···········   12/19 (63%)
```

## Grafo de conhecimento

### Mais referenciados (grau de entrada)

| # | Página | In |
|---|--------|----|
| 1 | [[wiki/conceitos/reencarnacao]] | 180 |
| 2 | [[wiki/obras/evangelho-segundo-o-espiritismo]] | 156 |
| 3 | [[wiki/conceitos/perispirito]] | 144 |
| 4 | [[wiki/personalidades/jesus]] | 144 |
| 5 | [[wiki/obras/ceu-e-inferno]] | 141 |
| 6 | [[wiki/conceitos/caridade]] | 138 |
| 7 | [[wiki/conceitos/obsessao]] | 130 |
| 8 | [[wiki/conceitos/mediunidade]] | 125 |
| 9 | [[wiki/conceitos/livre-arbitrio]] | 122 |
| 10 | [[wiki/conceitos/prece]] | 121 |
| 11 | [[wiki/obras/livro-dos-espiritos]] | 119 |
| 12 | [[wiki/personalidades/allan-kardec]] | 106 |
| 13 | [[wiki/conceitos/progresso-espiritual]] | 103 |
| 14 | [[wiki/obras/genese]] | 93 |
| 15 | [[wiki/conceitos/leis-morais/lei-de-causa-e-efeito]] | 89 |

### Mais conectores (grau de saída)

| # | Página | Out |
|---|--------|-----|
| 1 | [[wiki/obras/revista-espirita]] | 90 |
| 2 | [[wiki/obras/ceu-e-inferno]] | 86 |
| 3 | [[wiki/obras/pinga-fogo/indice-remissivo]] | 75 |
| 4 | [[wiki/obras/apocalipse]] | 63 |
| 5 | [[wiki/personalidades/chico-xavier]] | 63 |
| 6 | [[wiki/obras/epistola-aos-romanos]] | 60 |
| 7 | [[wiki/obras/evangelho-segundo-lucas]] | 60 |
| 8 | [[wiki/obras/evangelho-segundo-mateus]] | 60 |
| 9 | [[wiki/personalidades/paulo-de-tarso]] | 58 |
| 10 | [[wiki/aprofundamentos/como-testemunhar-pao-nosso-173]] | 54 |
| 11 | [[wiki/obras/epistola-de-tiago]] | 54 |
| 12 | [[wiki/obras/primeira-epistola-de-pedro]] | 53 |
| 13 | [[wiki/obras/segunda-epistola-aos-corintios]] | 53 |
| 14 | [[wiki/personalidades/divaldo-franco]] | 52 |
| 15 | [[wiki/aprofundamentos/bem-e-mal-sofrer-ese-v-18]] | 51 |

### Centralidade (PageRank)

| # | Página | PR |
|---|--------|-----|
| 1 | [[wiki/conceitos/reencarnacao]] | 0.0195 |
| 2 | [[wiki/obras/evangelho-segundo-o-espiritismo]] | 0.0177 |
| 3 | [[wiki/conceitos/progresso-espiritual]] | 0.0165 |
| 4 | [[wiki/conceitos/livre-arbitrio]] | 0.0129 |
| 5 | [[wiki/conceitos/perispirito]] | 0.0115 |
| 6 | [[wiki/conceitos/obsessao]] | 0.0113 |
| 7 | [[wiki/obras/ceu-e-inferno]] | 0.0113 |
| 8 | [[wiki/conceitos/caridade]] | 0.0107 |
| 9 | [[wiki/conceitos/mediunidade]] | 0.0103 |
| 10 | [[wiki/obras/livro-dos-espiritos]] | 0.0100 |
| 11 | [[wiki/personalidades/allan-kardec]] | 0.0090 |
| 12 | [[wiki/conceitos/leis-morais/lei-de-justica-amor-e-caridade]] | 0.0089 |
| 13 | [[wiki/personalidades/jesus]] | 0.0088 |
| 14 | [[wiki/conceitos/prece]] | 0.0084 |
| 15 | [[wiki/conceitos/escala-espirita]] | 0.0082 |

### Páginas órfãs (sem backlinks)

- [[wiki/biblia/1-corintios/index]]
- [[wiki/biblia/1-joao/index]]
- [[wiki/biblia/1-pedro/index]]
- [[wiki/biblia/1-tessalonicenses/index]]
- [[wiki/biblia/1-timoteo/index]]
- [[wiki/biblia/2-corintios/index]]
- [[wiki/biblia/2-joao/index]]
- [[wiki/biblia/2-pedro/index]]
- [[wiki/biblia/2-tessalonicenses/index]]
- [[wiki/biblia/2-timoteo/index]]
- [[wiki/biblia/3-joao/index]]
- [[wiki/biblia/apocalipse/index]]
- [[wiki/biblia/atos/index]]
- [[wiki/biblia/colossenses/index]]
- [[wiki/biblia/efesios/index]]
- [[wiki/biblia/filemom/index]]
- [[wiki/biblia/filipenses/index]]
- [[wiki/biblia/galatas/index]]
- [[wiki/biblia/hebreus/index]]
- [[wiki/biblia/joao/index]]
- [[wiki/biblia/judas/index]]
- [[wiki/biblia/lucas/index]]
- [[wiki/biblia/marcos/index]]
- [[wiki/biblia/mateus/index]]
- [[wiki/biblia/romanos/index]]
- [[wiki/biblia/tiago/index]]
- [[wiki/biblia/tito/index]]
- [[wiki/pentateuco/index]]
- [[wiki/personalidades/arthur-conan-doyle]]
- [[wiki/personalidades/deolindo-amorim]]
- … e mais 9 páginas.

### Componentes isolados (≤ 2 nós)

_Nenhum._

## Vocabulário

### Top 50 termos

| # | Termo | Ocorrências |
|---|-------|-------------|
| 1 | `deus` | 6750 |
| 2 | `espírito` | 6262 |
| 3 | `espíritos` | 5749 |
| 4 | `kardec` | 3901 |
| 5 | `vida` | 3621 |
| 6 | `homem` | 3518 |
| 7 | `jesus` | 3423 |
| 8 | `moral` | 2730 |
| 9 | `espírita` | 2613 |
| 10 | `item` | 2612 |
| 11 | `terra` | 2478 |
| 12 | `mundo` | 2270 |
| 13 | `corpo` | 2255 |
| 14 | `pois` | 2210 |
| 15 | `espiritual` | 2152 |
| 16 | `morte` | 2075 |
| 17 | `espiritismo` | 2060 |
| 18 | `cristo` | 2006 |
| 19 | `alma` | 1986 |
| 20 | `homens` | 1825 |
| 21 | `sempre` | 1807 |
| 22 | `toda` | 1761 |
| 23 | `amor` | 1682 |
| 24 | `senhor` | 1641 |
| 25 | `tudo` | 1636 |
| 26 | `médium` | 1557 |
| 27 | `doutrina` | 1538 |
| 28 | `chico` | 1509 |
| 29 | `disse` | 1478 |
| 30 | `coisas` | 1464 |
| 31 | `tempo` | 1428 |
| 32 | `então` | 1406 |
| 33 | `onde` | 1382 |
| 34 | `segundo` | 1336 |
| 35 | `obra` | 1329 |
| 36 | `natureza` | 1329 |
| 37 | `antes` | 1319 |
| 38 | `princípio` | 1271 |
| 39 | `contra` | 1265 |
| 40 | `nada` | 1240 |
| 41 | `leitura` | 1226 |
| 42 | `dois` | 1222 |
| 43 | `todo` | 1184 |
| 44 | `próprio` | 1182 |
| 45 | `três` | 1175 |
| 46 | `caridade` | 1167 |
| 47 | `estado` | 1158 |
| 48 | `anos` | 1128 |
| 49 | `verdade` | 1126 |
| 50 | `caso` | 1112 |

### Top 20 bigramas

| # | Bigrama | Ocorrências |
|---|---------|-------------|
| 1 | `chico xavier` | 803 |
| 2 | `andré luiz` | 668 |
| 3 | `livre arbítrio` | 409 |
| 4 | `jesus cristo` | 400 |
| 5 | `muitas vezes` | 398 |
| 6 | `pinga fogo` | 396 |
| 7 | `leitura espírita` | 348 |
| 8 | `emmanuel chico` | 271 |
| 9 | `bons espíritos` | 265 |
| 10 | `doutrina espírita` | 264 |
| 11 | `após morte` | 226 |
| 12 | `vida futura` | 213 |
| 13 | `aplicação prática` | 212 |
| 14 | `ponto vista` | 206 |
| 15 | `livro espíritos` | 200 |
| 16 | `mundo espiritual` | 194 |
| 17 | `ensino kardec` | 189 |
| 18 | `alguma coisa` | 188 |
| 19 | `senhor jesus` | 187 |
| 20 | `espírito santo` | 184 |

## Atividade no tempo

Período coberto: **2026-04** → **2026-12** (8 meses).

### Sparkline por tipo

```
aprofundamento ▁█▁█▁▁▁▁  total=2
auditoria  ▁▁▁▁▁▁▁█  total=2
autocritica ▁▁█▁▁▁▁▁  total=10
conceito   ▁▁▁█▁▁▁▁  total=2
correção   ▁▁▁▁█▁▁▁  total=1
create     ▁▁▁▁▁█▁▁  total=1
critica    ▁▂█▁▁▂▁▄  total=8
edit       ▁▁▁▁▁█▁▁  total=5
estudo     ▆█▁▁▄▃▁▁  total=44
glossario  ▄█▁▁▁▁▁▁  total=3
ingest     ▅█▁▁▁▁▁▁  total=137
lint       █▃▁▁▁▁▁▁  total=53
refactor   █▅▁▁▁▂▁▁  total=25
setup      █▁▁▁▁▁▁▁  total=2
sintese    ▁▁▁▁▁█▁▁  total=1
síntese    ▁▁▁█▁▁▁▁  total=1
```

### Tabela mensal

| Mês | aprofundamento | auditoria | autocritica | conceito | correção | create | critica | edit | estudo | glossario | ingest | lint | refactor | setup | sintese | síntese | Total |
|-----|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|-------|
| 2026-04 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 1 | 52 | 36 | 12 | 2 | 0 | 0 | 115 |
| 2026-05 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 16 | 2 | 79 | 14 | 8 | 0 | 0 | 0 | 121 |
| 2026-06 | 0 | 0 | 10 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | 3 | 2 | 1 | 0 | 0 | 0 | 20 |
| 2026-07 | 1 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 1 | 0 | 0 | 1 | 7 |
| 2026-09 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 |
| 2026-10 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 5 | 5 | 0 | 2 | 1 | 2 | 0 | 1 | 0 | 18 |
| 2026-11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| 2026-12 | 0 | 2 | 0 | 0 | 0 | 0 | 2 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 6 |

### Dias mais ativos

| Data | Entradas |
|------|----------|
| 2026-05-05 | 15 |
| 2026-04-07 | 15 |
| 2026-04-15 | 13 |
| 2026-05-07 | 12 |
| 2026-04-29 | 12 |
| 2026-05-01 | 11 |
| 2026-04-26 | 10 |
| 2026-04-19 | 10 |
| 2026-04-06 | 10 |
| 2026-05-06 | 9 |

## Tamanho das páginas

```
<200        246  ███████████████████
200-500     382  ██████████████████████████████
500-1000    208  ████████████████
1000-2000   146  ███████████
>2000        98  ███████
```

### Maiores

- [[wiki/pentateuco/ceu-e-inferno/parte-2-cap-ii]] — 10121 palavras
- [[wiki/pentateuco/evangelho-segundo-o-espiritismo/cap-xxviii]] — 7711 palavras
- [[wiki/pentateuco/livro-dos-espiritos/parte-4-cap-ii]] — 7153 palavras
- [[wiki/pentateuco/ceu-e-inferno/parte-2-cap-viii]] — 7072 palavras
- [[wiki/pentateuco/genese/cap-xv]] — 7010 palavras
- [[wiki/pentateuco/genese/cap-i]] — 6112 palavras
- [[wiki/pentateuco/genese/cap-vi]] — 5483 palavras
- [[wiki/pentateuco/livro-dos-espiritos/parte-2-cap-vi]] — 5270 palavras
- [[wiki/pentateuco/genese/cap-xiv]] — 5171 palavras
- [[wiki/obras/apocalipse]] — 4754 palavras

### Menores (candidatas a expansão)

- [[wiki/pentateuco/ceu-e-inferno/index]] — 13 palavras
- [[wiki/pentateuco/genese/index]] — 14 palavras
- [[wiki/pentateuco/livro-dos-espiritos/index]] — 14 palavras
- [[wiki/pentateuco/livro-dos-mediuns/index]] — 14 palavras
- [[wiki/biblia/1-corintios/index]] — 15 palavras
- [[wiki/biblia/1-joao/index]] — 15 palavras
- [[wiki/biblia/1-pedro/index]] — 15 palavras
- [[wiki/biblia/1-tessalonicenses/index]] — 15 palavras
- [[wiki/biblia/1-timoteo/index]] — 15 palavras
- [[wiki/biblia/2-corintios/index]] — 15 palavras

## Referências não resolvidas

Wikilinks `[[...]]` cujo target não existe na árvore — candidatos a páginas novas (quando frequentes) ou erros de digitação (quando raros).

Total: **1** targets distintos, **4** ocorrências. Freq ≥ 5: **0**.

### Mais referenciados (freq ≥ 3)

| # | Target | Ocorrências |
|---|--------|------------:|
| 1 | `1` | 4 |

## Sugestões automáticas

- **39 páginas órfãs** (grau de entrada = 0) — considerar adicionar backlinks a partir de conceitos/obras relacionados.
- **Termos frequentes sem página própria**: `espírito` (6262), `espíritos` (5749), `kardec` (3901), `vida` (3621), `homem` (3518), `moral` (2730), `espírita` (2613), `item` (2612) — candidatos a novos conceitos ou sinônimos a padronizar.

## Páginas referenciadas

- [[index]]
- `log.md`

## Fontes

- Script gerador: `.claude/skills/stats/scripts/stats_wiki.py` (execução em 2026-12-25).
- Corpus analisado: `wiki/**/*.md`, `log.md`, `raw/**/*.md`.
- Dependências: `networkx` (grafo, PageRank), `nltk` (stopwords PT-BR).
- Filtros: meta-páginas (`tipo: sintese` + tag `meta`) são excluídas de grafo, vocabulário, tamanho, cobertura doutrinária e wikilinks quebrados; seções-template (`## Fontes`, `## Páginas relacionadas`, `## Páginas referenciadas`, `## Conceitos relacionados`) são removidas antes da tokenização.
- Cobertura doutrinária: regex sobre citações inline `(LE, q. N)`, `(ESE, cap. X, item Y)`, `(Gênese, cap. X, item Y)`, `(LM, Nª parte, cap. X)`, `(C&I, Nª parte, cap. X)`. Totais lidos da estrutura das obras (`scripts/kardec_structure.py`).
