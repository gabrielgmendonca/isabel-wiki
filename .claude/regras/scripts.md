---
paths:
  - ".claude/skills/**"
  - "scripts/**"
---

# Scripts e automação

- **Onde mora**: auxiliar de skill → `.claude/skills/<skill>/scripts/`; pipeline/curadoria reusada fora de skill → `scripts/`.
- **Como rodar**: sempre `uv run python <script>` (nem `python` nem `python3`). Exceção: no CI (`.github/workflows/*`) é `python3` — não mudar.
- **Lib madura > wrapper caseiro**: para HTML↔MD, YAML/TOML, slugify, datas etc., propor `uv add <pkg>` antes de escrever parser próprio de ~30+ linhas.
- **Conversores já existentes** (checar `ls scripts/convert_*` antes de criar outro):
  - `.doc`/`.docx` → `uv run python scripts/convert_doc_to_md.py <dir>`
  - `.pdf` → `./scripts/convert_pdf_to_md.sh <arquivo.pdf>` (`marker`; `USE_LLM=1` para layout sujo, exige `GEMINI_API_KEY` no `.env`). **Não** usar markitdown para PDF.
  - `.pdf` escaneado (sem camada de texto; o `convert_pdf_to_md.sh` recusa com exit 2) → `./scripts/ocr_pdf_to_md.sh <arquivo.pdf> <idioma> "<H1>" "<cabeçalho>"` (OCR Vision do macOS, paralelo; cabeçalho registra que é OCR sem revisão).
  - `.epub` → `uv run python scripts/convert_epub_to_md.py <arquivo-ou-dir>`; depois `scripts/normalize_raw_layout.py` para o layout de `raw/`.
  - YouTube → `/yt` ou `/yt-bulk`, nunca conversor genérico.
- **Áudio e vídeo → wiki, um caminho só**: (1) *transcrever*: com legenda no YouTube, `/yt` (lote: `/yt-bulk`); sem legenda ou com áudio antigo, `mlx-whisper` large-v3 local, no molde de `scripts/pinga_fogo.py`; (2) *revisar*: conferir por código se todo o áudio foi coberto e ler os trechos de música, onde o modelo inventa texto; (3) `/ingest` do `.md` em `raw/`. Só o passo 1 muda com a origem.
- **Lote longo**: o progresso é o que já está no disco (saída existente = item feito), não um manifest à parte. Conversor ou download novo pula a saída que já existe.
- **Lacunas e índices**: `scripts/lacunas.py capitulos` (capítulos do Pentateuco sem citação) e `links` (links sem volta); `scripts/build_nt_index.py --check` (índices do NT); `scripts/auditar_aspas.py` (aspa de obra complementar × `raw/`).
- **Busca do site**: motor em `quartz-overrides/components/scripts/busca.ts`; índice por seção emitido por `quartz-overrides/plugins/emitters/indiceBusca.ts` (`static/busca/`); palavras do leitor no campo `buscas:` (`scripts/gerar_buscas.py`) e, por questão e item de Kardec, em `data/buscas-trechos.json` (`--gerar-trechos` completa as que faltarem); consultas de conferência em `data/busca-casos.json` (`node scripts/testar_busca.mjs /tmp/quartz "consulta"` mostra o que uma consulta traz).
- **Posts do Instagram**: um lote por pasta em `instagram/` (`posts.json`); `uv run python scripts/gerar_posts.py <lote>` confere e monta imagens, legendas e `previa.html`. Página nova entra também em `wiki/instagram.md` (o link da bio), dentro de `%% %%` até o dia da postagem. Cada quadro é citação (`citacao`) ou explicação nossa (`texto`), nunca os dois; títulos dos quadros na mesma pessoa. Publicar só depois da aprovação do Gabriel.
- **Buscadores e assistentes de IA**: endereço canônico e dados estruturados saem de `quartz-overrides/components/Head.tsx`; `static/robots.txt` e `scripts/gerar_llms.py` completam; `scripts/check_site.py` confere tudo no deploy.
- **Texto para o leitor**: título, rótulo de wikilink, data e links para `raw/` são ajustados no build por `scripts/prepare_reader.py` (última etapa de `deploy-wiki.yml` e `serve-local.sh`) — não corrigir isso à mão no markdown. As trilhas em sequência dependem do formato `## Sequência recomendada` + `### N. Título` + links em lista.
- **Lint em automação** (hooks, loops, `/land`): o script `.claude/skills/lint/scripts/lint_wiki.py`, nunca a skill `/lint` (que usa LLM).
