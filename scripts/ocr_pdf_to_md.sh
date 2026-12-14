#!/usr/bin/env bash
#
# ocr_pdf_to_md.sh — converte um PDF ESCANEADO (só imagem, sem camada de texto)
# em Markdown via OCR nativo do macOS (Vision), salvando o .md ao lado do PDF.
# Para PDF com camada de texto use convert_pdf_to_md.sh (marker).
#
# Uso:
#   ./scripts/ocr_pdf_to_md.sh <arquivo.pdf> <idioma> "<título H1>" "<cabeçalho md>" [jobs]
#
# Exemplo (dez/2026, Delanne, 532 pp., ~5 min com 8 jobs no M5):
#   ./scripts/ocr_pdf_to_md.sh raw/autores/gabriel-delanne/les-apparitions-...-tome-i-....pdf fr-FR \
#     "Les apparitions matérialisées — Tome I" "**Gabriel Delanne** · Paris, Leymarie, 1909"
#
# - <idioma>: código do Vision (fr-FR, pt-BR, en-US, it-IT...).
# - Vision roda no Neural Engine: ~2,6 s/página por processo, paralelo escala bem.
# - Layout (parágrafos, títulos, rodapé, nº de página impresso) em scripts/ocr_layout.py,
#   calibrado em prosa de 1 coluna; conferir o resultado em obras de layout diferente.
# - Erros de OCR da tipografia antiga (t→l) NÃO são corrigidos: registrar no cabeçalho.

set -euo pipefail

usage() { echo "Uso: $0 <arquivo.pdf> <idioma> \"<título H1>\" \"<cabeçalho md>\" [jobs]" >&2; exit 1; }
[ $# -ge 4 ] || usage
PDF="$1"; LANG_CODE="$2"; H1="$3"; HEADER="$4"; JOBS="${5:-8}"
[ -f "$PDF" ] || { echo "Erro: PDF não encontrado: $PDF" >&2; exit 1; }

SCRIPTS="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPTS/.." && pwd)"

# binário compilado em cache; recompila se o fonte mudou
BIN_DIR="${XDG_CACHE_HOME:-$HOME/.cache}/isabel"
BIN="$BIN_DIR/ocr_pdf"
mkdir -p "$BIN_DIR"
if [ ! -x "$BIN" ] || [ "$SCRIPTS/ocr_pdf.swift" -nt "$BIN" ]; then
  echo "→ Compilando ocr_pdf.swift"
  swiftc -O "$SCRIPTS/ocr_pdf.swift" -o "$BIN"
fi

PAGES="$(pdfinfo "$PDF" | awk '/^Pages:/ {print $2}')"
[ -n "$PAGES" ] || { echo "Erro: pdfinfo não leu o número de páginas" >&2; exit 1; }

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

echo "→ OCR de $PAGES páginas em $JOBS processos ($LANG_CODE)"
CHUNK=$(( (PAGES + JOBS - 1) / JOBS ))
PIDS=()
for (( i = 0; i < JOBS; i++ )); do
  FIRST=$(( i * CHUNK + 1 ))
  [ "$FIRST" -le "$PAGES" ] || break
  LAST=$(( FIRST + CHUNK - 1 )); [ "$LAST" -le "$PAGES" ] || LAST="$PAGES"
  "$BIN" "$PDF" "$LANG_CODE" "$FIRST" "$LAST" > "$TMP/$(printf '%03d' "$i").jsonl" &
  PIDS+=($!)
done
for p in "${PIDS[@]}"; do wait "$p"; done

GOT="$(cat "$TMP"/*.jsonl | wc -l | tr -d ' ')"
[ "$GOT" -eq "$PAGES" ] || { echo "Erro: OCR devolveu $GOT de $PAGES páginas" >&2; exit 1; }

OUT="${PDF%.[pP][dD][fF]}.md"
uv run --project "$REPO_ROOT" python "$SCRIPTS/ocr_layout.py" "$H1" "$HEADER" "$OUT" "$TMP"/*.jsonl
echo "✓ Markdown salvo em: $OUT ($(wc -l < "$OUT" | tr -d ' ') linhas)"
