# Avaliação de arquiteturas externas (2026-07-29, revista em 2026-12-25)

Leitura do relatório *Advancements in LLM-Wiki Architecture* (jul/2026) contra o que a wiki já faz. Registrada para não rediscutir a cada relatório novo que circular. As fontes dele foram verificadas como reais em julho: [lacuna-wiki](https://github.com/Labhund/lacuna-wiki), [LLM-WIKI-MCP](https://github.com/Electro-resonance/LLM-WIKI-MCP) e *Memory as Metabolism* ([arXiv 2604.12034](https://arxiv.org/abs/2604.12034)).

**A aproveitar — uma ideia, ainda não construída.** O DECAY do paper: suspeitar da página quando entra em `raw/` uma fonte relevante que ela não cita. Serve de sinal para a triagem barata antes do Opus (ROADMAP §5, item da `/critica`), sem gastar token. Varrer de `raw/` para `wiki/` (uma busca por fonte nova, não por página) e calibrar contra amostra: o Pentateuco é relevante para quase tudo e geraria ruído.

**Já temos:**

- **Frontmatter padronizado** — `check_frontmatter` no CI e hook na edição.
- **Fontes separadas da wiki** — `raw/` × `wiki/` + `check_raw_excluded`.
- **Gate de citação** — o relatório pede só o link para a fonte; `cite.py` e `reverse_locus.py` conferem o texto literal.
- **"Talk Pages" para contradições** — `wiki/divergencias/`, e a regra de ouro: divergência é registrada, nunca apagada.

**Rejeitado:**

- **Git como único registro de proveniência** — aqui a citação é o conteúdo: quem prepara palestra precisa do `(LE, q. 490)` na página, não no `git log`.
- **Apagar automaticamente afirmação sem fonte** — mutação sem supervisão, a mesma classe do auto-merge removido em 2026-07-14.
- **MCP para `cite.py` e afins** — ganho pequeno: a rule `verificacao-citacao.md` e os hooks já cobrem quase tudo, e MCP traz uma classe nova de falha. A busca (qmd), que é o que importa, já está em MCP.
- **Wiki compartilhada por equipe** — fora de escopo; o valor aqui é a curadoria de uma pessoa.

**O que o relatório não vê:** ele supõe que o agente mantém e o humano só lê, e por isso receita mais automação de fundo. Aqui o humano aprova doutrina, e essa aprovação é o gargalo (ROADMAP §11): produzir mais achados só aumenta a fila.
