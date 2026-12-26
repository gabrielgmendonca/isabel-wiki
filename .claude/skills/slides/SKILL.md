---
name: slides
description: Gera apresentação Marp (PPTX + PDF) a partir de uma página da wiki IsAbel, no padrão socrático Q&A das palestras de Gabriel. Use com /slides <página-wiki>, "gerar slides de X", "fazer deck para palestra sobre X".
---

# /slides

Gatilhos: `/slides <página>` · "fazer slides de X" · "deck para palestra sobre X"

Convenções obrigatórias: ler `.claude/regras/convencoes-slides.md` (estrutura e densidade), `.claude/regras/convencoes-perguntas-socraticas.md` (critérios A/B/C **e** orçamento de 15 palavras) e `.claude/regras/convencoes-titulos-slides.md` (título da palestra e das partes) antes de propor outline.

## Premissa

O tema da palestra sempre vem de um conjunto de **questões do LE** ou **itens do ESE** (ou outra obra do Pentateuco) referenciados na página wiki. Identifique obra-base e range no frontmatter (`fontes: [LE]`) e nas citações do corpo — isso vai para a capa.

## Fase de planejamento

Ao iniciar, **apresente o outline em texto e aguarde confirmação do usuário antes de qualquer escrita**. Em plan mode, isso é o próprio `EnterPlanMode`; em auto mode, é uma pausa explícita pedindo aprovação. Nada em `slides/` pode ser escrito antes da aprovação.

### Passo 1 — Validar input

Confirmar que o argumento é uma página existente em `wiki/`. Se vier só um tema (ex: `/slides livre-arbítrio`), procurar em `wiki/conceitos/`, `wiki/sinteses/`, `wiki/aprofundamentos/`, `wiki/questoes/`. Se ambíguo, perguntar.

### Passo 2 — Coletar metadados da palestra

Duas chamadas `AskUserQuestion` (limite é 4 perguntas por chamada). Não prosseguir sem todos os campos respondidos.

**Chamada 1 — Logística** (3 perguntas):
- **Data da palestra** (YYYY-MM-DD) — obrigatória, nunca usar a data atual. Oferecer 2-3 datas-âncora (próximo sábado, próximo domingo) + "Other" para data explícita.
- **Casa espírita** (opcional, ex: "Centro Espírita Allan Kardec") — valor cru vai direto no footer, sem prefixo. Oferecer casas recentes do histórico de `slides/` + "Sem casa" + "Other".
- **Duração** — 30 / 45 / 60 / 90 min. Afeta quantidade de partes temáticas e profundidade de cada Q&A. Default: 45 min (padrão das palestras de Gabriel).

**Chamada 2 — Formato** (3 perguntas):
- **Perfil da audiência** — iniciantes / estudantes regulares / evangelizadores / misto. Muda densidade de citação, necessidade de glosa e tom didático.
- **Ângulo da palestra** — **Didático** (explica do zero, ideal para iniciantes; mais glosa e exemplos) / **Problematização** (questiona uma leitura corrente mal compreendida do tema — ex.: "Espiritismo não é religião?", "evangelizar é doutrinar?"; abre com a tese a contestar) / **Q&A puro** (segue as questões do LE/ESE sem desvio; plateia acompanha o texto). Calibra a postura editorial do outline e do deck final.
- **Interação com a plateia** — sem / pergunta retórica entre partes / slide explícito de discussão. Estrutural: o scaffold insere o slide correspondente.

### Passo 3 — Buscar material via qmd

Queries read-only em `raw/` e `wiki/` para montar o outline com conteúdo real, não placeholders. Defaults: `mcp__qmd__query` com `limit: 5`, `minScore: 0.5`, `intent` sempre presente, `collections` explícito. Para abrir trechos longos em seguida, `mcp__qmd__get` com `file.md:<ini>:<qtd>` (ex.: `file.md:100:200` = 200 linhas a partir da 100; `file.md:100-300` não existe) — nunca `Read` integral em arquivos `raw/` > 1000 linhas (Revista Espírita por ano, Livro dos Médiuns, etc.).

- **Pergunta + resposta literais do Kardec** (LE): query em collection `raw` pela pergunta e resposta dos Espíritos. Se a resposta >300 palavras, aplicar elipses `(...)` em trechos não-essenciais, mantendo núcleo doutrinário.
- **Citação integral** (ESE/LM/C&I): query em `raw` pela passagem referenciada.
- **"Para meditar"**: query em `wiki/sinteses/parabolas-de-jesus`, `wiki/personalidades/`, e `raw/` (Novo Testamento, C&I, André Luiz, Léon Denis, Chico Xavier) buscando ilustração pertinente ao tema. Selecionar 1-3 candidatos — apenas título + referência, nunca texto integral.

