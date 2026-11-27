# Visualização interativa — Elementos gerais do Universo

> **Status: rascunho** (desde 2026-11-27). Publicada com aviso na página, ainda
> sem revisão. Para promover: ver o item correspondente no ROADMAP §7.

Documento de design da visualização que acompanha
[`wiki/aprofundamentos/elementos-gerais-do-universo.md`](../wiki/aprofundamentos/elementos-gerais-do-universo.md).
Registra a pesquisa de referências (2026-11-11), as ideias avaliadas, a decisão
e as regras que a implementação deve respeitar. O código vive em
[`static/viz/elementos-gerais-do-universo/index.html`](../static/viz/elementos-gerais-do-universo/index.html).

Este documento é de design didático, não de doutrina: toda afirmação doutrinária
da visualização vem da página do aprofundamento, onde as citações foram
conferidas com `cite.py`.

## 1. Objetivo

Ajudar o estudante a *ver* o que o LE, q. 27 afirma e o que ele exclui:

- Deus está "acima de tudo" e não é um dos elementos;
- os elementos gerais são dois e distintos: espírito e matéria;
- o fluido universal é o intermediário, e é uma só substância em um contínuo de
  estados, do etéreo ao ponderável;
- o princípio inteligente se individualiza em Espíritos, a matéria em corpos, e
  a matéria é "laço" e "instrumento" do espírito;
- o pensamento age sobre os fluidos "como o som sobre o ar";
- a origem das coisas permanece velada (LE, q. 17–18).

Público: estudantes de casa espírita, muitos no celular, e o projetor de uma
palestra.

## 2. O que a pesquisa encontrou

Levantamento feito por subagente na Web. Três sites barraram a conferência
automática (neal.fun, Eames Office, NYT); os demais foram abertos.

### 2.1 Referências e a técnica que cada uma ensina

