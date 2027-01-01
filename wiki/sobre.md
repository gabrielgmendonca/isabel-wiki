---
title: "Sobre a IsAbel"
tipo: sintese
fontes: [meta]
tags: [meta]
atualizado_em: 2027-01-01
status: ativo
index: false
---

# Sobre a IsAbel

A IsAbel nasceu como ferramenta pessoal de estudo da Doutrina Espírita e de preparação de palestras em casas espíritas. Está aberta a quem quiser consultá-la.

## Quem faz

Gabriel Mendonça, do Rio de Janeiro (RJ), frequentador do Centro Espírita Maria Angélica (CEMA). O projeto é pessoal: não é vinculado ao CEMA nem fala em nome dele ou de outra instituição.

## O critério é Kardec

Os ensinos morais de Jesus são a fonte primeira, lidos à luz dos cinco livros de Kardec. Os demais autores complementam, não corrigem. Quando algum diverge, a divergência é registrada, com as duas posições citadas. Veja a [[wiki/sinteses/hierarquia-de-autoridade|hierarquia de fontes]].

## O que significa "escrito com ajuda de inteligência artificial"

A maior parte do texto das páginas de estudo é redigida por um modelo de linguagem, o Claude, da Anthropic. O trabalho se divide assim:

- **A pessoa** escolhe as fontes, faz as perguntas, define as regras, decide as questões doutrinárias e corrige.
- **A inteligência artificial** lê as fontes, redige as páginas, liga umas às outras e procura erros.
- **Programas comuns**, sem inteligência artificial, conferem o que dá para conferir por regra: se a questão citada existe, se o link funciona, se a página traz suas fontes.

Um modelo de linguagem pode errar com aparência de certeza: resumir mal, atribuir uma ideia ao lugar errado. Por isso toda afirmação traz a referência, e quase todas abrem o texto original. **A maioria das páginas ainda não passou por revisão humana completa**, e cada uma diz, no alto, em que situação está. Na dúvida, vale o livro.

Os livros de Kardec e o Novo Testamento são transcrições das edições citadas. A inteligência artificial não reescreve esses textos.

## As traduções que usamos

| Livro | Tradução |
|-------|----------|
| *O Livro dos Espíritos* | Guillon Ribeiro (FEB) |
| *O Livro dos Médiuns* | Guillon Ribeiro (FEB) |
| *O Evangelho segundo o Espiritismo* | Guillon Ribeiro (FEB) |
| *O Céu e o Inferno* | Manuel Quintão (FEB) |
| *A Gênese* | Guillon Ribeiro (FEB) |
| Novo Testamento | Almeida Corrigida e Fiel |

O texto pode diferir em algumas palavras do livro que você tem em casa. O número da questão ou do item é o melhor guia para comparar.

## Como ler uma referência

As referências entre parênteses dizem de onde vem cada ensino. `(LE, q. 150)` é a questão 150 de *O Livro dos Espíritos*; `(ESE, cap. XVII, item 4)`, o capítulo XVII, item 4, de *O Evangelho segundo o Espiritismo*.

| Sigla | Livro |
|-------|-------|
| **LE** | *O Livro dos Espíritos* |
| **LM** | *O Livro dos Médiuns* |
| **ESE** | *O Evangelho segundo o Espiritismo* |
| **C&I** | *O Céu e o Inferno* |
| **Gênese** | *A Gênese* |
| **OPE** | *Obras Póstumas* |
| **OQE** | *O que é o Espiritismo* |
| **RE** | *Revista Espírita* |

Livros psicografados trazem o Espírito autor e o médium: `Emmanuel / Chico Xavier`.

## Direitos e uso

O que é escrito aqui está sob a licença [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.pt-BR): pode ser copiado e adaptado sem fins comerciais, com crédito e sob a mesma licença.

Os trechos citados de autores protegidos por direitos autorais (Chico Xavier, Divaldo Franco, Hammed e outros) pertencem aos respectivos detentores (FEB, LEAL, Boa Nova etc.). O uso é de estudo e comentário e não substitui a obra original; quando possível, a página do livro indica onde adquiri-lo.

## Fale conosco

Escreva para [contato@isabel.wiki.br](mailto:contato@isabel.wiki.br). Quem usa o GitHub também pode [sugerir uma correção](https://github.com/gabrielgmendonca/isabel-wiki/issues/new/choose) por lá.

A IsAbel também está no [Instagram](https://www.instagram.com/isabel.wiki.br/) e no [Facebook](https://www.facebook.com/profile.php?id=61598096142231).

## Privacidade

O site não pede cadastro nem usa contadores de visita. O tamanho da letra, a cor do fundo e o ponto em que você parou de ler ficam guardados só no seu aparelho. As letras do site, o selo da licença e um recurso para fórmulas são baixados de outros serviços (Google Fonts, Creative Commons e Cloudflare), que recebem o endereço de internet de quem visita, como em qualquer acesso.

## Para quem se interessa pela técnica

- **O modelo.** O projeto segue a ideia de [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f), de Andrej Karpathy: em vez de responder a cada pergunta do zero, a inteligência artificial mantém uma wiki permanente, que cresce a cada fonte lida e a cada dúvida respondida.
- **As ferramentas.** As páginas são arquivos de texto em Markdown, editados com o [Claude Code](https://claude.com/claude-code) e publicados com o [Quartz](https://quartz.jzhao.xyz/) no GitHub Pages. A busca usada durante a escrita é o [qmd](https://github.com/tobi/qmd), que combina palavras e sentido.
- **As rotinas.** Tarefas repetidas têm roteiro próprio: ler uma fonte nova e atualizar as páginas que ela toca (`/ingest`), criticar a fidelidade a Kardec (`/critica`), fechar pendências de revisão (`/dreno`), verificar a consistência (`/lint`), preparar palestras (`/palestra`) e slides (`/slides`).
- **A conferência automática.** Antes de cada publicação, programas verificam se as citações do Pentateuco apontam para questões e itens que existem, se os links funcionam e se as páginas seguem o formato. Se algo falha, a publicação para.
- **A revisão.** Uma segunda leitura por inteligência artificial procura citações que não sustentam o que se afirma e divergências não registradas. Ela corrige o que é seguro e separa o que é doutrinário para decisão humana.
- **O código e o histórico.** Está tudo aberto [no GitHub](https://github.com/gabrielgmendonca/isabel-wiki), com cada mudança registrada. Os números estão nas [[wiki/sinteses/estatisticas-da-wiki|estatísticas]].

## Fontes

Página meta. As fontes de cada ensino estão nas páginas de estudo.