### Passo 4 — Propor outline ao usuário

**Gate de aprovação: nada em `slides/` pode ser escrito antes do usuário aprovar este outline.** Em plan mode, isso é o `EnterPlanMode`; em auto mode, é uma pausa explícita pedindo OK antes de invocar o scaffold do Passo 5.

Apresentar o deck completo em texto para crítica do usuário. O outline deve **refletir o ângulo escolhido no Passo 2**: uma palestra **Didática** puxa mais glosas e exemplos entre as citações; uma de **Problematização** abre com a tese corrente a contestar (não com pergunta neutra) e organiza as partes em torno do contraste; um **Q&A puro** segue a ordem das questões/itens da obra-base sem desvio, com mínimo de glosa.

- **Capa** (título, obra+range, data, casa)
- **Partes temáticas** com Q&A já preenchido (perguntas literais + trechos de resposta com elipses quando longas) — estrutura aberta a reordenação/corte pelo usuário no texto livre
- **Síntese final** (3-5 bullets rascunho)

Em paralelo, uma chamada `AskUserQuestion` com 4 perguntas para as escolhas discretas (cada uma com 2-4 opções):

- **Título da palestra** — gerar 3 candidatos, **cada um de um padrão diferente** de `convencoes-titulos-slides.md` (palavra de Jesus/Kardec verbatim · cena + tese · afirmação contestável), até ~12 palavras. **Nenhum candidato pode ser o H1 da página wiki** — esse é o título de índice, e é o defeito que esta pergunta existe para evitar. Usuário escolhe 1 ou dá o seu via "Other".
- **Pergunta de abertura** — gerar 3 candidatos (**5-15 palavras**, uma frase só, retóricos, ângulos diferentes). Cada um precisa satisfazer A, B ou C **sem** estourar o orçamento: a âncora concreta vai no subtítulo do slide, não dentro da frase da pergunta. Usuário escolhe 1 ou pede outra via "Other".
- **Para meditar** — listar 2-4 candidatos selecionados no Passo 3 (parábola evangélica, caso de C&I, personalidade de André Luiz, página de `wiki/personalidades/`). Apenas título + referência, nunca texto integral.
- **Encerramento** — citação consolidadora (Jesus/Kardec/Pentateuco) / convite à ação (chamada prática à reforma íntima) / sem encerramento (síntese fecha a palestra).

#### Passo 4a — Refutação dos candidatos (antes do `AskUserQuestion`)

Os candidatos a **título** e a **pergunta** passam por refutação antes de chegar ao usuário. Ele vê só os sobreviventes — a triagem não gasta decisão dele.

**(i) Refutação mecânica — script, grátis.** Rodar sobre os candidatos gerados:

```bash
uv run python .claude/skills/slides/scripts/validate_candidates.py \
  --tipo titulo --wiki-page <caminho-wiki> --exigir-padroes-distintos \
  --candidato "<texto>:verbatim" \
  --candidato "<texto>:cena-tese" \
  --candidato "<texto>:afirmacao"

uv run python .claude/skills/slides/scripts/validate_candidates.py \
  --tipo pergunta [--contexto-secao "<section header que precede>"] \
  --candidato "<texto>" --candidato "<texto>" --candidato "<texto>"
```

Sai JSON com `falhas` (bloqueiam) e `avisos` (não bloqueiam); exit 1 se houver reprovado. **Regerar os reprovados e rodar de novo** — no máximo 2 rodadas; se na terceira ainda cair, levar o melhor ao usuário com a falha declarada, em vez de insistir. O mesmo script serve para os títulos de parte (`--tipo secao`) no Passo 6.

Aprovado no script significa **"sem defeito mecânico"**, não "bom" — os limites estão no docstring do script (nominalização de 7+ palavras escapa).

**(ii) Auto-refutação semântica — só o que o script não decide.** Para cada candidato sobrevivente, responder às três perguntas abaixo e **descartar em silêncio** quem falhar (regerar no lugar). Não trazer esse raciocínio para o usuário: é trabalho interno, não relatório.

