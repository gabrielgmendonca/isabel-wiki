#!/usr/bin/env bash
# Build local Quartz mirror do CI e sobe servidor em http://localhost:8080.
# Espelha os passos de BUILD de .github/workflows/deploy-wiki.yml (clone Quartz,
# copia conteúdo/config, link de citações, glossário <abbr>, direitos, build).
# NÃO roda os gates de lint/testes do CI — para isso use /lint e preflight.sh.
#
# Uso:  ./scripts/serve-local.sh            # build + serve
#       ./scripts/serve-local.sh --build    # só build, sem serve
#       ./scripts/serve-local.sh --clean    # apaga /tmp/quartz e refaz tudo

set -euo pipefail

QUARTZ_DIR="${QUARTZ_DIR:-/tmp/quartz}"
QUARTZ_VERSION="v4.4.0"
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"

MODE="${1:-serve}"

if [[ "$MODE" == "--clean" ]]; then
  echo "==> Limpando $QUARTZ_DIR"
  rm -rf "$QUARTZ_DIR"
  MODE="serve"
fi

if [[ ! -d "$QUARTZ_DIR" ]]; then
  echo "==> Clonando Quartz $QUARTZ_VERSION em $QUARTZ_DIR"
  git clone --depth 1 --branch "$QUARTZ_VERSION" \
    https://github.com/jackyzha0/quartz.git "$QUARTZ_DIR"
  echo "==> npm ci"
  (cd "$QUARTZ_DIR" && npm ci)
fi

if [[ ! -d "$QUARTZ_DIR/node_modules/minisearch" ]]; then
  echo "==> npm install minisearch (motor da busca)"
  (cd "$QUARTZ_DIR" && npm install --no-save minisearch@7.3.0)
fi

echo "==> Copiando conteúdo e configs"
rm -rf "$QUARTZ_DIR/content/wiki" "$QUARTZ_DIR/content/raw"
mkdir -p "$QUARTZ_DIR/content"
cp -r "$REPO_ROOT/wiki" "$QUARTZ_DIR/content/wiki"
cp -r "$REPO_ROOT/raw" "$QUARTZ_DIR/content/raw"
cp "$REPO_ROOT/index.md" "$QUARTZ_DIR/content/"
cp "$REPO_ROOT/logo-isabel.svg" "$QUARTZ_DIR/content/"
cp "$REPO_ROOT/static/robots.txt" "$QUARTZ_DIR/content/"
cp "$REPO_ROOT/static/icon.png" "$QUARTZ_DIR/quartz/static/icon.png"
cp "$REPO_ROOT/static/og-image.png" "$QUARTZ_DIR/quartz/static/og-image.png"
rm -rf "$QUARTZ_DIR/quartz/static/viz"
cp -r "$REPO_ROOT/static/viz" "$QUARTZ_DIR/quartz/static/viz"
cp "$REPO_ROOT/quartz.config.ts" "$QUARTZ_DIR/quartz.config.ts"
cp "$REPO_ROOT/quartz.layout.ts" "$QUARTZ_DIR/quartz.layout.ts"
cp -r "$REPO_ROOT/quartz-overrides/components/"* "$QUARTZ_DIR/quartz/components/"
cp -r "$REPO_ROOT/quartz-overrides/plugins/"* "$QUARTZ_DIR/quartz/plugins/"
uv run python "$REPO_ROOT/scripts/gerar_buscas.py" --emitir "$QUARTZ_DIR/quartz/static/buscas.json"
cp "$REPO_ROOT/quartz-overrides/styles/custom.scss" "$QUARTZ_DIR/quartz/styles/custom.scss"
cp "$REPO_ROOT/quartz-overrides/i18n/locales/pt-BR.ts" "$QUARTZ_DIR/quartz/i18n/locales/pt-BR.ts"

echo "==> Aplicando link_citations.py"
uv run python "$REPO_ROOT/scripts/link_citations.py" --apply "$QUARTZ_DIR/content/wiki"
uv run python "$REPO_ROOT/scripts/link_citations.py" --apply "$QUARTZ_DIR/content/index.md"

echo "==> Envolvendo termos do glossário em <abbr>"
uv run python "$REPO_ROOT/scripts/wrap_glossary_terms.py" --apply "$QUARTZ_DIR/content/wiki"

echo "==> Embeds do YouTube abrindo no tempo citado"
uv run python "$REPO_ROOT/scripts/embed_youtube_clips.py" --apply "$QUARTZ_DIR/content/wiki"

echo "==> Injetando avisos de direitos autorais"
uv run python "$REPO_ROOT/scripts/inject_copyright.py" --apply "$QUARTZ_DIR/content/wiki"

echo "==> Títulos, resumos e links para o leitor (sempre a última etapa)"
uv run python "$REPO_ROOT/scripts/prepare_reader.py" --apply "$QUARTZ_DIR/content"

echo "==> llms.txt"
uv run python "$REPO_ROOT/scripts/gerar_llms.py" "$QUARTZ_DIR/content"

if [[ "$MODE" == "--build" ]]; then
  echo "==> Build (sem serve)"
  (cd "$QUARTZ_DIR" && npx quartz build)
else
  echo "==> Build + serve em http://localhost:8080"
  (cd "$QUARTZ_DIR" && npx quartz build --serve)
fi
