# Roadmap — IsAbel Wiki Espírita

> Estratégia e pendências abertas, organizadas por eixo (não por cronologia). Itens **concluídos** saem do corpo e viram uma linha no apêndice [Concluído](#concluído) — o detalhe vive no git e, quando é lição que precisa sobreviver, numa rule ou memória.
> **Números operacionais vêm de script** (o comando fica ao lado) e não são congelados aqui: medição velha no ROADMAP envelhece em silêncio.
> A numeração das seções é estável — código, testes e skills referenciam `§5`, `§10.3`, `§11`, `§12`.
> Última revisão: 2027-01-01. Nesta revisão cada item aberto foi implementado ou tem um **Motivo** para não ser feito agora.

---

## Prioridades

O que dependia só de código foi feito em 2026-12-25 e 2027-01-01. O que resta depende de uma pessoa:

1. **★ Conferir uma amostra e promover os rascunhos** (§5) — é o que destrava o resto: enquanto a fila não baixa, conteúdo novo só a aumenta.
2. **Escolher a próxima obra** (§1.1) e o próximo bloco do LE (§3) — as escolhas são editoriais; a escrita vem depois.
3. **Testar com gente e aparelho** (§2, §7) — leitor de tela, celular e projetor.
4. **Divulgar** (§7) — enviar o sitemap aos buscadores e as mensagens já redigidas; depois, revisar o piloto do Instagram.

---

## 1. Cobertura de fontes

### 1.1 Obras a ingerir

Esta seção é **estratégia** (qual autor priorizar e por quê). O estado factual vive fora daqui:
- **Fila de ingestão** (obra em `raw/` sem página em `wiki/obras/`) → `uv run python scripts/list_pending_ingest.py`.
- **Fila de aquisição** (obra ainda não em `raw/`) → `tracking/` (FEB, CEAK, triagem de direitos).

Pentateuco, Kardec complementar e Novo Testamento estão fechados.

**Motivo comum dos ingests abertos (todos os itens abaixo):** o `/ingest` só escreve depois que o Gabriel aprova o plano (nível, conceitos, divergências), e cada obra gera páginas em rascunho, que já são 212 em 2027-01-01. Primeiro baixar a fila (§5). Ordem de prioridade:

- [ ] **Nível 3 sem obra-âncora, com raw disponível** — **Gabriel Delanne** (discípulo direto de Kardec) e **Cairbar Schutel**; os títulos já estão em `.md`. Definition of done: ≥1 obra-âncora por autor.
- [ ] **Nível 3 parciais** — André Luiz (títulos restantes da série) e Yvonne Pereira.
- [ ] **Pesquisa psíquica — Flammarion**: faltam *A Pluralidade dos Mundos Habitados* e *O Desconhecido e os Problemas Psíquicos*. As páginas já ingeridas trazem a ressalva de que não têm autoridade doutrinária.
- [ ] **Pesquisa psíquica — Bozzano**: ~54 títulos; definir 1–3 prioritários antes de qualquer ingest (fenomenologia metapsíquica, frequentemente neutra quanto à reencarnação).
- [ ] **Nível 3 sem obra-âncora e sem raw** — **Martins Peralva** e **Eurípedes Barsanulfo**. **Motivo:** não há texto para ingerir; falta adquirir as obras.

### 1.3 Pipeline e processos

Sem item aberto. O caminho único de áudio e vídeo está em `.claude/regras/scripts.md`. **Manifest de lotes longos: não fazer** — os conversores e downloads já pulam a saída existente; um manifest seria um segundo registro do mesmo fato, sujeito a discordar do disco.

---

## 2. Experiência do leitor público

- [~] **Acessibilidade para leitores de tela** — landmarks, `role="note"` nos avisos, `aria-live` no tamanho de letra, `title` nos vídeos e check `alt_text` entregues. Falta validar com VoiceOver e NVDA. **Motivo:** o teste é ouvir a página; código não o substitui.
- [~] **Tags `tema/*`** — os 12 valores foram auditados em 2026-12-25 e ficam: nenhum par coincide em mais de 45% das páginas, e `obsessao` é tag livre, dentro de `tema/mediunidade` só em parte. As 5 páginas acima do teto de 3 foram corrigidas, e 2 marcações sem apoio no texto, retiradas. Falta reler as demais marcações fracas. **Motivo:** contar palavras não decide (parábola fala de Jesus sem nomeá-lo); fazer ao tocar cada página.

- [ ] **E-mail `contato@isabel.wiki.br`** — em 2027-01-01 o domínio já aponta para um serviço de encaminhamento (ImprovMX). Falta mandar uma mensagem de teste e ver se chega. **Motivo:** só o Gabriel vê a caixa de destino.
- **Prefácio de *O Céu e o Inferno*: não publicar por ora** — as demais partes fora dos capítulos já têm página; esta é da tradução sem autorização registrada (§8), e não convém publicar mais texto dela antes da resposta. Uma citação fica sem link.
- [ ] **Novo desenho: ver leitores usando** — pedir a duas ou três pessoas idosas que achem uma resposta e aumentem a letra, sem ajuda. **Motivo:** foi conferido só em navegador de computador e em simulação de celular.

---

## 3. Conteúdo de síntese e estudo

`questoes/` e `sinteses/` são as categorias mais valiosas para o leitor e as menos povoadas.

**Motivo comum dos itens abertos (todos os itens abaixo):** são páginas doutrinárias novas; sínteses passam pelo Gabriel antes de publicar, e cada uma entra como rascunho na fila do §5. A ordem de escrita é escolha editorial.

- [ ] **Questões-chave dos blocos sub-cobertos do LE** — números atuais em `/stats`. Piores blocos em 2026-12-25: **301–400** (volta à vida corporal, q. 330–399), **401–500** (emancipação da alma, q. 400–455; intervenção dos Espíritos, q. 456–557) e **501–600** (intervenção; ocupações e missões, q. 558–584).
- [ ] **Aprofundamentos dos conceitos centrais** — candidatos por PageRank e massa de vocabulário: `progresso-espiritual`, `livre-arbitrio`, `perispirito`, `caridade`, `atributos-de-deus` (LE Parte 1 + ESE I–III), `lugar-do-homem-na-criacao` (LE q. 132–144, Gênese XI), `morte-corporal-e-passagem` (LE q. 154–165, C&I 1ª parte III).
- [ ] **Sínteses panorâmicas** — `cristo-na-doutrina` (Guia, Modelo e Governador da Terra: ESE, Gênese XV, C&I) e `serie-andre-luiz` (arco dos 16 livros, ordem de leitura).
- [ ] **Sínteses comparativas e quadros** — o mesmo tema através das obras (ex.: "Obsessão de Kardec a Philomeno de Miranda").

**Perguntas frequentes: não fazer página à parte** — `wiki/questoes/index` e o bloco de perguntas da home já cumprem esse papel; as perguntas novas entram em `questoes/`.

---

## 4. Cross-references enriquecidas

Sem item aberto. O que ficou de fora, e por quê:

- **Zerar os links sem volta: não fazer.** `scripts/lacunas.py links --de X --para Y` lista os pares, e são centenas (personalidade → conceito, obra → obra). O site já mostra em cada página quem aponta para ela; escrever à mão a volta de todos encheria as páginas de listas. As voltas das epístolas foram feitas onde o versículo sustenta o conceito.
- **Hub pages por tema: não fazer.** As trilhas (Mediunidade, Leis Morais) e os "Temas centrais" da home já agregam; um hub repetiria a lista.

---

## 5. Qualidade e automação

### Princípio das 3 camadas (fixado 2026-07-14)

| Camada | Quem | Quando | Custo |
|---|---|---|---|
| **0 — código** | `lint_wiki.py` | CI, **todo push** | grátis, instantâneo, é gate |
| **1 — LLM** | `/critica` · `/autocritica` | em lotes, com teto | caro |
| **2 — humano** | Gabriel | fila do §11 | **o recurso mais escasso do projeto** |

**A regra:** todo achado é **produzido** pela camada mais barata capaz de produzi-lo e **consumido** pela camada mais barata capaz de resolvê-lo. O modo de falha é o trabalho vazar para baixo — achado que nasce na camada errada e desce até o humano. Ao propor automação nova, a primeira pergunta é: *isto é decidível por código?* Se for, é lint, não prompt.

### ★ Fechar o §11 sem transformar o Gabriel em revisor de fila

A tentativa de julho (`/preparo`: dossiê HTML e contenção automática) foi abandonada porque mantinha ~100 decisões item a item. A lição ficou: o que resolve é ter **menos decisões**, não uma fila mais bonita. A auditoria de dez/2026 e as decisões por classe de 2026-12-25 (cabeçalho do §11) fecharam quase tudo. Falta:

- [ ] **★ Conferir por amostra e promover** — os itens fechados pela auditoria foram resolvidos pelo Claude, não por pessoa, e promover tira o aviso de rascunho do site. São 64 páginas em 2027-01-01 (`dreno.py promover --dry-run`). Amostra sorteada, para ler só 6: `aprofundamentos/aborto`, `aprofundamentos/expiacao-e-arrependimento`, `aprofundamentos/sofrimento-em-joanna-de-angelis`, `conceitos/parabola-das-dez-virgens`, `conceitos/proibicao-de-evocar-os-mortos`, `sinteses/possessos-de-morzine`. Se estiverem boas, rodar o `/dreno`. **Os `[x]` só podem ser arquivados depois da promoção**: sem eles, o `/dreno` lê a página como "rastro perdido". **Motivo:** é a revisão humana; se o Claude a fizesse, a promoção perderia o sentido.
- [ ] **Tirar o §11 do ROADMAP** — a fila em arquivo de dados (`data/diferidos.json` ou frontmatter) elimina o parse frágil de markdown. **Motivo:** depende da promoção; migrar antes levaria ~100 itens que vão sumir.

**Hook que mostra o item aberto ao tocar a página: não fazer** — não resta item aberto. Reabrir só se a fila voltar a crescer.

### Itens

- [ ] **`/critica`: medir a taxa de diferimento num lote pequeno** antes de voltar a rodá-la em escala. Era 92% em jul/2026; desde então o prompt perdeu o que o lint já faz, e o escopo ganhou `--suspeita` (triagem grátis) e `touch` (conserto pequeno não devolve a página à fila). **Motivo:** o lote roda vários agentes, gasta token e abre diferidos; começar depois da promoção. O sinal DECAY (fonte nova que a página não cita) também espera: só tem uso quando houver ingest novo.

**Checar por código se o trecho citado *sustenta* a afirmação: não fazer.** As âncoras por questão dão o texto certo a comparar, mas decidir se ele sustenta a frase é leitura. O teste por vocabulário, na auditoria de dezembro, leu 813 frases suspeitas para achar 1 erro. Segue com a `/critica` (eixo 2).

Relatórios externos sobre LLM-Wiki: o que foi aproveitado e rejeitado está em `docs/avaliacao-arquiteturas-externas.md`; consultar antes de rediscutir.

---

## 6. Busca e navegação avançada

Motor: MiniSearch (`quartz-overrides/components/scripts/busca.ts`), com as palavras do leitor no campo `buscas:` de cada página (`scripts/gerar_buscas.py`) e o texto por seção, para abrir no trecho (`quartz-overrides/plugins/emitters/indiceBusca.ts`). Consulta que decepcionar entra em `data/busca-casos.json`; `scripts/testar_busca.mjs` confere no deploy.

Cada questão e item de Kardec tem as suas palavras do leitor (`data/buscas-trechos.json`, `gerar_buscas.py --gerar-trechos`); ao digitar, aparecem buscas que completam a frase; quando a consulta é o assunto de uma página ativa, a definição com a citação de Kardec aparece no primeiro resultado. Sem item aberto. O que ficou de fora, e por quê:

- **Definição em destaque em mais páginas: não fazer em lote.** Só ~40 páginas têm, na abertura, definição curta com citação de Kardec. As outras citam mais adiante ou outro autor; completar é editar a doutrina de cada uma, e isso se faz ao tocar a página.
- **Aprender com o uso**: registrar de forma anônima as buscas sem clique. **Motivo para não fazer:** pede serviço externo, e a página Sobre promete que o site não conta visitas; só com decisão do Gabriel.
- **Indexar por seção no MiniSearch: não fazer.** Medido em 2026-12-29: não melhora a ordem e custa mais que o dobro para indexar; o trecho é escolhido depois, nas 30 melhores páginas.

- **Índice por conceito-raiz** (Deus > Leis Divinas > …): não fazer. As trilhas, os temas da home e a busca já levam ao assunto; seria mais uma lista a manter.

---

## 7. Ferramentas de estudo e difusão

### Divulgação (decidida em 2026-12-29)

Quem pergunta a um assistente de IA, pesquisa na web ou navega no Instagram deve chegar às páginas da wiki. **Nada é publicado no Instagram sem aprovação do Gabriel.**

**Ser encontrada por buscadores e assistentes.** Feito no código: `robots.txt` (busca e treinamento liberados), endereço canônico, dados estruturados e `llms.txt`, conferidos no deploy. Falta:

- [ ] **Cadastrar o domínio** — em 2027-01-01 o domínio já tem duas verificações do Google. Falta confirmar que o sitemap (`https://isabel.wiki.br/sitemap.xml`) foi enviado no Search Console e cadastrar no Bing Webmaster Tools, que importa do Google. **Motivo:** depende das contas do Gabriel. É o item de maior efeito: o site ainda não aparece nem quando se busca pelo nome.
- [ ] **Links de outros sites** — casas espíritas, federativas, canais e blogs. A mensagem está pronta em `docs/divulgacao.md`. **Motivo:** quem envia é o Gabriel.
- [ ] **Medir de novo** — as 20 perguntas e a primeira medição (0 de 6, só na busca do Claude) estão em `docs/divulgacao.md`. **Motivo:** repetir antes de um a dois meses do envio do sitemap só mostraria zero; e ChatGPT, Gemini e Perplexity pedem as contas do Gabriel.
- **MCP em espera** — só alcança quem instala o conector e exige hospedagem. Reabrir se houver interesse; o diferencial seria conferir citação de Kardec. Plugin ou GPT próprio: não fazer antes disso.

**Instagram (@isabel.wiki.br).** Carrossel com visual de página de livro, sem imagem gerada por IA; todo post avisa do uso de IA e aponta para uma página do site com os links citados. Só páginas ativas; obra protegida, só citação curta com autor e médium. Cada lote fica em `instagram/`; `scripts/gerar_posts.py` confere as citações e monta as imagens; `wiki/instagram.md` é a página do link da bio.

- [ ] **Piloto** — 2 semanas, 3 posts por semana, publicados à mão. Post de Ano Novo (`instagram/2027-01-ano-novo`) publicado. Semana 1 (`instagram/2027-01-piloto-1`) montada, falta a revisão do Gabriel. O post de apresentação ("O que é a IsAbel?", `instagram/2027-01-apresentacao`) está pronto para ele avaliar se sai antes. **Motivo:** o Gabriel vai revisar com calma, depois do site; a semana 2 vem depois, com os ajustes de tom e formato.
- [ ] **Ritmo diário** — depois do piloto: 3 perguntas, 2 conceitos, 1 ensino de Jesus e 1 autor ou obra por semana, aprovados de uma vez. Como há só 10 questões ativas, parte das perguntas sai de conceitos (campo `buscas:`). **Motivo:** o tom e o formato saem do piloto; montar semanas antes dele seria refazê-las.
- [ ] **Publicação automática** — tarefa diária no GitHub Actions, pela API oficial, só com o aprovado; dia sem aprovação fica sem post. Pede aplicativo na Meta, imagens JPEG em endereço público, rótulo de IA (`is_ai_generated`), texto alternativo e renovação do token (60 dias) com aviso de falha. **Motivo:** só vale automatizar o formato que o piloto confirmar.
- **Comentários** — abertos; o Gabriel responde uma vez por semana. Nenhuma resposta é enviada por IA.

### Ferramentas

- [ ] **Visualização dos elementos gerais do Universo em rascunho** — `static/viz/elementos-gerais-do-universo/`, embutida em `wiki/aprofundamentos/elementos-gerais-do-universo`; design em `docs/visualizacao-elementos-gerais.md`. Para promover: testar em celular e projetor, revisar as regras de fidelidade (§5 do doc) e as 8 cenas; então tirar o `[!warning] Em rascunho` da página e o status do doc. **Motivo:** pede os aparelhos e a revisão doutrinária do Gabriel.
- **`check_mermaid_labels`: não fazer** — só 2 páginas têm diagrama; o check custaria mais que relê-las. Reabrir se passarem de ~10.
- **Em espera, até alguém pedir:** export temático (PDF/EPUB de um conjunto de páginas) e flashcards a partir de `questoes/` (Anki).

---

## 8. Governança e direitos autorais

Política de citação, aviso ao leitor, `direitos:` e exclusão de `raw/` do build estão entregues (ver [Concluído](#concluído)).

- [ ] **Tradução de *O Céu e o Inferno*** — o site publica na íntegra a tradução de Maria Leonor Loureiro (IPEAK), e não há autorização registrada. A consulta ao IPEAK está redigida em `docs/divulgacao.md`; com a resposta, registrar a permissão aqui e na página Sobre ou, se negada, trocar por tradução livre de direitos (conferindo as âncoras com `publish_pentateuco.py --check` e as aspas da wiki). **Motivo:** quem consulta é o Gabriel, e a decisão depende da resposta do IPEAK.

A marca `revisao_humana: AAAA-MM-DD` já aparece no rodapé, mas nenhuma página a tem ainda: só o Gabriel pode preenchê-la, ao revisar.

---

## 9. Eficiência de tokens no workflow

A auditoria de 2026-05 foi entregue; em 2026-09 as rules passaram a ser injetadas uma vez por sessão (`inject-rules.py`) e as rules e o CLAUDE.md foram enxugados (~78 → 31 KB). Sem item aberto:

- **Condensar os prompts do `palestra-dossie.js`: não fazer.** Medido em 2026-12-25 com `--stub`: 16 prompts no modo normal somam ~40 mil caracteres (fora página-semente e pré-busca), dos quais ~12 mil se repetem; o maior tem 7,5 mil. São ~3 mil tokens repetidos na rodada inteira. O custo está nas rodadas de leitura de cada agente.
- **Cortar mais `ingest`, `palestra` e `slides` (14–15 KB): não fazer por tamanho.** Cada uma carrega só quando chamada (~4 mil tokens) e o que resta é procedimento em uso. Encurtar quando um trecho deixar de valer.

---

## 10. Backlog operacional

Os números deste eixo saem de script; aqui fica só o que não tem outro lugar.

### 10.3 Esboços a escrever

Rascunhos do `/ingest` que precisam de **escrita**, não de promoção — o `/dreno` não os toca e os anota aqui (`dreno.py triagem` dá a lista do dia; `dreno.py anatomia` dá os baldes).

A lista não é copiada aqui porque envelhece: `uv run python .claude/skills/dreno/scripts/dreno.py triagem --limit 100` separa os esboços das candidatas a promoção. O `/dreno` anota abaixo só o que o script não vê (o que falta numa página que ele recusou).

**Motivo para seguirem abertos** (16 em 2026-12-25): são personalidades e uma obra sem citação. Metade são personagens da série André Luiz, a escrever a partir do livro; os outros são estudiosos sem biografia em `raw/`, e escrever sem fonte seria inventar.

---

## 11. Crítica profunda — itens diferidos a decisão humana

> Achados da `/critica` que exigem julgamento (não auto-corrigíveis). Relatórios: `reports/critica/<data>/`. Formato antigo (lote 2026-06-03): eixos `cit`/`edit`/`tag`; formato novo: `eixo N`.
>
> **Decisões por classe (2026-12-25):** (1) o template de página é **guia, não norma**: seção ausente ou extra não é achado; (2) o eixo `tag` virou lint (`check_unlinked_concept_mention`, taxonomia), então resíduo só de `tag` não fica na fila.
>
> **Não remover os loci LE q. 1009 e q. 1015–1019** — são as questões finais legítimas do LE (Kardec saltou o nº 1011); itens que os acusam de inexistentes são falso-positivo.

### Abertos

Nenhum.

### Fechados, aguardando promoção

> O `[x]` é o que autoriza o `/dreno` a promover a página: **não arquivar antes disso**. "Auditoria de afirmações falsas" = resolvido pelo Claude em dez/2026, sem revisão humana item a item. Conferir uma amostra antes de promover (§5).

- [x] **wiki/aprofundamentos/continuidade-do-principio-inteligente-ate-o-homem** (edit; 1) — classificação. · DECIDIDO pelo Gabriel em 2026-12-25: não é divergência; Kardec propõe as duas teorias, os Espíritos reforçam a primeira, sem certeza absoluta. Página refeita e movida de `divergencias/`.
- [x] **morte-de-ananias-e-safira** (edit,tag; 2) — enquadramento crítico-textual (Formgeschichte) co-igual à divergência doutrinária. · RESOLVIDO 2026-12-25 (pelo Claude; entra na amostra): a análise doutrinária passou a vir primeiro; a crítica textual virou nota auxiliar.
- [x] **unicidade-do-espirito** (tag; 1) — "individualidade" como termo central sem conceito (≠ `individuacao`). · NOTA 2026-06-17: sem alvo (individualidade não existe, ≠ individuacao); requer criar página ou decidir não-linkar — diferido. · RESOLVIDO 2026-12-25 (pelo Claude; entra na amostra): resíduo só de `tag`, sai da fila pela decisão por classe (2).
- [x] **wiki/conceitos/mundos-regeneradores** (eixo 3, 2026-06-10) — desdobramento 'transição da Terra a mundo regenerador' atribuído a 'muitos espíritas' sem âncora citável; opcional ancorar em Gênese cap. XVIII · evidência: Gênese cap. XVIII · relatório: reports/critica/2026-06-10-0949 · RESOLVIDO 2026-12-25 (pelo Claude; entra na amostra): ancorado em ESE, cap. III, item 19 e Gênese, cap. XVIII, itens 27–28.
- [x] **wiki/conceitos/principio-vital** (eixo 4, 2026-06-10) — prosa e tag pressupõem [[wiki/conceitos/fluido-vital]], que NÃO existe (data/terminologia.json registra o slug). Criar a página (distinção princípio vital vs. fluido vital — LE q. 70 comentário; Gênese cap. X item 19) ou remover o slug órfão · evidência: data/terminologia.json · relatório: reports/critica/2026-06-10-1017 · NOTA 2026-06-17: não há wikilink quebrado ("fluido vital" é prosa/tag livre, não [[link]]); requer decisão de criar página fluido-vital vs. manter tratado em principio-vital — diferido. · RESOLVIDO 2026-12-25 (pelo Claude; entra na amostra): fluido vital tratado em seção da própria página; `data/terminologia.json` aponta para ela.
- [x] **expiacao-e-arrependimento** (edit,tag; 2) — L96 atribui a *Gênese* uma citação que é de ESE. · **2026-12-22:** citação/edição resolvidas; resta só `tag`. · fechado em 2026-12-25: eixo `tag` virou lint.
- [x] **missao-de-kardec** (cit; 3) — aspa "A revelação espírita não foi feita só por intermédio de um homem…" — conferir locus (ESE Introd. II §49 / Gênese I,13). · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **sexualidade-em-emmanuel** (cit; 1) — tese "consciências livres" ancorada em LE q. 622 vs q. 843 / Lei de Liberdade. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **criacao-do-planeta-terra** (cit; 1) — blockquote "literal" de Gênese cap. X item 17 (princípio vital). · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **sexualidade-em-andre-luiz** (cit,edit,tag; 4) — ancoragem + "kardequiano/a" em 4 pontos (cruza §13). · **2026-12-22:** citação/edição resolvidas; resta só `tag`. · fechado em 2026-12-25: eixo `tag` virou lint.
- [x] **aborto** (edit; 1) — L170 ordem de palavras truncada ("moldura de Kardec ampla"). · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **dor-rigidez** (cit,edit; 3) — autoexame "Que fiz do orgulho e da vaidade?" atribuído a ESE cap. XVII / LE Conclusão. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **silencio-interior-o-ser-consciente** (cit,edit; 6) — comentário à q. 919 atribuído a Kardec (é Santo Agostinho) + 5 achados. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **sofrimento-em-joanna-de-angelis** (cit,edit; 2) — "agradecer pelas provas" ancorado em ESE cap. XIV vs cap. V/III. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **escolha-de-provas** (cit; 2) — aspa "literal" de LE q. 984–985 não casa. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **sexualidade-em-joanna-de-angelis** (cit,edit; 3) — tese clínica de Camazão ancorada em LE q. 155. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **fora-da-caridade-nao-ha-salvacao** (cit; 1) — range "LE q. 873–919" cruza cap. XI e XII. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **por-que-mediuns-falham** (edit; 1) — L150 rótulo de Otávio "(suicídio inconsciente)" diverge do corpo. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **decisoes-de-vida-e-providencia** (cit; 1) — Mt 6:33 atribuída a ESE cap. XXV. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **paternidade-como-missao** (cit; 3) — aspa "A semente mais fecunda é o exemplo" (ESE cap. XIV item 9). · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **por-que-a-acao-dos-espiritos-e-oculta** (cit; 4) — aspa "o mérito está na luta" (LE q. 843). · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **arrependimento-expiacao-e-reparacao** (cit; 1) — blockquotes "literais" divergem da tradução FEB citada em Fontes. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **o-que-devemos-pedir-na-prece** (edit; 1) — prece "pode verbalizar o desejo concreto" vs ESE cap. XXVII item 22. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **a-infancia-e-o-veu-da-inocencia** (edit; 1) — ênfase "sobretudo" atribuída a Kardec (q. 385). · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/questoes/alma-dos-animais** (cit,tag; 2) — "crueldade contra animais ofende Deus" (LE q. 750, q. 752). · **2026-12-22:** citação/edição resolvidas; resta só `tag`. · fechado em 2026-12-25: eixo `tag` virou lint.
- [x] **espiritos-e-as-leis-da-natureza** (cit,edit; 2) — "morte tem momento fixado" simplifica demais q. 853. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **o-que-e-deus** (cit,tag; 3) — "sete atributos clássicos listados na q. 13". · **2026-12-22:** citação/edição resolvidas; resta só `tag`. · fechado em 2026-12-25: eixo `tag` virou lint.
- [x] **veracidade-das-mensagens-psicografadas** (cit,edit; 2) — atribuição do "Controle Universal do Ensino dos Espíritos". · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **parabolas-de-jesus** (cit,edit; 3) — tesouro escondido/pérola atribuída a ESE cap. XVI. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **lar-como-fortaleza** (cit,tag; 2) — aspa ESE cap. XXVII item 9 (vs cap. XXVIII item 5). · **2026-12-22:** citação/edição resolvidas; resta só `tag`. · fechado em 2026-12-25: eixo `tag` virou lint.
- [x] **possessos-de-morzine** (cit; 1) — três graus "estabelecidos com clareza programática" pelo artigo dez/1862. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **serie-psicologica-joanna-de-angelis** (cit; 1) — "(LE q. 540)" como locus do "princípio inteligente". · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **sermao-do-monte-em-emmanuel** (edit; 1) — "Quatro capítulos a articular" mas lista sete. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **oracoes-do-canal-espiritualidade-e-vida** (edit; 1) — "Catálogo (18 peças)" mas 1ª entrada é palestra, não oração. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **sermao-do-monte** (cit; 2) — ESE cap. XVII item 3 vs cap. XV item 3. · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/erraticidade** (eixo 2, 2026-06-10) — função 'auxiliar encarnados como protetor/guia' atribuída a (LE, q. 229), que trata da retenção das más paixões; locus real é q. 226 (missões) / q. 489 ss. (Espíritos protetores) · evidência: cite.py LE q. 229 (livro-dos-espiritos.md:984-985) · relatório: reports/critica/2026-06-10-0938 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/erraticidade** (eixo 3, 2026-06-10) — faltam seções 'Desdobramentos' e 'Divergências' do template de conceito · evidência: convencoes-frontmatter.md · relatório: reports/critica/2026-06-10-0938 · fechado em 2026-12-25: o template é guia, não norma.
- [x] **wiki/conceitos/evocacao** (eixo 2, 2026-06-10) — 'Qualquer Espírito acode' + frase entre aspas atribuída a (LM, item 272), que trata da dificuldade das evocações; item 282 (2ª-3ª) condiciona e lista Espíritos que NUNCA podem comunicar-se · evidência: cite.py LM item 272 vs 282 (livro-dos-mediuns.md:7868-8175) · relatório: reports/critica/2026-06-10-0938 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/evocacao** (eixo 3, 2026-06-10) — faltam seções 'Desdobramentos' e 'Divergências' do template de conceito · evidência: convencoes-frontmatter.md · relatório: reports/critica/2026-06-10-0938 · fechado em 2026-12-25: o template é guia, não norma.
- [x] **wiki/conceitos/homem-de-bem** (eixo 2, 2026-06-10) — fórmula 'A perfeição moral consiste em praticar a lei de justiça, amor e caridade...' atribuída a (LE, q. 893), que trata da virtude mais meritória; a fórmula é da q. 918 · evidência: cite.py LE q. 893 vs q. 918 · relatório: reports/critica/2026-06-10-0938 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/homem-de-bem** (eixo 3, 2026-06-10) — paráfrases de (ESE, cap. XVII, item 3) apresentadas entre aspas como literais (linhas 21,25,27,29); locus correto, mas converter para literal ou de-quote · evidência: cite.py ESE cap. XVII item 3 · relatório: reports/critica/2026-06-10-0938 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/ligacao-espirito-corpo** (eixo 2, 2026-06-10) — afirma rompimento 'mais abrupto na morte violenta' (LE q. 155-162), INVERTENDO Kardec: na morte violenta o desligamento é mais LENTO e os laços mais tenazes (q. 162 nota, q. 165) · evidência: cite.py LE q. 162/165 · relatório: reports/critica/2026-06-10-0938 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/ligacao-espirito-corpo** (eixo 2, 2026-06-10) — emancipação da alma em sono/êxtase citada com (LM, 2ª parte, cap. VI), que trata de manifestações visuais; locus real é LE q. 400-455 (Da emancipação da alma) · evidência: cite.py LM 2ª parte cap. VI vs LE q. 400-455 · relatório: reports/critica/2026-06-10-0938 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/mundos-regeneradores** (eixo 2, 2026-06-10) — blockquote linha 23 (item 17) 'doenças/sofrimentos já são passado' INVERTE Kardec ('ainda sujeito às vicissitudes... ainda tem de suportar provas') · evidência: cite.py ESE cap. III item 17 · relatório: reports/critica/2026-06-10-0949 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/mundos-regeneradores** (eixo 2, 2026-06-10) — blockquote linha 27 (item 17) com frases inexistentes no ESE (grep zero): 'autoridade conquistada pela superioridade moral' etc. · evidência: cite.py ESE cap. III item 17 + grep · relatório: reports/critica/2026-06-10-0949 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-da-candeia-sob-o-alqueire** (eixo 2, 2026-06-10) — 'Espiritismo é candeia / responsabilidade dos espíritas' atribuído ao item 2 (versículo Lc 8:16-17); está nos itens 7 e 10 · evidência: cite.py ESE cap. XXIV itens 2,7,10 · relatório: reports/critica/2026-06-10-0949 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-da-candeia-sob-o-alqueire** (eixo 3, 2026-06-10) — blockquote linha 17 (Mt 5:15) usa 'velador' vs. 'candeeiro' da tradução Guillon/FEB (fonte declarada) · evidência: ESE cap. XXIV item 1 · relatório: reports/critica/2026-06-10-0949 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-da-candeia-sob-o-alqueire** (eixo 3, 2026-06-10) — blockquote linha 19 (Lc 8:16-17) com fraseado divergente da fonte ESE (Guillon/FEB) · evidência: ESE cap. XXIV item 2 · relatório: reports/critica/2026-06-10-0949 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-da-casa-sobre-a-rocha** (eixo 3, 2026-06-10) — estrutura fora do template de conceito ('Texto da parábola' extra; faltam Desdobramentos/Divergências) · evidência: convencoes-frontmatter.md · relatório: reports/critica/2026-06-10-0949 · fechado em 2026-12-25: o template é guia, não norma.
- [x] **wiki/conceitos/parabola-da-figueira-seca** (eixo 2, 2026-06-10) — 'A fé é a mãe da esperança e da caridade' entre aspas atribuída ao item 10 (que trata de médiuns); ideia é do item 11 mas não literal · evidência: cite.py ESE cap. XIX itens 10-11 · relatório: reports/critica/2026-06-10-0949 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-da-figueira-seca** (eixo 2, 2026-06-10) — 'montanhas = dificuldades/obstáculos' creditado aos itens 9-10; está no item 2, e 'fé como alavanca' no item 12 · evidência: cite.py ESE cap. XIX itens 2,9,10,12 · relatório: reports/critica/2026-06-10-0949 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-da-figueira-seca** (eixo 3, 2026-06-10) — conexão com parábola do semeador/festim de bodas apresentada como sendo de Kardec (item 9), mas é leitura do redator · evidência: cite.py ESE cap. XIX item 9 · relatório: reports/critica/2026-06-10-0949 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-da-figueira-seca** (eixo 3, 2026-06-10) — estrutura fora do template de conceito ('Texto da parábola' extra; falta Desdobramentos) · evidência: convencoes-frontmatter.md · relatório: reports/critica/2026-06-10-0949 · fechado em 2026-12-25: o template é guia, não norma.
- [x] **wiki/conceitos/parabola-dos-trabalhadores-da-ultima-hora** (eixo 3, 2026-06-10) — enquadramento 'recompensa proporcional ao esforço individual' (l.29) tensiona ESE cap. XX item 3 (últimos podem receber recompensa MAIOR por herdarem o labor dos predecessores); refinar · evidência: cite.py ESE cap. XX item 3 · relatório: reports/critica/2026-06-10-1001 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-dos-trabalhadores-da-ultima-hora** (eixo 3, 2026-06-10) — estrutura fora do template ('Texto da parábola' extra; faltam Desdobramentos/Divergências) · evidência: convencoes-frontmatter.md · relatório: reports/critica/2026-06-10-1001 · fechado em 2026-12-25: o template é guia, não norma.
- [x] **wiki/conceitos/penas-eternas** (eixo 3, 2026-06-10) — faltam 'Desdobramentos' e 'Divergências' do template (Divergências legitimamente ausente — página é a posição de Kardec) · evidência: convencoes-frontmatter.md · relatório: reports/critica/2026-06-10-1001 · fechado em 2026-12-25: o template é guia, não norma.
- [x] **wiki/conceitos/perfeicao-moral** (eixo 2, 2026-06-10) — blockquote de (LE, q. 893) l.17 não-literal ('Toda virtude tem seu mérito próprio' vs. 'Todas as virtudes têm seu mérito'); conformar à edição FEB/Guillon · evidência: cite.py LE q. 893 · relatório: reports/critica/2026-06-10-1001 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/perfeicao-moral** (eixo 2, 2026-06-10) — blockquote de (LE, q. 909) l.33 não-literal ('frequentemente, fazendo esforços muito insignificantes' vs. 'por vezes fazendo esforços bem pequenos') · evidência: cite.py LE q. 909 · relatório: reports/critica/2026-06-10-1001 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/perfeicao-moral** (eixo 3, 2026-06-10) — estrutura temática própria, sem 'Aplicação prática' nem 'Divergências' do template de conceito · evidência: convencoes-frontmatter.md · relatório: reports/critica/2026-06-10-1001 · fechado em 2026-12-25: o template é guia, não norma.
- [x] **wiki/conceitos/perturbacao** (eixo 2 / TOOLING — página CORRETA, não alterar, 2026-06-10) — cite.py não desambígua os dois 'cap. I' de C&I (1ª parte 'O futuro e o nada' vs. 2ª parte 'A passagem') e resolve sempre p/ a 1ª; as citações da página (2ª parte cap. I itens 4-15) batem com ceu-e-inferno.md:2295-2318. Risco: futuras auditorias 'corrigirem' loci corretos. Fix no resolve_locus de cite.py · evidência: ceu-e-inferno.md:2295-2318 · relatório: reports/critica/2026-06-10-1001 · fechado em 2026-12-25: `cite.py` já distingue a 1ª e a 2ª parte do C&I.
- [x] **wiki/conceitos/proibicao-de-evocar-os-mortos** (eixo 3, 2026-06-10) — sem heading 'Definição'; seção 'Na Viagem Espírita em 1862' no lugar de Desdobramentos/Divergências · evidência: convencoes-frontmatter.md · relatório: reports/critica/2026-06-10-1017 · fechado em 2026-12-25: o template é guia, não norma.
- [x] **wiki/conceitos/psicografia** (eixo 3, 2026-06-10) — 'Casos notáveis' no lugar de 'Desdobramentos'; avaliar realocar · evidência: convencoes-frontmatter.md · relatório: reports/critica/2026-06-10-1017 · fechado em 2026-12-25: o template é guia, não norma.
- [x] **wiki/conceitos/raca-adamica** (eixo 2, 2026-06-10) — blockquote l.23 (RE mar/1860) abre com frase 'Para nós é evidente que as raças primitivas...' inexistente no artigo (grep zero); só a 2ª metade ('Adão... há 6000 anos') é verbatim · evidência: revista-espirita/1860/03-marco.md:141-162 · relatório: reports/critica/2026-06-10-1017 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/raca-adamica** (eixo 2, 2026-06-10) — blockquote l.70 (A Caminho da Luz cap. 3) troca 'desolados' por 'angustiados' dentro de aspas · evidência: a-caminho-da-luz.md:120 · relatório: reports/critica/2026-06-10-1017 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/raca-adamica** (eixo 3 / possível DIVERGÊNCIA, 2026-06-10) — 'Desenvolvimento por Emmanuel' (origem em Capela, raça adâmica = raças brancas) vai além de Kardec, que NÃO racializa a raça adâmica (Gênese cap. XI item 39); avaliar seção Divergências/callout (nível 3 vs. Pentateuco) · slug sugerido: raca-adamica-identificacao-capela-emmanuel · evidência: Gênese cap. XI item 39 (genese.md:5460-5477) · relatório: reports/critica/2026-06-10-1017 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/resignacao** (eixo 2, 2026-06-10) — 'Bem-aventurados os aflitos, porque serão consolados' (Mt 5:4) mescla sujeito do ESE item 18 com predicado do item 1; fraseado composto inexistente · evidência: cite.py ESE cap. V itens 1,18 · relatório: reports/critica/2026-06-10-1037 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/separacao-e-reencontro** (eixo 2, 2026-06-10) — blockquote 'Os que se amaram se reencontram após a morte e se reconhecem' atribuído a (LE, q. 274-276) (hierarquia); locus real é q. 285, e a frase não é literal nem lá · evidência: cite.py LE q. 274-276,285 · relatório: reports/critica/2026-06-10-1037 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/separacao-e-reencontro** (eixo 2, 2026-06-10) — 'acompanhar/proteger como guia espiritual' ancorado em (LE, q. 284-285) (individualidade/reconhecimento); é doutrina dos Espíritos protetores (LE q. 489 ss.) · evidência: cite.py LE q. 284-285,489 · relatório: reports/critica/2026-06-10-1037 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/separacao-e-reencontro** (eixo 2, 2026-06-10) — grupos por simpatia + inversão pai/filho citados como (LE, q. 274-278); grupos é q. 278 e a inversão de laços é q. 205; remover q.274-276 · evidência: cite.py LE q. 278,205 · relatório: reports/critica/2026-06-10-1037 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/separacao-e-reencontro** (eixo 2, 2026-06-10) — 'reencarnar juntos para prosseguir relações anteriores' ancorado em (LE, q. 284-285); locus real é q. 205 · evidência: cite.py LE q. 284-285,205 · relatório: reports/critica/2026-06-10-1037 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/separacao-e-reencontro** (eixo 3, 2026-06-10) — Fontes resume range como 'cap. VI, q. 274-285'; após corrigir loci, refletir cap. IV q. 205 + cap. VI q. 278,285 · evidência: cite.py · relatório: reports/critica/2026-06-10-1037 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/vida-espirita** (eixo 3, 2026-06-10) — estrutura fora do template (headings próprios; faltam 'Ensino de Kardec', 'Desdobramentos', 'Aplicação prática', 'Divergências') · evidência: convencoes-frontmatter.md · relatório: reports/critica/2026-06-10-1037 · fechado em 2026-12-25: o template é guia, não norma.
- [x] **wiki/conceitos/vida-futura** (eixo 2, 2026-06-10) — 'A vida futura é a vida normal do Espírito...' citado como literal de (ESE, cap. II, item 2); deriva alterado do cap. XXIII item 8 ('vida espiritual'/'existência terrestre', não 'vida futura'/'vida corpórea') · evidência: cite.py ESE cap. II item 2 vs cap. XXIII item 8 · relatório: reports/critica/2026-06-10-1037 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/vida-futura** (eixo 2, 2026-06-10) — 'A vida corporal é necessária ao aperfeiçoamento... encarnação se reproduza' citado como literal de (ESE, cap. II, item 5); frase inexistente no ESE/LE (grep zero) · evidência: cite.py ESE cap. II item 5 + grep · relatório: reports/critica/2026-06-10-1037 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/vida-futura** (eixo 2, 2026-06-10) — 'Aquele que se considera apenas viajante de passagem...' citado como literal de (ESE, cap. II, item 3); frase inexistente; tese está no item 5 com outra formulação · evidência: cite.py ESE cap. II itens 3,5 + grep · relatório: reports/critica/2026-06-10-1037 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/evangelizacao-infantojuvenil** (eixo 2, 2026-06-10) — 'guiar os Espíritos que Deus lhes confiou para a vida terrestre' entre aspas como literal de (ESE, cap. XIV, item 9); ideia fiel mas frase não-literal (de-quote ou usar 'ponde todo o vosso amor em aproximar de Deus essa alma') · evidência: ESE cap. XIV item 9 (evangelho-segundo-o-espiritismo.md:2528-2567) · relatório: reports/critica/2026-06-10-1037 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/harmonia-das-esferas** (eixo 3, 2026-06-10) — 'harpa cósmica' e 'degraus harmônicos' entre aspas são cunhagem da página, não literal de Léon Denis ('imensa harpa', '320 degraus ou ondas harmônicas'); de-quote ou citar literal · evidência: o-grande-enigma.md:587,651 · relatório: reports/critica/2026-06-10-1053 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/morte** (eixo 2, 2026-06-10) — 'porta de entrada na vida, e não como a porta do nada' (C&I 1ª parte cap. II) — literal é 'a porta da vida' (sem 'de entrada'); 3 divergências da fonte · evidência: cite.py C&I cap. II item 7/10 · relatório: reports/critica/2026-06-10-1053 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/morte** (eixo 3, 2026-06-10) — typo 'não se aprende diante da morte' → 'não se apreende' (cap. 'Da apreensão diante da morte'); inverte o sentido · evidência: C&I cap. II · relatório: reports/critica/2026-06-10-1053 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-do-semeador** (eixo 2, 2026-06-10) — 'a condenação do egoísmo, da indiferença, do amor das riquezas e da vaidade' entre aspas atribuída a (ESE, cap. XVII, item 6); frase INEXISTENTE no ESE (grep zero) — citação fabricada · evidência: cite.py ESE cap. XVII item 6 + grep · relatório: reports/critica/2026-06-10-1053 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-do-semeador** (eixo 3, 2026-06-10) — estrutura com seções extras ('Texto da parábola', 'Na palestra de Carlos Mendonça'); sem 'Desdobramentos' · evidência: convencoes-frontmatter.md · relatório: reports/critica/2026-06-10-1053 · fechado em 2026-12-25: o template é guia, não norma.
- [x] **wiki/conceitos/potencias-da-alma** (eixo 2, 2026-06-10) — 'Querendo, o Espírito atua sobre a matéria...' entre aspas atribuída a (LE, q. 459), que trata da influência dos Espíritos nos pensamentos; tema é Gênese cap. XIV/RE jun/1868 · evidência: cite.py LE q. 459 · relatório: reports/critica/2026-06-10-1053 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/potencias-da-alma** (eixo 2, 2026-06-10) — 'a vontade cresce com o adiantamento moral' atribuída a (LE, q. 635), que trata de posições sociais; candidato é q. 872 ('força moral') · evidência: cite.py LE q. 635,872 · relatório: reports/critica/2026-06-10-1053 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/potencias-da-alma** (eixo 2, 2026-06-10) — 'a lei que Deus gravou no coração do homem' entre aspas como (LE, q. 621); q.621 diz só 'Na consciência'; a formulação é de Romanos 2:15/ESE · evidência: cite.py LE q. 621 · relatório: reports/critica/2026-06-10-1053 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/progresso-espiritual** (eixo 2, 2026-06-10) — 'uns avançaram mais depressa no livre exercício da vontade' (LE, q. 115); q.115 atribui o avanço à aceitação submissa das provas; complementar com q. 119 · evidência: cite.py LE q. 115,119 · relatório: reports/critica/2026-06-10-1053 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/progresso-espiritual** (eixo 3, 2026-06-10) — estrutura com cabeçalhos próprios; sem 'Ensino de Kardec'/'Aplicação prática'/'Divergências' · evidência: convencoes-frontmatter.md · relatório: reports/critica/2026-06-10-1053 · fechado em 2026-12-25: o template é guia, não norma.
- [x] **wiki/conceitos/verdadeiro-espirita** (eixo 2, 2026-06-10) — 'dá de si mesmo o mais formal desmentido' atribuída a (ESE, cap. XV, item 10); a frase é do cap. XXI item 10 (falsos profetas da erraticidade), contexto diverso; reancorar em cap. XV item 10 ('verdadeiro espírita = verdadeiro cristão') · evidência: cite.py ESE cap. XV vs XXI item 10 · relatório: reports/critica/2026-06-10-1114 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/verdadeiro-espirita** (eixo 2, 2026-06-10) — 'Fiz o bem que podia? Sacrifiquei algum interesse...' entre aspas como (LE, Conclusão, item III), que é polêmica contra materialismo; autoexame é q. 919, mas a frase não é literal nem lá · evidência: cite.py LE Conclusão item III, q. 919 · relatório: reports/critica/2026-06-10-1114 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-da-dracma-perdida** (eixo 2 / CLUSTER Lucas 15, 2026-06-10) — afirma que Kardec trata as 3 parábolas de Lucas 15 no ESE cap. XI; Kardec NÃO comenta dracma/ovelha/pródigo no ESE (grep 'dracma' = 0); cap. XI é a lei de amor. Misattribuição replicada em parabola-da-ovelha-perdida e parabola-do-filho-prodigo (fora deste lote) — corrigir o cluster · evidência: cite.py ESE cap. XI + grep · relatório: reports/critica/2026-06-10-1114 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-da-ovelha-perdida** (eixo 2 / CLUSTER Lucas 15, 2026-06-10) — festejo pelo arrependido atribuído a (ESE, cap. XI, item 10), que é o ditado de Sanson ('Amai bastante para serdes amados'); locus real do bom Pastor/festejo é (LE, q. 1009) · evidência: cite.py ESE cap. XI item 10, LE q. 1009 · relatório: reports/critica/2026-06-10-1114 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-da-ovelha-perdida** (eixo 2, 2026-06-10) — afirma que Kardec discute a parábola no cap. XVIII (cuidado com os 'pequeninos'); cap. XVIII é o festim de bodas; tema dos pequeninos (Mt 18) está no cap. VIII · evidência: cite.py ESE cap. XVIII · relatório: reports/critica/2026-06-10-1114 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-da-ovelha-perdida** (eixo 3, 2026-06-10) — Fontes lista 'caps. XI, XVIII'; ajustar após corrigir os loci (remover cap. XVIII) · evidência: cite.py · relatório: reports/critica/2026-06-10-1114 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-da-rede** (eixo 2 / CLUSTER joio-trigo, 2026-06-10) — 'Kardec a trata em paralelo à parábola do joio e do trigo (ESE, cap. XVIII)'; cap. XVIII é festim de bodas + casa sobre a rocha, NÃO o joio; triagem está em ESE cap. III item 13 + Gênese cap. XVIII (já citados). Mesmo erro em parabola-do-joio-e-do-trigo (cap. XVIII item 7, que é a casa sobre a rocha) — corrigir o par · evidência: cite.py ESE cap. XVIII · relatório: reports/critica/2026-06-10-1114 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-da-rede** (eixo 2, 2026-06-10) — 'anjos ceifeiros' como organizadores da triagem com (C&I, 1ª parte) genérico; precisar o locus ou substituir (anjos = Espíritos adiantados é C&I 1ª parte cap. VIII item 13, mas não trata de 'ceifeiros') · evidência: cite.py C&I 1ª parte cap. VIII item 13 · relatório: reports/critica/2026-06-10-1114 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-da-semente-que-cresce-por-si** (eixo 2 / CLUSTER mostarda, 2026-06-10) — autopropagação do Espiritismo atribuída a (ESE, cap. XVIII, item 2 — 'grão de mostarda e fermento'); cap. XVIII item 2 é o festim de bodas; ESE NÃO comenta mostarda/fermento; tese da autopropagação está na Introdução item VI. Mesmo erro em parabola-do-grao-de-mostarda (cap. XVIII item 5, que é a porta estreita) — corrigir o par · evidência: cite.py ESE cap. XVIII item 2 + grep + Introdução item VI · relatório: reports/critica/2026-06-10-1114 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-das-dez-virgens** (eixo 2, 2026-06-10) — afirma que Kardec comenta a parábola no ESE cap. XVIII; esse cap. é o festim de bodas (Mt 22), NÃO as dez virgens — que só aparecem como alusão de passagem no cap. I item 10. Reenquadrar a leitura do azeite como síntese do estudante (LE q.132-134, ESE cap. III, Gênese cap. XVIII) · evidência: cite.py ESE cap. XVIII item 1 + grep · relatório: reports/critica/2026-06-10-1129 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-do-bom-pastor** (eixo 2, 2026-06-10) — citação de OPE 'Estudo sobre a natureza do Cristo' aponta §VIII ('O Verbo se fez carne', Jo 1) para a glosa de Jo 10:30; locus real é §III; e a frase entre aspas ('fazia distinção... não disse: Eu sou o Pai') não é literal de Kardec (grep zero) · evidência: obras-postumas §III l.1515 · relatório: reports/critica/2026-06-10-1129 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-do-bom-samaritano** (eixo 2, 2026-06-10) — blockquote 'Texto da parábola' (l.17,19) em tradução não-declarada (nem Guillon/ESE nem Almeida/wiki-bíblia); ranges de versículo corretos. Alinhar à tradução da ESE (Guillon, cap. XV item 2) · evidência: cite.py ESE cap. XV item 2 vs wiki/biblia/lucas/10 · relatório: reports/critica/2026-06-10-1129 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-do-fariseu-e-do-publicano** (eixo 2, 2026-06-10) — TODAS as citações ao ESE no locus errado: ancora em cap. VII item 9 (inexistente), cap. X itens 7-8, cap. XXVIII; Kardec comenta a parábola no cap. XXVII itens 3-4 ('orai com humildade como o publicano'). Reancorar a página inteira · evidência: cite.py ESE cap. VII vs XXVII · relatório: reports/critica/2026-06-10-1129 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-do-fariseu-e-do-publicano** (eixo 2, 2026-06-10) — Definição (l.13) diz 'Kardec comenta extensamente no capítulo VII'; cap. VII comenta a parábola das bodas (Lc 14), não a do publicano. Corrigir para cap. XXVII itens 3-4 · evidência: cite.py ESE cap. VII item 5 · relatório: reports/critica/2026-06-10-1129 · resolvido em 2026-12-22 (auditoria de afirmações falsas).
- [x] **wiki/conceitos/parabola-do-fariseu-e-do-publicano** (eixo 3, 2026-06-10) — heading 'Definição' (a convenção pede 'Definição curta' como conteúdo, não título literal — cosmético) · evidência: convencoes-frontmatter.md · relatório: reports/critica/2026-06-10-1129 · fechado em 2026-12-25: o template é guia, não norma.

## 12. Verificação determinística de aspas do Pentateuco

A wiki e `raw/kardec/pentateuco/` usam a mesma edição (Guillon Ribeiro/FEB): aspa genuína bate verbatim com o `cite.py`; aspa fabricada diverge muito. `reverse_locus.classify` separa os candidatos em **misattributed** (aspa existe, noutro locus), **fabricated**, **paraphrase** e **uncertain**. Prevenção na origem: `insert_quote.py` (aspa só da fonte, autoverificada) + rule `verificacao-citacao.md`. Estado dos gates: `check_citation_resolves` = `error`/CI; `quote_misattributed` e `quote_fabricated` = `error`/CI + hook (allowlist em `data/citacao-aspas-aceitas.json`); `quote_in_cited_work` (autor complementar × `raw/`) = `warning`; `uncertain`/`paraphrase` = `info`.

- [ ] **Revisar `reports/auditoria-dez-2026/amostra-gravidade.md`** (17 graves em 120) — **Motivo:** a amostra existe para uma pessoa conferir o julgamento do Claude.
- **Aspa com a citação antes: não criar gate.** Medido em 2026-12-25: 204 casos, nenhum erro real.
- **Resíduos da auditoria, sem ação por código:** numa amostra de afirmações sem aspas, ~3% tinham erro, então restam erros nas não lidas; aparecem na `/critica` ou na leitura. 30 obras sem numeração no `raw/` não tiveram o capítulo conferido; *O Consolador* saiu dessa condição (402 das 411 questões renumeradas por contagem). Para as outras falta uma edição numerada.

**Limites:** os gates `error` cobrem só o Pentateuco; a aspa complementar é conferida contra a obra, não contra o capítulo.

---

## 13. Terminologia "kardequiano/a" → "de Kardec" ✅

Fechado: `check_kardequiano` é gate no CI (`data/terminologia.json`). A seção fica porque código e testes a referenciam.

---

## Princípios

- **Kardec prevalece** — toda melhoria respeita a hierarquia de autoridade (CLAUDE.md §2).
- **Citação obrigatória** — nenhum conteúdo novo sem fundamentação.
- **Humano no circuito** — ingest e sínteses passam pelo Gabriel antes de publicar; nada é mesclado automaticamente.
- **Camada mais barata** — o que é decidível por código vira lint (§5).
- **Incremental** — cada melhoria entrega valor sozinha; sem dependência rígida entre eixos.

---

## Estado-alvo (definition of done por eixo)

- **§1 Cobertura** — Pentateuco com cobertura conceitual ≥80% no `/stats`; cada autor de nível 3 com ≥1 obra-âncora.
- **§2 Leitor** — trilhas completas; glossário ≥100 termos; leitor de tela navegando por landmarks.
- **§3 Síntese** — ≥30 páginas em `questoes/` (21 em 2026-12-25); ≥5 sínteses comparativas.
- **§4 Cross-references** — todas as parábolas linkam conceitos morais (e vice-versa); índices do NT fora do estado de stub.
- **§5 Automação** — lint em CI verde por 30 dias; baseline de build com alerta.
- **§8 Governança** — aviso de IA visível no site; páginas revisadas por pessoa identificadas.
- **§11 Fila humana** — teto de ~10 itens abertos; nenhum item com mais de 90 dias; nenhum fechado à espera de promoção.
- **§11/§12/§13 Fidelidade** — 0 aspas fabricadas atribuídas a Kardec; 0 loci inexistentes (já é gate); 0 formas proibidas (já é gate).

Revisar a cada trimestre.

---

## Concluído

> Uma linha por item. O detalhe vive no histórico do git.

**§0 — Higiene de skills e documentação**
- Auditoria CLAUDE.md + skills + rules + hook (2026-04-26).
- Instruções enxutas: rules injetadas 1× por sessão (`inject-rules.py`), CLAUDE.md e skills sem duplicação (2026-09/10).

**§1 — Cobertura de fontes**
- Pentateuco 5/5; Kardec complementar 6/6 (2026-06-02); Novo Testamento 27/27 (2026-05-18); Léon Denis 4/4 do raw.
- Série André Luiz 13/19 + conceitos e personalidades-âncora (2026-05-26); *Memórias de um Suicida* (2026-06-05); *Conduta Espírita* (2026-07).
- Pinga-Fogo I e II transcritos do áudio (mlx-whisper + revisão em 3 camadas) e ingeridos, com páginas por tema e índices (2026-09/10).
- Coautoria mediúnica em `evolucao-em-dois-mundos.md`; personalidades-âncora expandidas (>700 palavras).
- Pre-flight no `/ingest` (2026-05-04); hook PreToolUse de pre-flight de branch, `qmd get` com offset, rule `convencoes-shell.md` (2026-05-18→20); ergonomia da revisão humana no `/ingest` (2026-05-19).
- `yt-dlp[default]` + deno resolvem o 403 do YouTube (2026-09).
- 2027-01-01: Introdução, Prolegômenos, Conclusão e Nota do LE, Introdução do LM e da Gênese, Prefácio e Introdução do ESE publicados (32 citações deixaram de abrir a Kardecpédia); `cite.py` separa os Prolegômenos do item XVII da Introdução.
- 2027-01-01: busca com palavras do leitor por questão e item (99 → 102 das 110 consultas de conferência; 23 de 29 → 33 de 38 no trecho certo), sugestões ao digitar e definição em destaque; medição de visibilidade, mensagens de divulgação e post de apresentação redigidos.
- 2026-12-25: *O Consolador* renumerado no raw (o trecho 383–391 fica sem número certo); 15 PDFs duplicados removidos (já tinham `.md`); `obras-pendentes-ingest` retirada; caminho único de áudio e vídeo na rule.

**§2 — Leitor público**
- Home por affordances; breadcrumbs semânticos + `index.md` nas pastas-raiz (2026-05-05); canal "Sugerir correção" + issue templates (2026-05-06).
- Landmarks `<nav>/<main>/<aside>` no SSR (2026-06-17).
- Aviso visual em páginas `status: rascunho` (`DraftNotice.tsx`, 2026-06-17).
- Título visível a partir do H1, sem `<h1>` duplicado (`ArticleTitle.tsx`, 2026-06-17).
- Trilhas da home preenchidas (2026-06-17).
- Home revisada: compromissos, acervo, destaques, leitura de citações (2026-10).
- Primeira visita (2026-12-24): home e índices reescritos para quem lê; menu fixo (`SiteNav.tsx`), também no celular; anterior/continuar em trilhas e livros integrais (`SequenceNav.tsx`); seções de A a Z com resumo (`PageList.tsx`); tags no fim da página; glossário com 34 termos.
- Etapa final do build `scripts/prepare_reader.py`: título em vez de slug na aba, busca, listas e links; data real de revisão; links para `raw/` viram página pública, vídeo ou texto; notas de rodapé do Pentateuco.
- 2026-12-25: trilhas Leis Morais em ordem e Mediunidade; glossário com 109 termos; rótulos legíveis de assuntos; notas do LE sem asteriscos; Pentateuco regenerado e `--check` que acusa deriva; estatísticas geradas no deploy, com denominadores corretos.

**§3 — Síntese e estudo**
- 10 Leis Morais como página completa (2026-04-30); `sexualidade-em-andre-luiz.md` com *Sexo e Destino* (2026-05-04).
- Aprofundamentos de palestra: anjos guardiães (LE 489-521), "Bem e mal sofrer" e "O mal e o remédio" (ESE V, 18-19), cap. 173 de *Pão Nosso* (2026-07/09).
- 2026-12-25: todos os capítulos de LM, ESE, C&I e Gênese citados (`lacunas.py capitulos`); passo "devolver à wiki" no `/slides`.

**§4 — Cross-references**
- Bíblia: NT publicado em `wiki/biblia/` (287 capítulos + 27 índices), AT por link externo; `link_citations.py` linka referências bíblicas (2026-05-22).
- Kardecpedia: deep-link por questão/item (2026-06-05).
- Pentateuco publicado em `wiki/pentateuco/` com âncora por questão/item e link interno preferencial; round-trip byte a byte contra o `cite.py` (2026-06-05).
- 2026-12-25: índices do NT com tema por capítulo e as passagens que Kardec comenta (`build_nt_index.py`); auto-link de OPE, OQE e Viagem Espírita; voltas das epístolas em 7 conceitos.
- 2027-01-01: citação de capítulo sem item, de "itens" no plural ou de item sem âncora abre a página da wiki, não a Kardecpédia (817 links); citação composta não mistura mais o capítulo de uma obra com o item de outra.

**§5 — Qualidade e automação**
- Lint em CI; métricas (`stats_wiki.py`); lint evolutivo; testes do `link_citations.py`; backup e portabilidade (`docs/migracao.md`).
- `check_citation_resolves` como `error`/CI gate (2026-06-05).
- Aliases canônicos + `check_canonical_names`; mundos habitados + `check_mundos_habitados_naming` (2026-05).
- Skill `/ship` (hoje `/land`); hooks PostToolUse de lint e de mirror para o Quartz; rule `convencoes-merge.md`.
- `/critica` (2026-05-31) e `/autocritica`; vocabulários em `data/terminologia.json`.
- `cite.py`: marcador em negrito do ESE, sombreamento de item (tabela decimal, ordinal, versículo, ordinal interno), "Conclusão, item N" e ordinal ASCII da Gênese (2026-06 → 2026-10-09).
- Eixo 4 da crítica virou lint: `check_unlinked_concept_mention` (TF-IDF; nunca dentro de citação literal) (2026-07-14).
- `/dreno` (promove o rascunho cujo diferido foi fechado; nunca bumpa `atualizado_em`; slug ambíguo nunca promove) e loop diário com entrega por PR; auto-merge do nível 0 removido por guarda que falhava aberto (2026-07-13/14).
- `raw/assets/` em ponteiros git-lfs (conferido com `git lfs fsck --pointers`, 2026-12-25).
- Descartados na revisão de 2026-12-25: `/autolint` (lint sem erros) e varredura de "cosmologia" (usos lidos são legítimos).
- `/preparo` + `quote_guard` (dossiê de decisão e contenção automática de aspa fabricada) — **tentados e abandonados** (2026-07-14→17); 9 consertos de citação e 2 do `cite.py` foram salvos em 2026-10-09.
- 2026-12-25: resultado do `/palestra` validado contra o schema; intervalos do LE + check `le_ranges`; prompt e triagem da `/critica`; lint pós-transform, conferência de links internos e baseline de build no deploy; template como guia na rule; loop diário aposentado (nunca foi instalado).

**§6 — Busca**

- 2026-12-29: a busca abre na seção que responde; "ESE XVII, 4", "LM 230" etc. levam ao ponto; destaque ignora acento; primeira resposta com 0,3 MB em vez de 4,7 MB (o texto chega depois).
- qmd como MCP server local (BM25 + vetorial + re-ranking).
- 2026-12-27: busca do site por relevância, com `buscas:` por página e tolerância a erro de digitação (MiniSearch no lugar do flexsearch); trecho visível nos resultados em tela média.

**§7 — Ferramentas**
- `/slides` (Marp, padrão socrático Q&A, PPTX+PDF); `/palestra` + workflow `palestra-dossie` com estágio Iconografia (2026-06-15).
- Preview do tema (`slides/themes/preview.md`) + `check_slide_overflow` calibrado contra o PDF (2026-07-27).
- Descartado: identidade visual dos slides num design system externo (não renderiza PPTX/PDF, quebra o offline, tira o deck do markdown versionado).
- 2026-12-25: `colocar_imagem.py` baixa, reduz e credita a imagem escolhida no dossiê.

**§8 — Governança**
- Política de citação para nível 3 + `check_quote_proportion`; aviso ao leitor (`inject_copyright.py`); `direitos:` + `check_direitos_obras`; `raw/` fora do build + `check_raw_excluded` (2026-04-27).
- 2026-12-25: aviso de IA na home e no rodapé; `revisao_humana:` no frontmatter.

**§9 — Eficiência de tokens**
- Disciplina nas queries `qmd`; rules condicionais; Revista Espírita particionada; Haiku na triagem do `/lint` e do `/glossario`; `.index.md` + `.resumo.md` das obras monolíticas (2026-05-02).

**§11 — Crítica profunda**
- Lote 2026-05-31: 28/28 resolvidos (2026-06-02).
- Decisões por classe: 13 itens de template, 8 de `tag` e 1 de ferramenta fechados (2026-12-25).
- Itens `[x]` dos lotes de jun/2026 arquivados (2026-10-09) — as páginas correspondentes já tinham sido promovidas pelo `/dreno`.

**§12 — Aspas**
- Índice reverso `reverse_locus.py` + classificação (2026-06-15); 25 mal-atribuições corrigidas no mesmo dia.
- `check_quote_misattributed` como `warning` + hook; `insert_quote.py` (2026-06-17).
- Triagem das 128 aspas inline (2026-07-04).
- Auditoria de afirmações falsas: a wiki comparada com `raw/` em várias passadas, 7.308 linhas alteradas (2026-12-22→24; detalhes e limites no `log.md`).
- Scan de blockquotes + 6 mal-atribuições corrigidas (2026-07-13).
- Fase 3 fechada: 86 aspas que não batiam com a fonte trocadas pelo literal (ou reancoradas, ou desaspadas) em 49 páginas — backlog 75 → 0; scan passa a ver sigla em wikilink; `cite.py` resolve subperguntas "N.a." do LM e a "Nota sobre esta nova edição" do LE (2026-10-10).
- 2026-12-25: gates de aspas promovidos a `error`; auditoria de complementares como check (`auditar_aspas.py`); Introdução do ESE por item no `cite.py`.

**§13 — Terminologia**
- "kardequiano/a" → "de Kardec": 688 → 0 + `check_kardequiano` como gate (2026-06-07); "kardequista" adicionado (2026-10-09).