- **Rótulo ou afirmação?** O título nomeia um tópico ("A causa que escapa ao olhar terreno") ou afirma algo com que a plateia pode discordar ("Ninguém é irrecuperável")? Se um ouvinte não consegue nem concordar nem discordar, é rótulo — descartar.
- **É intercambiável?** Se esta pergunta pudesse preceder qualquer outra citação do mesmo tema sem mudar de sentido, ela não nasceu do texto — descartar (antipadrão explícito da rule socrática).
- **Sobrevive ao "e daí?"** Dito em voz alta na abertura, isso faz alguém querer ouvir o próximo slide, ou é decorativo? Teaser sentimental morre aqui.

Se depois da refutação sobrar **menos de 2** candidatos para uma pergunta, gerar mais — `AskUserQuestion` precisa de pelo menos 2 opções, e oferecer um candidato fraco só para preencher a lista derrota o propósito do passo.

Aguardar validação do outline em texto **e** respostas das 4 perguntas. Sem o "OK" explícito do usuário ao outline (e sem as 4 escolhas discretas resolvidas), não invocar o scaffold do Passo 5 — nenhum arquivo em `slides/` pode ser criado ou tocado antes disso. Em seguida, prosseguir para a fase de geração.

## Fase de geração (pós-aprovação)

### Passo 5 — Scaffold determinístico

```bash
uv run python .claude/skills/slides/scripts/scaffold_deck.py <caminho-wiki> \
  --date <YYYY-MM-DD> [--casa "<nome da casa>"] \
  --titulo "<título aprovado no Passo 4>" \
  --duracao <30|45|60|90> \
  --audiencia <iniciantes|regulares|evangelizadores|misto> \
  --interacao <sem|retorica|discussao> \
  [--out slides/<slug>/deck.md]
```

`--titulo` é o título escolhido no Passo 4. **Sempre passar**: sem ele o deck herda o H1 da página wiki (o que é aceitável quando o H1 é o nome do capítulo da Codificação, mas a escolha deve ser explícita). O slug do diretório continua vindo da página wiki (curto e estável), não do título.

Os flags `--duracao`, `--audiencia`, `--interacao` vêm das respostas do Passo 2. Duração e audiência são metadados que o modelo usa para calibrar densidade no Passo 6; `interacao` é estrutural e altera o scaffold.

O script emite um esqueleto Marp com:

1. **Capa**: título + nome completo da obra com range (ex: `O Livro dos Espíritos · q. 674–685`) + autor + data + casa
2. **Abertura**: slide com TODO para pergunta socrática
3. **Partes** — cada seção `##` do wiki que contenha blockquotes vira uma parte, com section header `<!-- _class: section -->` de transição
4. **Q&A** — para citações LE, par pergunta+resposta; para outras obras, slide único de citação expandida
5. **Interação com plateia** (se `--interacao` != `sem`) — inserida antes de "Para meditar". `retorica` → 1 slide com TODO de pergunta retórica; `discussao` → section header "Pausa para conversa" + slide convidando comentários.
6. **Para meditar** — slide de parábola/caso/personalidade
7. **Síntese** — section header + slide de bullets
8. **Encerramento** — citação consolidadora opcional

TODOs a preencher ficam marcados como `*<!-- skill: ... -->*` em itálico.

### Passo 6 — Refinar o deck.md

Substituir todos os `<!-- skill: ... -->` com o conteúdo aprovado no Passo 4 e calibrar densidade pelos metadados do Passo 2:

- **Títulos das partes** — **obrigatório**, não opcional: cada `<!-- skill: OBRIGATÓRIO ... -->` de section header traz o heading da wiki como matéria-prima, não como título. Nome de subtítulo da Codificação é bem-vindo; heading estrutural da wiki, não. Senão, escrever como afirmação contestável ou cena (≤8 palavras), conforme `convencoes-titulos-slides.md`. Manter um heading `##` da wiki é achado de lint (`secao_herdada`)
- **Pergunta de abertura** — opção escolhida no AskUserQuestion do Passo 4
- **Perguntas e respostas literais do LE** (com elipses quando longas) — quantidade calibrada por `duracao` (30min ≈ 3-5 pares; 45min ≈ 6-8; 60min ≈ 8-12; 90min ≈ 12-15)
- **Glosa / explicação** — calibrada por `audiencia`: iniciantes pedem mais paráfrase em linguagem corrente, regulares aceitam citação seca, evangelizadores recebem ganchos para a prática de evangelização
- **Slide de interação** (se inserido pelo scaffold) — preencher a pergunta retórica ou o convite à plateia
- **Título + referência da parábola/caso/personalidade** escolhida no AskUserQuestion (sem texto integral)
- **Síntese** (3-5 bullets)
- **Encerramento** — conforme escolha do AskUserQuestion: preencher slide de citação consolidadora, substituir por slide de convite à ação, ou remover o slide

