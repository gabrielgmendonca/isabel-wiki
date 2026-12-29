---
paths:
  - "wiki/**"
---

# Frontmatter, links e estrutura por tipo

```yaml
---
tipo: conceito | obra | personalidade | questao | aprofundamento | sintese | divergencia | capitulo-biblico | livro-biblico
fontes: [LE, ESE]
tags: [reencarnacao, moral]
url: https://...          # opcional — fonte original
atualizado_em: YYYY-MM-DD
status: rascunho | ativo | revisar
buscas: [carma, lei do retorno]  # conceitos, questoes, aprofundamentos, sinteses, trilhas
revisao_humana: YYYY-MM-DD  # opcional — só uma pessoa preenche, depois de ler a página inteira
---
```

`revisao_humana:` muda o rodapé público ("revisado por pessoa em…"). **Nenhum agente o cria nem atualiza**: aprovar um PR ou promover pelo `/dreno` não é ler a página. Página editada depois dessa data (`atualizado_em` maior) volta sozinha a "sem revisão".

`atualizado_em:` é a data que buscadores e assistentes de IA leem para saber se a página mudou. Mudança de conteúdo pede a data do dia (lint `data_desatualizada`, só aviso); conserto pequeno e promoção de status, não.

`buscas:` são 6 a 10 buscas que um leigo digitaria e que esta página responde melhor que as outras: nome popular, sinônimo, situação de vida, pergunta curta; de preferência com palavras fora do título; sem vírgula, aspas ou dois-pontos dentro do termo. Só alimentam a busca do site, não aparecem na página. Quem cria a página preenche; `scripts/gerar_buscas.py --gerar` completa as que faltarem (lint `buscas`). Mudar só este campo não atualiza `atualizado_em`.

`tipo: obra` exige também o bloco `direitos:` (rule carregada em `wiki/obras/**`); `personalidade`/`obra` aceitam `aliases:`.

**Links**: estilo Obsidian, sem `.md` — `[[wiki/conceitos/reencarnacao]]`. Referência a `raw/` também é wikilink (`[[raw/kardec/pentateuco/genese]]`), nunca caminho em backticks. Slugs: minúsculas, sem acento, hífen.

**Texto para o leitor**: nada de bastidor do projeto na prosa (diretórios como `raw/`, scripts, skills, ROADMAP, "na busca feita…"). Dizer a obra e o capítulo; limite da pesquisa vai para `log.md`. Lint `referencia_interna` (error).

**Estrutura por tipo** — é **guia, não norma**: seção ausente, extra ou com outro nome não é defeito e não vira achado da `/critica` (decisão de 2026-12-25). Só `## Fontes` é obrigatória.
- **obras/**: Cabeçalho · Dados bibliográficos (`**Texto integral:** [[raw/<caminho>]]` se existir em raw; `**Fonte original:** [YouTube](url)` + embed `![](url)` se houver mídia) · Estrutura · Resumo por parte · Temas centrais · Conceitos tratados · Personalidades citadas · Divergências · Fontes (`Edição: [[raw/<caminho>]].` ou `Disponível em: <url>`).
- **conceitos/**: Definição curta · Ensino de Kardec · Desdobramentos · Aplicação prática · Divergências · Páginas relacionadas · Fontes.
- **personalidades/**: Identificação · Papel · Obras associadas · Citações relevantes · Páginas relacionadas · Fontes.
- **questoes/**: ancorada em **uma** questão (LE/LM/OQE) ou item pontual (C&I/ESE/Gênese). Pergunta · Citação literal · Comentário de Kardec · Análise · Conceitos relacionados · Fontes.
- **aprofundamentos/**: estudo de um tema ou bloco (subseção do LE, capítulo do ESE…), típico de palestra. Contexto doutrinário · Análise item a item ou por eixos · Síntese · Aprofundamento · Conceitos relacionados · Fontes.
- **sinteses/**: Pergunta motivadora · Análise · Conclusão · Páginas referenciadas · Fontes.
- **divergencias/**: ver regra de divergência.
- **biblia/<livro>/<cap>.md** (`capitulo-biblico`): `# <Livro> <N>` · cada versículo sob `## <N>` · sem Fontes. Frontmatter mínimo: `livro`, `capitulo`, `testamento: NT|AT`, `fontes: [NT]|[AT]`; sem `direitos:`, `grau/*` nem `tema/*`.
- **biblia/<livro>/index.md** (`livro-biblico`): `# <Livro>` · nota de contexto · capítulos como wikilinks · link para a página-âncora em `wiki/obras/`.
