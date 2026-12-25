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
- **Texto para o leitor**: título, rótulo de wikilink, data e links para `raw/` são ajustados no build por `scripts/prepare_reader.py` (última etapa de `deploy-wiki.yml` e `serve-local.sh`) — não corrigir isso à mão no markdown. As trilhas em sequência dependem do formato `## Sequência recomendada` + `### N. Título` + links em lista.
- **Lint em automação** (hooks, loops, `/land`): o script `.claude/skills/lint/scripts/lint_wiki.py`, nunca a skill `/lint` (que usa LLM).