**Não inserir slides em branco** (`<!-- _class: blank -->`). Transições são feitas com `<!-- _class: section -->`.

### Passo 6b — Imagens (se o dossiê do `/palestra` tem iconografia)

```bash
uv run python .claude/skills/slides/scripts/colocar_imagem.py <dados.json>                                  # lista momentos e candidatos
uv run python .claude/skills/slides/scripts/colocar_imagem.py <dados.json> --deck slides/<slug> --pegar 1.2  # baixa, reduz, credita
```

Mostrar a lista e **deixar o palestrante escolher**. O script imprime as duas linhas Marp; colá-las no slide do momento, nunca em slide `.pergunta`. Critérios em `convencoes-imagens.md`.

### Passo 7 — Build PPTX + PDF + roteiro

```bash
uv run python .claude/skills/slides/scripts/build_deck.py slides/<slug>/deck.md
```

Escreve em `slides/<slug>/build/`: `deck.pptx` (slides como imagem — fiel, para projetar), `deck.pdf`, `deck-roteiro.pdf` (+ `.html`) e `deck-editavel.pptx` (texto editável via `--pptx-editable` + LibreOffice; experimental — pode deslocar imagem ou quebrar linha de citação em itálico; letra espaçada vira letras soltas). Sem `soffice`, o editável é pulado com aviso; `--no-editable` desliga.

O **roteiro** é o plano B analógico para quando não houver modo apresentador (laptop da casa espírita, projetor só espelhando). Impressão em escala de cinza: só preto, sem fundo colorido.

- **No topo, "cola"**: um quadro só com as partes, ☐ e minuto-alvo. Sem quebra de página; alertas e opcionais não se repetem ali (ficam destacados no lugar; repetir alongava o papel).
- **Logo abaixo**: uma linha por slide e, abaixo, só as notas do apresentador. Pergunta e resposta do LE viram uma linha ("LE q. 734"); slides seguidos sem nota viram um intervalo ("42–44").

Não reproduz o texto dos slides: serve para consultar datas, números e referências faladas, não para ler.

- **Minuto-alvo**: estimativa pela duração do deck (`N min` no comentário de metadados do scaffold, ou `--duracao`; sem nenhum dos dois, 45 min), com peso maior para slide com nota longa. Para fixar à mão, `<!-- tempo: 14 -->` no slide de seção.
- **Ao escrever notas**: começar a linha com `ATENÇÃO` ou `Cuidado:` põe o alerta em negrito; "se houver tempo", "só se alguém perguntar", "opcional" ou "se couber" marcam fala dispensável com ◇; `Imagem:` é bastidor e não sai no papel.
- As listas que fazem essas marcações ficam no topo de `roteiro.py`.
- Só o roteiro: `--formats roteiro`.
- O PDF precisa de Chrome (`CHROME_PATH`); sem ele, sai só o HTML para imprimir pelo navegador.

### Passo 8 — Reportar

- Caminho do `deck.md` (versionado)
- Caminhos de `build/deck.pptx`, `build/deck-editavel.pptx`, `build/deck.pdf` e `build/deck-roteiro.pdf` (gitignored)
- **O `deck.md` é a versão que vale**: edição feita no PowerPoint não volta ao markdown e se perde no próximo build. Mudança de texto → editar o `deck.md` e rebuildar; o `deck-editavel.pptx` é para retoque de última hora ou quando a casa espírita pedir o arquivo.

### Depois da palestra — devolver à wiki

O que a preparação descobriu não pode ficar preso no deck. Quando o usuário voltar ao tema depois de falar, oferecer, em uma linha cada: casos e recortes novos que cabem na página-semente; perguntas da plateia que merecem página em `wiki/questoes/`; aprofundamento que surgiu. Escrever só o que ele escolher, como `status: rascunho`, com a citação conferida, e registrar em `catalogo.md` + `log.md`. Modelo: a Lei de Destruição (out/2026).

## Regras

- **Densidade e glosa**: seguir `convencoes-slides.md` (obra por extenso nas atribuições; glosa em bullets de 2-4 palavras).
- **Imagens**: seguir `convencoes-imagens.md`; candidatos vêm da seção "Sugestões de imagem" do dossiê `/palestra`, e o usuário escolhe no Passo 6.
- **Não tocar `wiki/`** durante a geração (`slides/` fica fora do build do Quartz).