| Referência | Técnica transferível |
|---|---|
| Bartosz Ciechanowski, [*Sound*](https://ciechanow.ski/sound/) e [*Airfoil*](https://ciechanow.ski/airfoil/) | Uma fonte que perturba um meio contínuo: o meio transmite, cada parcela quase não se desloca. É a analogia da Gênese, cap. XIV, item 15 quase ao pé da letra. Também: vocabulário visual construído em camadas, e a ressalva explícita de que as cores exageram a realidade. |
| Bret Victor, [*Ladder of Abstraction*](https://worrydream.com/LadderOfAbstraction/) | Controle direto de um parâmetro, depois a vista do contínuo inteiro. |
| Nicky Case, [*The Evolution of Trust*](https://ncase.me/trust/), [*Nutshell*](https://ncase.me/nutshell/) | Uma regra por vez, em capítulos curtos; citação que se expande no lugar. |
| Red Blob Games, [making-of](https://www.redblobgames.com/making-of/line-drawing/) | Um único estado e camadas que se redesenham; alvos de toque grandes; cabe em um HTML sem build. |
| [Setosa, *Explained Visually*](https://setosa.io/ev/) | Escopo mínimo: uma manipulação central por ideia. |
| Distill, [*Communicating with Interactive Articles*](https://distill.pub/2020/communicating-with-interactive-articles/) | Checklist de técnicas e seus limites: muitos leitores não interagem, a menos que a interação seja central à mensagem. |
| [*The Scale of the Universe 2*](https://htwins.net/scale2/) | Um eixo contínuo atravessado por um único gesto. Aqui o eixo é o grau de condensação, e os rótulos têm de ser qualitativos (Kardec não dá escala numérica). |
| 3Blue1Brown | Transformar continuamente uma representação em outra, sem trocar de objeto, para mostrar identidade de fundo ("tudo está em tudo"). |
| The Pudding / [Scrollama](https://github.com/russellsamora/scrollama) | Gráfico fixo que muda de estado a cada passo de texto. |
| [WebGL Fluid Simulation](https://paveldogreat.github.io/WebGL-Fluid-Simulation/) | O toque do usuário age sobre um fluido. Risco: turbulência demais sugere caos. |
| Tyler Hobbs, [*Flow Fields*](https://www.tylerxhobbs.com/words/flow-fields) | Campo de fluxo em Canvas 2D: o modo mais barato e calmo de mostrar um meio que preenche tudo. |
| PhET, [*States of Matter: Basics*](https://phet.colorado.edu/en/simulations/states-of-matter-basics) | Poucos controles grandes, feedback imediato, transição deliberadamente lenta. Diferença: no PhET as fases são discretas; aqui o contínuo não tem degraus. |
| [galaxy-sim](https://andrewdcampbell.github.io/galaxy-sim-report) | Para a condensação em turbilhões basta um movimento visualmente crível, não uma física exata. |
| Robert Fludd ([Public Domain Review](https://publicdomainreview.org/essay/robert-fludd-and-his-images-of-the-divine/)) | Precedente histórico de Deus fora do quadro. Limite: em Fludd, espírito e matéria são polos de um mesmo eixo, o que Kardec não sustenta. |
| [Maps of God / Ilanot](https://ilanot.org/pages?page=about), esferas de Dante, emanação de Plotino | Contraexemplos: o divino dentro do diagrama, Deus como camada da geometria, luz que irradia e esfria. |

Não foi encontrada nenhuma visualização interativa de tema espírita equivalente.
O único esquema achado enumera "Deus. Espírito. Matéria." como três de mesma
ordem, que é justamente o equívoco a prevenir.

### 2.2 Evidência de pesquisa em aprendizagem

| Achado | Fonte | Consequência |
|---|---|---|
| Animação supera imagem estática quando representa a mudança que se quer ensinar, não quando decora. | [Höffler & Leutner, 2007](https://www.leibniz-ipn.de/en/research/publications/instructional-animation-versus-static-pictures-a-meta-analysis) | Animar só o que é mudança: condensação, onda, desagregação. A estrutura (Deus, os dois elementos) fica estável. |
| Congruência: a estrutura da figura deve corresponder à do conceito. Apreensão: a animação precisa ser lenta e simples. | [Tversky, Morrison & Bétrancourt, 2002](https://hci.stanford.edu/courses/cs448b/papers/Tversky_AnimationFacilitate_IJHCS02.pdf) | Se a figura puser Deus no mesmo plano dos elementos, ela afirma uma tríade de iguais, diga o texto o que disser. |
| Coerência, sinalização, segmentação, pré-treino, contiguidade espacial. | [Mayer](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf) | Passos que o estudante avança; cada termo com signo e cor fixos; citação junto da cena. |
| Predizer antes de ver melhora a recordação e a compreensão. | [Kim, Reinecke & Hullman, 2017](https://mucollective.northwestern.edu/files/2017-ExplainingTheGap-CHI.pdf) | Perguntar antes de revelar ("há vácuo entre os mundos?"), e responder com Kardec. |
| Analogias visuais podem reforçar equívocos. | [Karlsson & Ivarsson](https://gup.ub.gu.se/file/206816) | Toda cena diz onde a imagem falha. |

## 3. Ideias avaliadas

| # | Ideia | A favor | Contra | Veredito |
|---|---|---|---|---|
| A | **Ensaio em cenas**: um palco fixo e passos que o estudante avança, na ordem do LE | Segmentação e pré-treino; segue a ordem da página; serve a celular e a projetor; cada cena cuida de uma nuance | Mais conteúdo para escrever e manter | **Escolhida como esqueleto** |
| B | **Cursor único do contínuo**: do etéreo ao ponderável, com as mesmas partículas | Mostra a unidade da matéria sem dizer; gesto simples | Sozinha, não mostra Deus nem o espírito | **Incorporada** (cena 5) |
| C | **Caixa de areia de fluido**: o toque é o pensamento agindo sobre o fluido | É a analogia do som sobre o ar; alta recompensa por gesto | Navier-Stokes em tela cheia esquenta celular e sugere caos; sem roteiro, vira brinquedo | **Incorporada em versão leve** (cena 7): ondas sobre um campo calmo |
| D | **Cosmos 3D girável** (three.js) | Impacto visual | A terceira dimensão não carrega significado doutrinário; arrisca localizar Deus no espaço; cerca de 600 KB de dependência; pior no celular | **Descartada** |
| E | **Mapa conceitual clicável** com as citações | Fiel e fácil | É hipertexto: a página já faz isso; não mostra processo | **Reduzida** a uma cena final de síntese |
| F | **Perguntas de predição** antes de cada revelação | Melhor evidência entre as técnicas; expõe panteísmo, materialismo e vácuo como concepções prévias | Em excesso, cansa | **Incorporada** em três cenas |
| G | **Reação-difusão / Particle Life** para a variedade das formas | Uma substância e regras simples geram variedade | A vida que "emerge" das partículas sugere que o espírito deriva da matéria | **Descartada** |

Decisão: **A como esqueleto, com B, C (leve), E (síntese) e F dentro dela**. É 2D
de propósito. O 3D só se justificaria se a profundidade significasse algo, e
aqui ela convidaria a ler "acima de tudo" como lugar.

## 4. Roteiro das cenas

| # | Cena | Base | O que o estudante faz |
|---|---|---|---|
| 1 | O limite: o véu | LE, q. 17–18 | Lê; o palco está velado |
| 2 | Deus, acima de tudo | LE, q. 27; q. 1 | Prediz: três elementos de mesma ordem? |
| 3 | Dois elementos distintos | LE, q. 23, 25, 28 (comentário) | Prediz: a inteligência é propriedade da matéria? |
| 4 | O fluido universal: não há vácuo | LE, q. 27, 36; Gênese, cap. VI, item 10 | Prediz: há vácuo entre os mundos? |
| 5 | Uma só substância, do etéreo ao ponderável | LE, q. 30, 39; Gênese, cap. VI, item 7; cap. XIV, item 2 | Move o cursor de condensação |
| 6 | Espíritos e corpos: laço e instrumento | LE, q. 22a, 25, 79; Gênese, cap. XI, itens 6, 10 | Une Espírito e corpo; desagrega o corpo e vê o Espírito permanecer |
| 7 | O pensamento age sobre o fluido | Gênese, cap. XIV, itens 14–15 | Toca o palco: o Espírito emite ondas |
| 8 | Síntese | LE, q. 27 | Vê o conjunto rotulado |

## 5. Gramática visual (regras de fidelidade)

Estas regras são o motivo de a visualização existir. Mudança de código que as
viole é erro doutrinário, não estético.

1. **Deus nunca é desenhado dentro do palco.** Não é partícula, círculo, sol nem
   luz. Aparece como palavra, fora da moldura, em tipografia que nenhum outro
   termo usa. O palco é a criação; Deus não é um dos seus elementos (LE, q. 27).
2. **Nada irradia de Deus.** Sem gradiente radial nem raios que "esfriam" até a
   matéria: isso desenharia emanação. A criação "pela sua Vontade" (LE, q. 38) é
   mostrada como um pulso uniforme em todo o palco.
3. **Espírito e matéria usam signos de espécies diferentes.** A matéria e o
   fluido são partículas de tom quente; o espírito é uma luz fria, com
   comportamento próprio. Uma luz nunca nasce de um grupo de partículas e nunca
   se desfaz com ele (Gênese, cap. XI, item 6).
4. **Fluido e matéria têm a mesma cor, e são as mesmas partículas.** A passagem
   do etéreo ao ponderável é contínua, sem linha de fase e sem número (Gênese,
   cap. XIV, item 2). Nenhuma camada ou plano numerado.
5. **O palco nunca fica vazio.** Mesmo com a matéria condensada, o fluido
   continua preenchendo o espaço (LE, q. 36).
6. **O véu não se levanta por inteiro.** Uma faixa junto à moldura permanece
   velada em todas as cenas: a origem e a conexão dos dois elementos "nos são
   desconhecidas" (LE, q. 28, comentário).
7. **Toda cena declara onde a imagem falha.** Uma linha por cena.
8. **Toda aspa vem da página do aprofundamento**, copiada literalmente. Não se
   digita citação nova no HTML sem antes conferi-la na wiki.

## 6. Decisões técnicas

- **Um arquivo HTML, sem dependências e sem build.** Canvas 2D para o meio
  (cerca de 1.500 partículas sobre um campo de fluxo) e DOM para texto, perguntas
  e controles. WebGL e three.js foram dispensados: o ganho visual não compensa o
  risco no celular nem a dependência.
- **Passos por botão e teclado**, não por rolagem: mais seguro no celular e
  melhor para projetar em palestra.
- **Desempenho**: razão de pixels limitada a 2; a animação pausa fora da tela e
  em aba oculta; número de partículas proporcional à área.
- **Acessibilidade**: `prefers-reduced-motion` reduz o movimento e desliga as
  ondas automáticas; todo o conteúdo doutrinário está em texto real, e a página
  do aprofundamento continua sendo a versão textual completa.
- **Publicação**: o Quartz retira a extensão de arquivos `.html` colocados em
  `content/`, então a visualização não pode morar em `wiki/`. Ela fica em
  `static/viz/<slug>/index.html`, copiada para `quartz/static/` pelo
  `deploy-wiki.yml` e pelo `serve-local.sh`, e é embutida na página por `iframe`.

## 7. Limites conhecidos e próximos passos

- Não cobre a criação eterna e dependente (eixo 6 da página) nem a finalidade
  dos dois elementos (eixo 7): são argumentos, e argumento se lê melhor em prosa.
- O princípio vital e o perispírito aparecem só no texto das cenas.
- Não houve teste com estudantes. O primeiro uso em palestra deve observar se a
  cena 2 de fato desfaz a leitura de "três elementos" e se a cena 6 é entendida
  sem explicação oral.
