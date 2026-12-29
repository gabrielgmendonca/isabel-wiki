#!/usr/bin/env python3
# Executar sempre com python3
"""
Lint determinístico da wiki IsAbel.

Roda todos os checks mecânicos da wiki e imprime
um JSON estruturado em stdout para consumo pela skill /lint.

Sem dependências externas — apenas stdlib.
"""

import argparse
import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from datetime import date, datetime
from functools import lru_cache
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

# Permitir `from _lib.wiki_utils import ...` (raiz em .claude/skills/)
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from _lib.wiki_utils import (  # noqa: E402
    INDEX_PATH,
    WIKI_DIR,
    collect_pages,
    find_wikilinks,
    page_key,
    parse_frontmatter,
    resolve_wikilink,
    strip_inline_code,
)

# Permitir `from _slug import ...` (top-level scripts/ do repo)
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
from _slug import (  # noqa: E402
    RAW_TOP_LEVEL_DIRS,
    canonical_for,
    has_artifact_marker,
    is_canonical_slug,
)
from kardec_structure import (  # noqa: E402
    SIGLA_NORM,
    load_structures,
    resolve_locus,
)
from link_citations import KARDEC_RE  # noqa: E402
from auditar_aspas import auditar as _auditar_aspas  # noqa: E402
from cite import le_chapter_questions, literal_text  # noqa: E402
from reverse_locus import (  # noqa: E402
    _ELISION_RE,
    classify,
    normalize as _normalize_quote,
    word_coverage as _word_coverage,
)

STALE_DAYS = 14

# A listagem linear da wiki vive em wiki/sinteses/catalogo.md. A home (index.md)
# virou landing minimalista de trilhas e não é mais fonte de catálogo.
CATALOG_PATH = WIKI_DIR / "sinteses" / "catalogo.md"


def _collect_catalog_targets() -> set[str]:
    targets: set[str] = set()
    if not CATALOG_PATH.exists():
        return targets
    text = CATALOG_PATH.read_text(encoding="utf-8")
    for _, target in find_wikilinks(text):
        if not target.startswith("wiki/"):
            continue
        # Normalizar [[wiki/conceitos/leis-morais]] para a key real do index.md
        # quando o link aponta para uma pasta com index.md.
        resolved = resolve_wikilink(target)
        if resolved.exists() and resolved.name == "index.md" and not target.endswith("/index"):
            targets.add(str(resolved.with_suffix("")))
        else:
            targets.add(target)
    return targets


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

# Corpus de fonte publicado verbatim (Bíblia NT + Pentateuco): o próprio texto é
# a fonte, sem ## Fontes, sem tags tema/*, fora do catálogo curado, e não auditado
# por links/órfãos como as páginas curadas. Espelha o tratamento da Bíblia.
_CORPUS_TIPOS = {
    "capitulo-biblico", "livro-biblico",
    "capitulo-pentateuco", "obra-pentateuco",
}


def check_broken_links(pages: list[Path]) -> dict:
    """Check 4 — wikilinks apontando para arquivos inexistentes."""
    items = []
    sources = list(pages)
    if INDEX_PATH.exists():
        sources.append(INDEX_PATH)
    for page in sources:
        fm, _ = parse_frontmatter(page)
        # Capítulos do Pentateuco são texto verbatim do raw, que traz marcadores
        # de nota de rodapé `[[1]](#_ftnref1)` — wikilinks aparentes que não são
        # cross-links curados. Não auditar (alterá-los mexeria no texto do Kardec).
        if fm.get("tipo") == "capitulo-pentateuco":
            continue
        text = page.read_text(encoding="utf-8")
        for lineno, target in find_wikilinks(text):
            resolved = resolve_wikilink(target)
            if not resolved.exists():
                items.append({
                    "source": str(page),
                    "line": lineno,
                    "target": target,
                })
    return {"severity": "error", "count": len(items), "items": items}


def check_orphan_pages(pages: list[Path]) -> dict:
    """Check 2 — páginas sem nenhum link de entrada (excluindo index.md como fonte).

    Páginas com `index: false` no frontmatter são excluídas — landings/meta-índices
    cuja função é receber visitas via Explorer/breadcrumb, não via wikilink.
    """
    excluded_keys: set[str] = set()
    for p in pages:
        fm, _ = parse_frontmatter(p)
        if str(fm.get("index", "")).lower() == "false":
            excluded_keys.add(page_key(p))
        if fm.get("tipo") in _CORPUS_TIPOS:
            excluded_keys.add(page_key(p))

    all_keys = {page_key(p) for p in pages} - excluded_keys
    incoming: dict[str, list[str]] = {k: [] for k in all_keys}

    for page in pages:
        text = page.read_text(encoding="utf-8")
        src = page_key(page)
        for _, target in find_wikilinks(text):
            key = target.rstrip("/")
            if key not in incoming:
                # Pasta com index.md: [[wiki/conceitos/leis-morais]] resolve para
                # wiki/conceitos/leis-morais/index.
                folder_key = key + "/index"
                if folder_key in incoming:
                    key = folder_key
            if key in incoming and key != src:
                incoming[key].append(str(page))

    orphans = [k for k, sources in incoming.items() if not sources]
    items = [{"path": k + ".md"} for k in sorted(orphans)]
    return {"severity": "warning", "count": len(items), "items": items}


def check_fontes_section(pages: list[Path]) -> dict:
    """Check 5 — ## Fontes ausente ou vazia.

    Skip: `capitulo-biblico` e `livro-biblico` — o próprio texto é a fonte.
    """
    items = []
    for page in pages:
        fm, _ = parse_frontmatter(page)
        if fm.get("tipo") in _CORPUS_TIPOS:
            continue
        text = page.read_text(encoding="utf-8")
        match = re.search(r"^## Fontes\s*$", text, re.MULTILINE)
        if not match:
            items.append({"path": str(page), "detail": "seção ## Fontes ausente"})
            continue
        # Conteúdo entre ## Fontes e próximo ## (ou EOF)
        after = text[match.end():]
        next_section = re.search(r"^## ", after, re.MULTILINE)
        content = after[:next_section.start()] if next_section else after
        non_blank = [l for l in content.strip().splitlines() if l.strip()]
        if not non_blank:
            items.append({"path": str(page), "detail": "seção ## Fontes vazia"})
    return {"severity": "warning", "count": len(items), "items": items}


def check_catalogo_broken(pages: list[Path]) -> dict:
    """Check 7a — catalogo.md aponta para arquivos inexistentes (erro)."""
    catalog_targets = _collect_catalog_targets()
    disk_keys = {page_key(p) for p in pages}
    in_catalog_not_on_disk = sorted(catalog_targets - disk_keys)
    items = [{"detail": f"no catálogo mas arquivo não existe: {p}"} for p in in_catalog_not_on_disk]
    return {"severity": "error", "count": len(items), "items": items}


def check_catalogo_missing(pages: list[Path]) -> dict:
    """Check 7b — arquivos em wiki/ ausentes do catalogo.md (aviso).

    Páginas com `index: false` no frontmatter são excluídas explicitamente.
    """
    catalog_targets = _collect_catalog_targets()

    disk_keys = set()
    for p in pages:
        fm, _ = parse_frontmatter(p)
        if str(fm.get("index", "")).lower() == "false":
            continue
        if fm.get("tipo") in _CORPUS_TIPOS:
            continue
        disk_keys.add(page_key(p))

    on_disk_not_in_catalog = sorted(disk_keys - catalog_targets)
    items = [{"detail": f"arquivo existe mas falta no catálogo: {p}"} for p in on_disk_not_in_catalog]
    return {"severity": "warning", "count": len(items), "items": items}


def check_rascunho_stale(pages: list[Path]) -> dict:
    """Check 8 — páginas com status: rascunho há mais de STALE_DAYS."""
    today = date.today()
    items = []
    for page in pages:
        fm, _ = parse_frontmatter(page)
        if fm.get("status") != "rascunho":
            continue
        atualizado = fm.get("atualizado_em", "")
        try:
            dt = datetime.strptime(atualizado, "%Y-%m-%d").date()
            days = (today - dt).days
        except ValueError:
            days = -1  # data inválida — reportar também
        if days > STALE_DAYS or days < 0:
            items.append({
                "path": str(page),
                "atualizado_em": atualizado,
                "dias": days,
            })
    return {"severity": "warning", "count": len(items), "items": items}


def check_divergencias_aberta(pages: list[Path]) -> dict:
    """Check 1 — divergências com status: aberta que parecem incompletas.

    Divergências com status: aberta são intencionais (o conflito teológico
    permanece em aberto). Só sinaliza aquelas com corpo < 20 linhas, que
    sugerem stub/análise pendente.
    """
    div_dir = WIKI_DIR / "divergencias"
    items = []
    if not div_dir.exists():
        return {"severity": "info", "count": 0, "items": []}
    for page in div_dir.glob("*.md"):
        fm, _ = parse_frontmatter(page)
        if fm.get("status") != "aberta":
            continue
        text = page.read_text(encoding="utf-8")
        # Contar linhas após frontmatter
        in_fm = False
        body_lines = 0
        for line in text.splitlines():
            if line.strip() == "---":
                in_fm = not in_fm
                continue
            if not in_fm:
                if line.strip():
                    body_lines += 1
        if body_lines >= 20:
            continue  # análise completa, não é issue
        items.append({
            "path": str(page),
            "body_lines": body_lines,
            "possibly_incomplete": True,
        })
    return {"severity": "info", "count": len(items), "items": items}


def _collect_missing_concepts(pages: list[Path]) -> dict[str, list[dict]]:
    """Agrega wikilinks para wiki/conceitos/X onde X.md não existe.

    Retorna dict[target, list[{source, line}]] preservando todas as ocorrências
    (sem deduplicar por source) para que `frequent_missing_concepts` possa
    contar páginas distintas que referenciam o mesmo conceito.
    """
    refs: dict[str, list[dict]] = {}
    all_sources = list(pages) + [INDEX_PATH]
    for page in all_sources:
        if not page.exists():
            continue
        text = page.read_text(encoding="utf-8")
        for lineno, target in find_wikilinks(text):
            if not target.startswith("wiki/conceitos/"):
                continue
            if resolve_wikilink(target).exists():
                continue
            refs.setdefault(target, []).append({"source": str(page), "line": lineno})
    return refs


def check_missing_concept_pages(pages: list[Path]) -> dict:
    """Check 3 — links para wiki/conceitos/X onde X.md não existe.

    Agrupado por target com contagem de páginas distintas que o referenciam.
    `frequent_missing_concepts` filtra esta lista por count >= 5.
    """
    refs = _collect_missing_concepts(pages)
    items = []
    for target in sorted(refs):
        sources = refs[target]
        unique_sources = sorted({s["source"] for s in sources})
        items.append({
            "target": target,
            "count": len(unique_sources),
            "sources": unique_sources[:3],
            "first_seen_in": sources[0]["source"],
            "line": sources[0]["line"],
        })
    return {"severity": "info", "count": len(items), "items": items}


FREQUENT_MISSING_THRESHOLD = 5


def check_frequent_missing_concepts(pages: list[Path]) -> dict:
    """Check — conceitos referenciados em FREQUENT_MISSING_THRESHOLD+ páginas mas sem página própria.

    Subconjunto warning-level de `missing_concept_pages`: indica conceitos que
    já circulam pelo corpo da wiki como wikilink mas continuam sem página, e
    portanto têm prioridade alta para virar página própria.
    """
    refs = _collect_missing_concepts(pages)
    items = []
    for target in sorted(refs):
        unique_sources = sorted({s["source"] for s in refs[target]})
        if len(unique_sources) >= FREQUENT_MISSING_THRESHOLD:
            items.append({
                "target": target,
                "count": len(unique_sources),
                "sources": unique_sources,
            })
    return {"severity": "warning", "count": len(items), "items": items}


# ── conceito EXISTE, é nomeado na prosa, e não é linkado ─────────────────────
#
# O espelho do `missing_concept_pages` (link → página inexistente). Era o
# "eixo 4" da /critica: um agente Opus re-derivava isto página a página, e o
# achado ainda ia parar na fila de decisão humana do ROADMAP §11. É código —
# a página existe ou não existe; o nome aparece ou não aparece. Aqui é grátis e
# roda em todo push (ROADMAP §5, princípio das 3 camadas).

# Nome curto demais é vocabulário ambiente, não cross-ref ("fé", "alma", "Deus").
UNLINKED_CONCEPT_MIN_LEN = 6

# O sinal útil é TF-IDF, não "mencionou". A versão ingênua ("conceito existe e é
# nomeado → linkar") rende 3198 achados em 768 páginas — ruído que ninguém age.
# O que vale é conceito ESPECÍFICO (aparece em poucas páginas da wiki) e SALIENTE
# nesta página (nomeado mais de uma vez), e ainda assim sem link:
#
#   - `MAX_DF`: conceito nomeado em >3% das páginas é vocabulário ambiente
#     ("orgulho", "família", "humildade" — 100-200 páginas cada). Linkar toda
#     ocorrência polui em vez de conectar. Fração, não lista chumbada: conceito
#     que virar ambiente sai sozinho conforme a wiki cresce.
#   - `MIN_TF`: uma menção de passagem não merece link; duas ou mais indicam que
#     o conceito sustenta o argumento da página.
#
# Com estes limiares: 104 achados em 80 páginas — acionável, e a amostra é de
# cross-refs genuínos (LE parte 1 cap. IV nomeia "princípio vital" 11× sem link).
UNLINKED_CONCEPT_MAX_DF = 0.03
UNLINKED_CONCEPT_MIN_TF = 2

# TEXTO-FONTE — nunca sugerir wikilink aqui. São Kardec e a Bíblia verbatim; um
# wikilink no meio deles adultera a fonte primária. (É a mesma razão pela qual o
# `link_citations.py` roda sobre cópia em /tmp no CI, sem tocar o source.)
UNLINKED_CONCEPT_SKIP_TIPOS = {
    "capitulo-pentateuco",
    "capitulo-biblico",
    "livro-biblico",
}


def _linkable_prose(text: str) -> str:
    """Prosa onde um wikilink NOVO seria legítimo.

    Remove, nesta ordem: frontmatter, blocos de código, código inline, a seção
    `## Fontes`, os wikilinks já existentes e — o mais importante — as **linhas
    de citação (`>`)**. Enfiar um wikilink dentro de uma aspa literal de Kardec
    adulteraria a citação; o texto entre aspas é intocável.
    """
    body = re.sub(r"^---.*?^---", "", text, count=1, flags=re.DOTALL | re.MULTILINE)
    body = re.sub(r"^```.*?^```", "", body, flags=re.DOTALL | re.MULTILINE)
    body = strip_inline_code(body)
    fontes = re.search(r"^## Fontes\s*$", body, re.MULTILINE)
    if fontes:
        body = body[: fontes.start()]
    body = "\n".join(ln for ln in body.splitlines() if not ln.lstrip().startswith(">"))
    return re.sub(r"\[\[[^\]]+\]\]", " ", body)


def _fold(s: str) -> str:
    """minúsculas e sem acento — a wiki não é consistente: `wiki/conceitos/
    demonios.md` tem `# Demonios` no H1, e a prosa alheia escreve "demônios".
    Casar sem dobrar perderia justamente as ocorrências que interessam.
    Preserva `\\n` (só remove marcas combinantes), então a contagem de linha do
    texto dobrado continua válida para o original."""
    nfd = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in nfd if unicodedata.category(c) != "Mn")


@lru_cache(maxsize=1)
def _concept_names() -> tuple[tuple[str, str], ...]:
    """(nome_dobrado, target) de cada página-conceito, do mais longo ao mais curto.

    O nome vem do `# H1` (as páginas-conceito não têm `titulo:` no frontmatter);
    o slug é o fallback. Ordenar por comprimento decrescente faz a alternância do
    regex casar o nome mais específico primeiro ("lei de causa e efeito" antes de
    "lei").
    """
    out = []
    for page in sorted((WIKI_DIR / "conceitos").glob("*.md")):
        if page.stem == "index":  # índice do diretório — casaria a palavra "conceitos"
            continue
        text = page.read_text(encoding="utf-8")
        h1 = re.search(r"^#\s+(.+?)\s*$", text, re.MULTILINE)
        nome = h1.group(1).strip() if h1 else page.stem.replace("-", " ")
        if len(nome) < UNLINKED_CONCEPT_MIN_LEN:
            continue
        out.append((_fold(nome), f"wiki/conceitos/{page.stem}"))
    return tuple(sorted(set(out), key=lambda p: -len(p[0])))


def check_unlinked_concept_mention(pages: list[Path]) -> dict:
    """Check — página-conceito EXISTE, sustenta o argumento de outra página, e
    não é linkada.

    Uma menção só não basta (ver os limiares acima): exige conceito específico
    (df baixo) e saliente na página (tf >= 2), e que a página não linke aquele
    conceito em lugar nenhum — se já há link em "Páginas relacionadas", o
    cross-ref existe e o resto é polimento sem valor.

    Era o "eixo 4" da /critica: um agente Opus derivava isto página a página, e o
    achado ainda descia para a fila de decisão humana do §11. É código.
    """
    nomes = _concept_names()
    if not nomes:
        return {"severity": "info", "count": 0, "items": []}

    por_nome = dict(nomes)
    alt = "|".join(re.escape(n) for n, _ in nomes)
    rx = re.compile(rf"(?<!\w)({alt})(?!\w)")

    achados: list[dict] = []
    df: dict[str, set[str]] = {}  # conceito → páginas que o nomeiam (ligado ou não)

    for page in pages:
        fm, _ = parse_frontmatter(page)
        text = page.read_text(encoding="utf-8")
        proprio = f"wiki/{page.relative_to(WIKI_DIR)}".removesuffix(".md")
        linkados = {t.removesuffix(".md") for _, t in find_wikilinks(text)}

        tf: dict[str, int] = {}
        primeira: dict[str, tuple[str, int]] = {}
        prosa = _fold(_linkable_prose(text))
        for m in rx.finditer(prosa):
            target = por_nome[m.group(1)]
            tf[target] = tf.get(target, 0) + 1
            primeira.setdefault(
                target, (m.group(1), prosa[: m.start()].count("\n") + 1)
            )

        for target, n in tf.items():
            df.setdefault(target, set()).add(str(page))
            if target == proprio or target in linkados:
                continue
            # O texto-fonte entra no df (ele conta para a ubiquidade do conceito),
            # mas nunca vira achado: não se anota Kardec.
            if str(fm.get("tipo", "")) in UNLINKED_CONCEPT_SKIP_TIPOS:
                continue
            if n < UNLINKED_CONCEPT_MIN_TF:
                continue
            termo, linha = primeira[target]
            achados.append({
                "source": str(page),
                "target": target,
                "termo": termo,
                "mencoes": n,
                "line": linha,
            })

    teto_df = max(1, int(len(pages) * UNLINKED_CONCEPT_MAX_DF))
    ambiente = {t for t, ps in df.items() if len(ps) > teto_df}

    items = sorted(
        (a for a in achados if a["target"] not in ambiente),
        key=lambda a: (-a["mencoes"], a["source"]),
    )
    return {"severity": "info", "count": len(items), "items": items}


# Tipos doutrinários onde citação é esperada. obras/personalidades/sinteses/divergencias
# têm estrutura própria (descritivos, comparativos, meta) e são excluídos do check.
LOW_CITATION_TIPOS = {"conceito", "aprofundamento", "questao"}
LOW_CITATION_MIN_WORDS = 200
LOW_CITATION_MIN_CITATIONS = 2

# Citações reconhecidas para `low_citations`: parentéticas com sigla do Pentateuco /
# complementares Kardec (`cf.` opcional), livros bíblicos canônicos por nome ou
# abreviação ACF (com prefixo opcional `S.`/`São`), ou autor/médium + obra em itálico.
# Para RE/LM/ESE/Gênese, aceita também sigla seguida de espaço + marcador estrutural
# (ex.: `(RE dez/1868)`, `(LM cap. XXIX)`) — forma curta de uso editorial.
_CITATION_COUNT_RE = re.compile(
    r"\((?:cf\.\s+)?(?:LE|LM|ESE|C&I|Gênese|RE|OPE|OQE)"
    r"(?:\s*[,)]"
    r"|\s+(?:caps?\.|q\.|item|p\.|\d|jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez))"
    r"|\((?:cf\.\s+)?(?:S\.\s+|São\s+|Sta\.\s+|Santa\s+)?"
    r"(?:Mateus|Marcos|Lucas|João|Atos|Romanos|Tiago|Hebreus|Apocalipse"
    r"|1?-?\s*Coríntios|2-?\s*Coríntios|Gálatas|Efésios|Filipenses|Colossenses"
    r"|1?-?\s*Tessalonicenses|2-?\s*Tessalonicenses|1?-?\s*Timóteo|2-?\s*Timóteo"
    r"|Tito|Filemom|1?-?\s*Pedro|2-?\s*Pedro|1?-?\s*João|2-?\s*João|3-?\s*João|Judas"
    # Abreviações ACF: Mt, Mc, Lc, Jo, At, Rm, 1Co, 2Co, Gl, Ef, Fp, Cl,
    # 1Ts, 2Ts, 1Tm, 2Tm, Tt, Fm, Hb, Tg, 1Pe, 2Pe, 1Jo, 2Jo, 3Jo, Jd, Ap.
    r"|Mt|Mc|Lc|Jo|At|Rm|[123]?Co|Gl|Ef|Fp|Cl|[12]?Ts|[12]?Tm"
    r"|Tt|Fm|Hb|Tg|[12]?Pe|[123]?Jo|Jd|Ap)"
    r"[,\s]+\d"
    r"|\([A-ZÀ-Ú][^)]*?,\s*\*[^*]+\*"
)


def _body_for_metrics(text: str) -> str:
    """Retorna o corpo da página sem frontmatter, ## Fontes e inline code."""
    body = re.sub(r"^---.*?^---", "", text, count=1, flags=re.DOTALL | re.MULTILINE)
    body = strip_inline_code(body)
    fontes = re.search(r"^## Fontes\s*$", body, re.MULTILINE)
    if fontes:
        body = body[: fontes.start()]
    return body


def check_low_citations(pages: list[Path]) -> dict:
    """Check — páginas doutrinárias com corpo substantivo mas poucas citações.

    Aplica-se a `tipo: conceito | aprofundamento | questao`. Páginas com
    body >= LOW_CITATION_MIN_WORDS palavras e menos de
    LOW_CITATION_MIN_CITATIONS citações reconhecidas são candidatas a
    enriquecimento. Tipos descritivos (`obra`, `personalidade`) e meta
    (`sintese`, `divergencia`) são excluídos.
    """
    items = []
    for page in pages:
        fm, _ = parse_frontmatter(page)
        if fm.get("tipo") not in LOW_CITATION_TIPOS:
            continue
        if str(fm.get("index", "")).lower() == "false":
            continue
        body = _body_for_metrics(page.read_text(encoding="utf-8"))
        n_words = len(re.findall(r"\b\w+\b", body))
        if n_words < LOW_CITATION_MIN_WORDS:
            continue
        n_cit = len(_CITATION_COUNT_RE.findall(body))
        if n_cit < LOW_CITATION_MIN_CITATIONS:
            items.append({
                "path": str(page),
                "tipo": fm.get("tipo"),
                "words": n_words,
                "citations": n_cit,
            })
    return {"severity": "warning", "count": len(items), "items": items}


def _normalize_tag(tag: str) -> str:
    """Lowercase + sem diacríticos, para detectar variantes de mesma raiz."""
    import unicodedata
    s = unicodedata.normalize("NFKD", tag)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.lower()


def _stem_tag(tag: str) -> str:
    """Stem ingênuo: remove plural pt-br trivial (-s, -es) para detectar par singular/plural."""
    n = _normalize_tag(tag)
    if len(n) > 4 and n.endswith("es"):
        return n[:-2]
    if len(n) > 3 and n.endswith("s"):
        return n[:-1]
    return n


# Pares plural/singular intencionais — a wiki usa ambos como conceitos distintos:
# singular tagga páginas de instância (uma parábola, um apóstolo); plural tagga
# índices/coletivos/comparativos. Exemplo: "evangelho" (método) vs "evangelhos"
# (os 4 textos), "parabola" (uma parábola) vs "parabolas" (índice e trilhas).
NAMING_STEM_ALLOWLIST: set[tuple[str, str]] = {
    ("evangelho", "evangelhos"),
    ("apostolo", "apostolos"),
    ("espirito", "espiritos"),
    ("parabola", "parabolas"),
}


def check_naming_consistency(pages: list[Path]) -> dict:
    """Check — tags equivalentes registradas com nomenclaturas inconsistentes.

    Detecta dois padrões em frontmatter `tags`:
    a) variantes que normalizam para a mesma forma (lowercase + sem diacríticos)
       — ex.: `perispirito` vs `perispírito`;
    b) pares singular/plural com mesmo stem que aparecem em pelo menos 2 páginas
       cada — ex.: `parabola` vs `parabolas` (e ambos circulam) sugerem
       indecisão sobre qual é a tag canônica. Pares declarados em
       NAMING_STEM_ALLOWLIST são intencionais (significados distintos).
    """
    from collections import defaultdict

    tag_pages: dict[str, set[str]] = defaultdict(set)
    for page in pages:
        fm, _ = parse_frontmatter(page)
        tags = fm.get("tags", [])
        if isinstance(tags, str):
            tags = [tags]
        for t in tags:
            tag_pages[t].add(str(page))

    items: list[dict] = []

    # (a) variantes case/diacrítico
    norm_groups: dict[str, set[str]] = defaultdict(set)
    for t in tag_pages:
        norm_groups[_normalize_tag(t)].add(t)
    for norm, variants in sorted(norm_groups.items()):
        if len(variants) > 1:
            items.append({
                "kind": "case_or_accent",
                "normalized": norm,
                "variants": sorted(variants),
                "counts": {v: len(tag_pages[v]) for v in sorted(variants)},
            })

    # (b) pares singular/plural com ambos circulando
    stem_groups: dict[str, set[str]] = defaultdict(set)
    for t in tag_pages:
        stem_groups[_stem_tag(t)].add(_normalize_tag(t))
    seen_pairs: set[tuple[str, str]] = set()
    for stem, variants in sorted(stem_groups.items()):
        if len(variants) < 2:
            continue
        ordered = sorted(variants, key=len)
        for i in range(len(ordered)):
            for j in range(i + 1, len(ordered)):
                a, b = ordered[i], ordered[j]
                pair = (a, b) if a < b else (b, a)
                if pair in NAMING_STEM_ALLOWLIST or pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                count_a = sum(len(tag_pages[t]) for t in tag_pages if _normalize_tag(t) == a)
                count_b = sum(len(tag_pages[t]) for t in tag_pages if _normalize_tag(t) == b)
                if count_a >= 2 and count_b >= 2:
                    items.append({
                        "kind": "plural_singular",
                        "stem": stem,
                        "variants": [a, b],
                        "counts": {a: count_a, b: count_b},
                    })

    return {"severity": "warning", "count": len(items), "items": items}


# Padrões válidos de citação (CLAUDE.md §3 + variantes reais)
_CITATION_VALID = [
    # LE
    r"\(LE,\s*q\.\s*\d+",
    r"\(LE,\s*Introdução",
    r"\(LE,\s*Conclusão",
    r"\(LE,\s*Prolegômenos",
    r"\(LE,\s*Nota\s",
    r"\(LE,\s*Parte\s*\d",
    r"\(LE,\s*[12][ªa]\s*parte",
    # LM
    r"\(LM,\s*[12][ªa]\s*parte",
    r"\(LM,\s*caps?\.\s*[IVXLC]+",
    r"\(LM,\s*Introdução",
    # ESE
    r"\(ESE,\s*caps?\.\s*[IVXLC]+",
    r"\(ESE,\s*Introdução",
    r"\(ESE,\s*Prefácio",
    # C&I
    r"\(C&I,\s*[12][ªa]\s*parte",
    r"\(C&I,\s*Prefácio",
    r"\(C&I,\s*Introdução",
    # Gênese
    r"\(Gênese,\s*caps?\.\s*[IVXLC]+",
    r"\(Gênese,\s*Introdução",
    r"\(Gênese,\s*Prefácio",
    # Complementares
    r"\(RE,\s*",
    r"\(OPE,\s*",
    r"\(OQE,\s*",
    # Referências contextuais genéricas (ano de publicação ou marcador estrutural)
    r"\((LE|LM|ESE|C&I|Gênese|RE|OPE|OQE),\s*\d{4}",
    r"\((LE|LM|ESE|C&I|Gênese|RE|OPE|OQE),\s*(epígrafe|subtítulo|Prolegômenos)",
]
_VALID_RE = re.compile("|".join(_CITATION_VALID))

# Siglas que indicam citação doutrinária
_BOOK_SIGLAS = re.compile(
    r"\((LE|LM|ESE|C&I|Gênese|RE|OPE|OQE)\s*,"
)


def check_citation_format(pages: list[Path]) -> dict:
    """Check 6 — citações com sigla conhecida mas formato não reconhecido.

    Conteúdo dentro de backticks é ignorado para evitar falsos positivos em
    exemplos/placeholders como `(LE, q. N)` ou `(LM, Nª parte, cap. X)`.
    """
    items = []
    for page in pages:
        fm, _ = parse_frontmatter(page)
        # Texto verbatim do raw: citações bíblicas inline ("(Gênese, 1:28)") não
        # são citações Kardec malformadas — são o próprio Kardec citando a Bíblia.
        if fm.get("tipo") in _CORPUS_TIPOS:
            continue
        text = strip_inline_code(page.read_text(encoding="utf-8"))
        for i, line in enumerate(text.splitlines(), 1):
            for m in _BOOK_SIGLAS.finditer(line):
                # Extrair a citação completa entre parênteses
                start = m.start()
                depth = 0
                end = start
                for j in range(start, len(line)):
                    if line[j] == "(":
                        depth += 1
                    elif line[j] == ")":
                        depth -= 1
                        if depth == 0:
                            end = j + 1
                            break
                citation = line[start:end]
                if not _VALID_RE.search(citation):
                    items.append({
                        "path": str(page),
                        "line": i,
                        "citation": citation,
                    })
    return {"severity": "warning", "count": len(items), "items": items}


def check_citation_resolves(pages: list[Path]) -> dict:
    """Check — citações (sigla, ref) cujo locus não existe na obra-fonte.

    Camada baixa da verificação de fidelidade: bate cada citação ao Pentateuco
    contra a estrutura real da obra (parts, chapters, intro_items, range de
    questão). Captura typo de número, sigla com parte que não existe e cap.
    fora do range. **Não** verifica se o trecho citado sustenta a afirmação —
    essa é a versão estrita, que exige granularidade questão/item em `raw/`
    (§4 do ROADMAP).

    Skip por design (mesma política de `check_canonical_names`):
    - Citações em blockquote (transcrição literal de outra fonte).
    - Citações em inline/fenced code (exemplo/placeholder).
    - Siglas sem estrutura carregada (RE, OPE, OQE, complementares).

    **Wikilinks não são strippados**: citações dentro de `[[obras/X|(LE q. N)]]`
    são reais e devem ser validadas; mais importante, encadear a próxima sigla
    via wikilink-com-alias (`…; [[wiki/obras/ceu-e-inferno|C&I]] 1ª parte cap. IX`)
    é padrão idiomático na wiki — NEXT_SIGLA_RE precisa ver `|<sigla>` para
    truncar corretamente.
    """
    structures = load_structures()
    items: list[dict] = []
    for page in pages:
        text = page.read_text(encoding="utf-8")
        # Frontmatter pode ter `fontes: [LE, ...]` sem parêntese — não casa
        # KARDEC_RE — então skip-frontmatter explícito é desnecessário.
        body = strip_inline_code(text)
        body = _strip_blockquotes(body)
        for i, line in enumerate(body.splitlines(), 1):
            for m in KARDEC_RE.finditer(line):
                sigla = SIGLA_NORM.get(m.group("sigla"), m.group("sigla"))
                structure = structures.get(sigla)
                if structure is None:
                    continue
                ok, reason = resolve_locus(m.group("sigla"), m.group("rest"), structure)
                if not ok:
                    items.append({
                        "path": str(page),
                        "line": i,
                        "citation": m.group(0),
                        "reason": reason,
                    })
    # severity "error": locus do Pentateuco que não resolve é citação falsa de
    # Kardec — bloqueia o deploy e reprova o PR (lint-pr.yml / deploy-wiki.yml),
    # não só registra aviso. Captura typo de número, parte inexistente e cap.
    # fora do range; NÃO captura deturpação semântica (ROADMAP §4).
    return {"severity": "error", "count": len(items), "items": items}


_LE_RANGE_RE = re.compile(r"(?<![\d:.])(\d{1,4})\s*[-–]\s*(\d{1,4})(?![\d:])")
_LE_CTX_RE = re.compile(r"\bLE\b|Livro dos Espíritos|\bq\.|quest", re.IGNORECASE)
_LEI_NOME_RE = re.compile(r"lei d[aeo]s? [a-zç]+", re.IGNORECASE)


def check_le_ranges(pages: list[Path]) -> dict:
    """Check (warning) — intervalo de questões do LE que quase coincide com um
    capítulo (começa na 1ª questão e erra o fim por até 3), ou que leva o nome de
    uma lei moral e invade o capítulo seguinte. Os limites vêm do texto do LE, não
    de tabela: "Lei do Progresso (LE, q. 776–800)" termina de fato na 802.
    """
    caps = {ini: (titulo, fim) for titulo, ini, fim in le_chapter_questions()}
    fins = {fim for _, fim in caps.values()}
    items: list[dict] = []
    for page in pages:
        if "biblia" in page.parts or "pentateuco" in page.parts:
            continue
        body = strip_inline_code(page.read_text(encoding="utf-8"))
        for i, line in enumerate(body.splitlines(), 1):
            for m in _LE_RANGE_RE.finditer(line):
                a, b = int(m[1]), int(m[2])
                if a < 60 or a not in caps or not _LE_CTX_RE.search(line):
                    continue  # nos capítulos iniciais, "1–13" é recorte comum
                titulo, fim = caps[a]
                rotulo = _LEI_NOME_RE.findall(_fold(line[max(0, m.start() - 60):m.start()]))
                quase = b not in fins and abs(b - fim) <= 3
                invade = b > fim and b in fins and any(r in _fold(titulo) for r in rotulo[-1:])
                if quase or invade:
                    items.append({
                        "path": str(page), "line": i, "range": m[0],
                        "detail": f"q. {m[0]}: o capítulo \"{titulo}\" vai de {a} a {fim}",
                    })
    return {"severity": "warning", "count": len(items), "items": items}


# ─── check_literal_quote_exists ────────────────────────────────────────────────
# Aspa literal (reta "…" ou curva “…”) imediatamente seguida de uma citação Kardec.
# Captura o conteúdo da aspa (grupo 1) e o parêntese candidato (grupo 2); o
# parêntese é revalidado por KARDEC_RE para confirmar que é citação ao Pentateuco.
_QUOTE_BEFORE_CITE_RE = re.compile(
    r'["“]([^"”\n]{12,}?)["”]'      # aspa com ≥12 chars (pré-filtro bruto)
    r'[\s,.:;…–—*_-]*'              # liga até a citação (pontuação/espaço/ênfase — sem letras)
    r'(\([^)\n]*\))'                # parêntese seguinte (citação candidata)
)

# Pisos contra ruído de aspas curtas/triviais.
_MIN_WORDS = 5
# Abaixo desta fração de cobertura CONTÍGUA (ver reverse_locus.word_coverage) a
# aspa não bate verbatim com o locus citado — candidata a fabricação / locus
# errado / paráfrase. A classificação fina (e a sugestão do locus correto) vem de
# reverse_locus.classify. Conservador: 0.5 = metade da aspa ausente como trecho
# contíguo. _normalize_quote / _word_coverage / _ELISION_RE vêm de reverse_locus
# (fonte única — check e índice reverso usam matemática idêntica de cobertura).
_COVERAGE_MIN = 0.5


def _safe_mtime(p: Path) -> int:
    try:
        return p.stat().st_mtime_ns
    except OSError:
        return 0


_BQ_PREFIX_RE = re.compile(r"^\s*(?:>\s?)+")

# Wikilink com alias (`[[wiki/obras/livro-dos-espiritos|LE]]`) → só o alias. A sigla
# linkada à mão dentro do parêntese escondia a citação de `KARDEC_RE`, e a aspa
# que a antecede nunca era conferida (13 reprovadas em 5 páginas quando o scan
# passou a desembrulhar, 2026-10-10).
_WIKILINK_ALIAS_RE = re.compile(r"\[\[[^\]|]*\|([^\]]+)\]\]")


def _logical_lines(body: str) -> list[tuple[int, str]]:
    """Segmenta o corpo em unidades `(linha, texto)` para o scan de aspas.

    Fora de blockquote cada linha física é uma unidade — o número reportado é
    exato. Dentro de blockquote o marcador `>` é removido e as linhas do MESMO
    parágrafo são juntadas numa unidade só, ancorada na primeira linha.

    Os dois desvios em relação a ler o corpo linha a linha são necessários:

    1. **Blockquote não pode ser strippado** (o que `_strip_blockquotes` faz para
       os outros checks). Blockquote é justamente onde a aspa de Kardec se
       apresenta como transcrição literal — o `>` É a reivindicação de
       literalidade. Enquanto o scan os apagava, ~490 aspas em blockquote nunca
       foram verificadas (ROADMAP §12 Fase 3), e as fabricadas de
       `divergencias/escravidao-em-efesios-6` passaram batido.
    2. **Juntar o parágrafo** — `_QUOTE_BEFORE_CITE_RE` proíbe `\\n` dentro da
       aspa, então a transcrição pergunta/resposta do LE, que soft-wrap quebra
       entre duas linhas `>`, escaparia do regex (34 casos hoje).

    Callouts (`> [!warning] …`) entram no scan: aspa fabricada dentro de um
    callout é tão fabricada quanto fora dele.
    """
    units: list[tuple[int, str]] = []
    buf: list[str] = []
    buf_start = 0

    def flush() -> None:
        nonlocal buf
        if buf:
            units.append((buf_start, " ".join(buf)))
            buf = []

    for i, line in enumerate(body.splitlines(), 1):
        m = _BQ_PREFIX_RE.match(line)
        if not m:
            flush()
            units.append((i, line))
            continue
        content = line[m.end():].strip()
        if not content:  # `>` sozinho = quebra de parágrafo dentro do blockquote
            flush()
            continue
        if not buf:
            buf_start = i
        buf.append(content)
    flush()
    return units


def _scan_literal_quotes(pages: list[Path]) -> list[dict]:
    """Núcleo compartilhado por `check_literal_quote_exists` (info) e
    `check_quote_misattributed` (warning): varre `pages` por aspa literal de Kardec
    e classifica cada candidata pelo índice reverso. A varredura `difflib` sobre a
    obra inteira é cara — memoizada por (path, mtime) para que os dois checks rodem
    no mesmo lint sem dobrar o custo. Cada check filtra a fatia que lhe interessa.
    """
    key = tuple((str(p), _safe_mtime(p)) for p in pages)
    return list(_scan_literal_quotes_cached(key))


@lru_cache(maxsize=8)
def _scan_literal_quotes_cached(key: tuple[tuple[str, int], ...]) -> tuple[dict, ...]:
    """Para cada candidato (cobertura contígua < _COVERAGE_MIN no locus citado),
    `reverse_locus.classify` varre a obra inteira e anexa um veredicto:

    - **misattributed**: a aspa é verbatim em OUTRO locus → `suggested_locus` traz o
      `ref` correto (auto-corrigível: trocar o locus). Classe 2 do §12 — o erro
      mais comum dos itens diferidos do `/critica`, detectado sem LLM.
    - **fabricated**: a aspa não aparece contígua em locus nenhum da obra. Classe 1.
    - **paraphrase**: o melhor locus É o citado, mas a aspa o parafraseia (não é
      verbatim) → conserto é de-quote ou usar o texto literal.
    - **uncertain**: zona cinzenta → revisão humana.
    - **supported** é SUPRIMIDO (não vira item): o índice achou a aspa no próprio
      locus citado — o flag foi artefato de extração do `cite.py` em capítulo
      irregular (ESE cap. XXVIII, C&I 2ª parte). Elimina a maior fonte de FP.

    Conservador: só double-quotes adjacentes a citação Kardec **resolvível**;
    cobertura contígua (tolera acento/caixa/pontuação/elisão); piso de ≥5 palavras;
    skip em code; locus inválido → skip (coberto por `check_citation_resolves`).
    Wikilink com alias é desembrulhado antes do match (`([[…|LE]], q. 1)` conta).
    Blockquote **é** varrido (via `_logical_lines`) — é a forma em que a aspa de
    Kardec mais aparece, e era o ponto cego do check (ROADMAP §12 Fase 3).
    """
    items: list[dict] = []
    for path_str, _mtime in key:
        page = Path(path_str)
        text = page.read_text(encoding="utf-8")
        body = strip_inline_code(text)
        for i, line in _logical_lines(body):
            line = _WIKILINK_ALIAS_RE.sub(r"\1", line)
            for m in _QUOTE_BEFORE_CITE_RE.finditer(line):
                quote, citation = m.group(1), m.group(2)
                km = KARDEC_RE.search(citation)
                if not km:
                    continue
                locus = literal_text(km.group("sigla"), km.group("rest"))
                if locus is None:
                    continue  # locus inválido → responsabilidade do citation_resolves
                if len(_normalize_quote(_ELISION_RE.sub(" ", quote)).split()) < _MIN_WORDS:
                    continue  # aspa curta demais para afirmar fabricação
                coverage = _word_coverage(quote, locus)
                if coverage >= _COVERAGE_MIN:
                    continue
                verdict = classify(km.group("sigla"), km.group("rest"), quote, coverage)
                if verdict.label == "supported":
                    continue  # FP de extração: a aspa está no locus citado
                item = {
                    "path": str(page),
                    "line": i,
                    "quote": quote if len(quote) <= 120 else quote[:117] + "...",
                    "citation": citation,
                    "coverage": round(coverage, 2),
                    "classification": verdict.label,
                }
                if verdict.label == "misattributed" and verdict.suggested_ref:
                    suggested = f"({km.group('sigla')}, {verdict.suggested_ref})"
                    item["suggested_locus"] = suggested
                    item["suggested_coverage"] = round(verdict.suggested_coverage, 2)
                    # `detail` é o que o hook PostToolUse surfa na edição — torna a
                    # sugestão acionável sem abrir o JSON: locus citado → sugerido.
                    item["detail"] = (
                        f"{citation} → trocar por {suggested} "
                        f"(cob. {round(coverage, 2)}→{round(verdict.suggested_coverage, 2)})"
                    )
                items.append(item)
    return tuple(items)


def check_literal_quote_exists(pages: list[Path]) -> dict:
    """Check (info) — aspa literal de Kardec que parafraseia o locus citado ou cai
    na zona cinzenta (`paraphrase`/`uncertain`). As duas classes de sinal limpo
    têm gate próprio: `check_quote_misattributed` e `check_quote_fabricated`. Esta
    fatia segue `info`: o de-quote/reancoragem exige leitura.
    """
    items = [
        it for it in _scan_literal_quotes(pages)
        if it["classification"] in ("paraphrase", "uncertain")
    ]
    return {"severity": "info", "count": len(items), "items": items}


# Allowlist data-driven (não hardcoded) de aspas mal-atribuídas que foram
# verificadas À MÃO como corretas no locus citado — FPs do índice reverso. Cada
# entrada suprime um item de check_quote_misattributed. Adicionar/remover é edição
# de JSON. Ver ROADMAP §12 e memória feedback-checks-data-driven.
ASPAS_ACEITAS_PATH = Path(__file__).resolve().parents[4] / "data" / "citacao-aspas-aceitas.json"


def _load_aspas_aceitas() -> list[dict]:
    """Lista de aspas aceitas (FPs confirmados). Vazia se o arquivo sumir/quebrar
    — o check então não suprime nada (fail-open: prefere ruído a esconder erro)."""
    try:
        data = json.loads(ASPAS_ACEITAS_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    return data.get("aceitas", [])


_ASPAS_ACEITAS = _load_aspas_aceitas()


def _is_accepted_quote(item: dict) -> bool:
    """True se a aspa mal-atribuída consta da allowlist (path por sufixo + citação
    idêntica + trecho contido, tudo normalizado)."""
    path = item["path"].replace("\\", "/")
    quote_norm = _normalize_quote(item["quote"])
    for entry in _ASPAS_ACEITAS:
        entry_path = entry.get("path", "")
        if not entry_path or not path.endswith(entry_path):
            continue
        if entry.get("citation") != item["citation"]:
            continue
        needle = _normalize_quote(entry.get("quote_contem", ""))
        if needle and needle in quote_norm:
            return True
    return False


def check_quote_misattributed(pages: list[Path]) -> dict:
    """Check (error) — aspa literal de Kardec que é verbatim em OUTRO locus que
    não o citado. O conserto é trocar o `ref` pelo `suggested_locus` (verificável
    por `cite.py`). Hook na edição desde 2026-06-17; gate do CI desde 2026-12-25,
    com o backlog zerado e reconferido. FP lido à mão vai para a allowlist
    data-driven (`_is_accepted_quote`).
    """
    items = [
        it for it in _scan_literal_quotes(pages)
        if it["classification"] == "misattributed" and not _is_accepted_quote(it)
    ]
    return {"severity": "error", "count": len(items), "items": items}


def check_quote_fabricated(pages: list[Path]) -> dict:
    """Check (error) — aspa atribuída a Kardec que não aparece em lugar nenhum da
    obra citada (cobertura < `FABRICATED_MAX` no melhor locus). Conserto: usar o
    texto literal (`insert_quote.py`) ou tirar as aspas. Mesma allowlist da
    mal-atribuída.
    """
    items = [
        {**it, "detail": f"{it['citation']}: “{it['quote'][:60]}” não está na obra"}
        for it in _scan_literal_quotes(pages)
        if it["classification"] == "fabricated" and not _is_accepted_quote(it)
    ]
    return {"severity": "error", "count": len(items), "items": items}


def check_quote_in_cited_work(pages: list[Path]) -> dict:
    """Check (warning) — aspa de fora do Pentateuco que não está na obra citada
    (autor complementar, OPE/OQE, *Revista Espírita*, Bíblia). Compara com `raw/`
    via `scripts/auditar_aspas.py`; obra ausente de `raw/` é abstida.
    """
    achados, _ = _auditar_aspas(pages, linhas=_logical_lines)
    items = [
        {"path": a.path, "line": a.line, "quote": a.quote[:120], "citation": a.citation,
         "coverage": a.cobertura,
         "detail": f"{a.citation}: “{a.quote[:60]}” não encontrada em {a.fonte} (cob. {a.cobertura})"}
        for a in achados
    ]
    return {"severity": "warning", "count": len(items), "items": items}


def find_urls(text: str) -> list[tuple[int, str]]:
    """Retorna lista de (linha, url) para cada URL http(s) no texto."""
    results = []
    url_re = re.compile(r"https?://[^\s\)\]>\"'`]+")
    for i, line in enumerate(text.splitlines(), 1):
        for m in url_re.finditer(line):
            results.append((i, m.group(0).rstrip(".,;:!?")))
    return results


def check_broken_urls(pages: list[Path]) -> dict:
    """Check — URLs externas (http/https) que retornam erro ou timeout."""
    # Coletar todas as URLs únicas com suas origens
    url_sources: dict[str, list[dict]] = {}
    all_sources = list(pages) + [INDEX_PATH]
    for page in all_sources:
        text = page.read_text(encoding="utf-8")
        for lineno, url in find_urls(text):
            if url not in url_sources:
                url_sources[url] = []
            url_sources[url].append({"source": str(page), "line": lineno})

    items = []
    for url, sources in sorted(url_sources.items()):
        try:
            req = Request(url, method="HEAD", headers={"User-Agent": "IsAbel-Wiki-Lint/1.0"})
            resp = urlopen(req, timeout=10)
            status = resp.status
            if status >= 400:
                items.append({"url": url, "status": status, "sources": sources})
        except HTTPError as e:
            items.append({"url": url, "status": e.code, "sources": sources})
        except (URLError, OSError, ValueError) as e:
            items.append({"url": url, "status": str(e), "sources": sources})

    return {"severity": "warning", "count": len(items), "items": items}


# ---------------------------------------------------------------------------
# Tags — conjuntos canônicos
# ---------------------------------------------------------------------------

VALID_LEI_TAGS = {
    "lei/adoracao", "lei/trabalho", "lei/reproducao", "lei/conservacao",
    "lei/destruicao", "lei/sociedade", "lei/progresso", "lei/igualdade",
    "lei/liberdade", "lei/justica-amor-caridade",
}

VALID_GRAU_TAGS = {
    "grau/introdutorio", "grau/intermediario", "grau/avancado",
}

VALID_TEMA_TAGS = {
    "tema/deus", "tema/espiritos", "tema/encarnacao", "tema/mediunidade",
    "tema/moral", "tema/jesus", "tema/vida-futura", "tema/sociedade",
    "tema/livre-arbitrio", "tema/prece-caridade", "tema/sofrimento",
    "tema/historia-doutrina",
}

VALID_AUTOR_TAGS = {
    "autor/kardec", "autor/leon-denis", "autor/chico-xavier",
    "autor/emmanuel", "autor/andre-luiz", "autor/humberto-de-campos",
    "autor/joanna-de-angelis", "autor/divaldo-franco",
    "autor/bezerra-de-menezes", "autor/cairbar-schutel", "autor/hammed",
    "autor/paulo", "autor/joao", "autor/pedro", "autor/tiago",
    "autor/waldo-vieira", "autor/flammarion",
}

FONTES_TO_OBRA = {
    "LE": "obra/le", "LM": "obra/lm", "ESE": "obra/ese",
    "C&I": "obra/ci", "Gênese": "obra/genese",
    "OPE": "obra/ope", "OQE": "obra/oqe", "RE": "obra/re",
}

# Tipos de página que NÃO recebem grau/* (obras não têm grau próprio).
GRAU_EXEMPT_TIPOS = {"obra", "capitulo-biblico", "livro-biblico", "capitulo-pentateuco", "obra-pentateuco"}


def _is_trilha(page: Path, tags: list[str]) -> bool:
    """Trilhas (em wiki/trilhas/ ou marcadas com tag livre 'trilha') não recebem grau/*."""
    return "wiki/trilhas/" in str(page) or "trilha" in tags


def check_tag_taxonomy(pages: list[Path]) -> dict:
    """Check — tags lei/, obra/, grau/, tema/, autor/ devem pertencer a conjuntos canônicos."""
    items = []
    for page in pages:
        fm, _ = parse_frontmatter(page)
        # Corpus verbatim (Bíblia/Pentateuco): fontes: [LE] etc. é correto, mas
        # não recebe tag obra/ (não é página curada) — não cobrar a correspondência.
        if fm.get("tipo") in _CORPUS_TIPOS:
            continue
        tags = fm.get("tags", [])
        if isinstance(tags, str):
            tags = [tags]
        fontes = fm.get("fontes", [])
        if isinstance(fontes, str):
            fontes = [fontes]

        # Validar tags lei/
        for tag in tags:
            if tag.startswith("lei/") and tag not in VALID_LEI_TAGS:
                items.append({
                    "path": str(page),
                    "detail": f"tag lei/ inválida: {tag} (valores válidos: {', '.join(sorted(VALID_LEI_TAGS))})",
                })
            if tag.startswith("grau/") and tag not in VALID_GRAU_TAGS:
                items.append({
                    "path": str(page),
                    "detail": f"tag grau/ inválida: {tag} (valores válidos: {', '.join(sorted(VALID_GRAU_TAGS))})",
                })
            if tag.startswith("tema/") and tag not in VALID_TEMA_TAGS:
                items.append({
                    "path": str(page),
                    "detail": f"tag tema/ inválida: {tag} (valores válidos: {', '.join(sorted(VALID_TEMA_TAGS))})",
                })
            if tag.startswith("autor/") and tag not in VALID_AUTOR_TAGS:
                items.append({
                    "path": str(page),
                    "detail": f"tag autor/ inválida: {tag} (valores válidos: {', '.join(sorted(VALID_AUTOR_TAGS))})",
                })

        # Validar que obra/ tags são consistentes com fontes
        obra_tags = {t for t in tags if t.startswith("obra/")}
        expected_obra = {FONTES_TO_OBRA[f] for f in fontes if f in FONTES_TO_OBRA}

        # Tags obra/ que não correspondem a nenhuma fonte
        extra_obra = obra_tags - expected_obra
        for t in sorted(extra_obra):
            items.append({
                "path": str(page),
                "detail": f"tag {t} sem fonte correspondente no campo fontes",
            })

        # Fontes canônicas sem tag obra/ correspondente
        missing_obra = expected_obra - obra_tags
        for t in sorted(missing_obra):
            items.append({
                "path": str(page),
                "detail": f"fonte presente mas tag {t} ausente",
            })

        # grau/* não é permitido em obras nem em trilhas
        tipo = fm.get("tipo", "")
        if tipo in GRAU_EXEMPT_TIPOS or _is_trilha(page, tags):
            for t in sorted(t for t in tags if t.startswith("grau/")):
                items.append({
                    "path": str(page),
                    "detail": f"tag {t} não se aplica (obras/trilhas não têm grau próprio)",
                })

    return {"severity": "warning", "count": len(items), "items": items}


def _is_meta_tagged(fm: dict) -> bool:
    """Meta-páginas (tipo: sintese + tag 'meta') ficam fora de checks de cobertura."""
    tags = fm.get("tags", []) or []
    if isinstance(tags, str):
        tags = [tags]
    return fm.get("tipo") == "sintese" and "meta" in tags


def check_tag_coverage(pages: list[Path]) -> dict:
    """Check — páginas elegíveis devem ter ao menos 1 tag tema/* (info-level).

    Eleva sinal sobre páginas ainda sem eixo doutrinário marcado, alimentando
    passes incrementais de tagueamento. Skip explícito: trilhas (estruturais),
    meta-páginas (tipo: sintese + tag meta) e capítulos/livros bíblicos
    publicados (texto literal, taguear por capítulo seria ruído).
    """
    items = []
    for page in pages:
        fm, _ = parse_frontmatter(page)
        tags = fm.get("tags", []) or []
        if isinstance(tags, str):
            tags = [tags]
        if _is_trilha(page, tags) or _is_meta_tagged(fm):
            continue
        if fm.get("tipo") in _CORPUS_TIPOS:
            continue
        if not any(t.startswith("tema/") for t in tags):
            items.append({
                "path": str(page),
                "tipo": fm.get("tipo", ""),
                "detail": "página sem nenhuma tag tema/*",
            })
    return {"severity": "info", "count": len(items), "items": items}


PENTATEUCO_SLUGS = {
    "livro-dos-espiritos",
    "livro-dos-mediuns",
    "evangelho-segundo-o-espiritismo",
    "genese",
    "ceu-e-inferno",
}

EVANGELHOS_SLUGS = {
    "evangelho-segundo-mateus",
    "evangelho-segundo-marcos",
    "evangelho-segundo-lucas",
    "evangelho-segundo-joao",
}


def check_pentateuco_completo(pages: list[Path]) -> dict:
    """Check — Pentateuco deve ter os 5 arquivos canônicos (erro)."""
    obras_dir = WIKI_DIR / "obras"
    pentateuco_missing = [
        s for s in sorted(PENTATEUCO_SLUGS)
        if not (obras_dir / f"{s}.md").exists()
    ]
    items = []
    if pentateuco_missing:
        items.append({
            "detail": f"Pentateuco incompleto — faltam: {', '.join(pentateuco_missing)}",
        })
    return {"severity": "error", "count": len(items), "items": items}


def check_status_projeto(pages: list[Path]) -> dict:
    """Check — contagens prosa do 'Status do projeto' em index.md (info).

    Só reporta quando uma contagem está presente e divergente. Ausência é OK:
    métricas agora vivem em `wiki/sinteses/estatisticas-da-wiki.md`.
    """
    obras_dir = WIKI_DIR / "obras"
    obras_pages = sorted(obras_dir.glob("*.md")) if obras_dir.exists() else []
    n_complementares = sum(
        1 for o in obras_pages
        if o.stem not in PENTATEUCO_SLUGS and o.stem not in EVANGELHOS_SLUGS
    )
    # Páginas curadas = tudo sob wiki/ exceto o corpus bíblico (wiki/biblia/**) e a
    # landing page wiki/index.md. Os index.md de seção (wiki/<dir>/index.md) CONTAM —
    # só a landing page (parent == WIKI_DIR) sai. Mesma definição do gerador canônico
    # update_status.py (skill stats) — manter as duas em sincronia.
    total_paginas = sum(
        1 for p in pages
        if "biblia" not in p.parts
        and "pentateuco" not in p.parts
        and not (p.name == "index.md" and p.parent == WIKI_DIR)
    )
    text = INDEX_PATH.read_text(encoding="utf-8")
    items = []

    m_fontes = re.search(r"(\d+)\s*fontes?\s*complementares?", text)
    if m_fontes:
        idx_fontes = int(m_fontes.group(1))
        if idx_fontes != n_complementares:
            items.append({
                "detail": f"index.md diz {idx_fontes} fontes complementares, mas há {n_complementares}",
            })

    m_paginas = re.search(r"~?(\d+)\s*páginas?", text)
    if m_paginas:
        idx_paginas = int(m_paginas.group(1))
        if idx_paginas != total_paginas:
            items.append({
                "detail": f"index.md diz ~{idx_paginas} páginas, mas há {total_paginas}",
            })

    return {"severity": "info", "count": len(items), "items": items}


SKILLS_DIR = Path(".claude/skills")
RULES_DIR = Path(".claude/regras")
CLAUDE_MD_PATH = Path("CLAUDE.md")
QUARTZ_CONFIG_PATH = Path("quartz.config.ts")


def check_raw_excluded(pages: list[Path]) -> dict:
    """Check — `raw/` deve estar em `ignorePatterns` do quartz.config.ts.

    `raw/` contém transcrições integrais de obras protegidas (Chico Xavier,
    Hammed, Divaldo etc.) usadas só na pipeline local. Vazamento para o build
    público é o pior caso: o GitHub Pages republicaria texto de terceiros
    integralmente. Trava regressão.
    """
    if not QUARTZ_CONFIG_PATH.exists():
        return {
            "severity": "error",
            "count": 1,
            "items": [{"detail": "quartz.config.ts não encontrado"}],
        }
    text = QUARTZ_CONFIG_PATH.read_text(encoding="utf-8")
    match = re.search(r"ignorePatterns\s*:\s*\[([^\]]*)\]", text)
    if not match:
        return {
            "severity": "error",
            "count": 1,
            "items": [{"detail": "ignorePatterns não encontrado em quartz.config.ts"}],
        }
    patterns = match.group(1)
    if not re.search(r"""['"]raw['"]""", patterns):
        return {
            "severity": "error",
            "count": 1,
            "items": [{
                "detail": "raw/ ausente de ignorePatterns — obras protegidas vazariam para o build público",
                "ignorePatterns": patterns.strip(),
            }],
        }
    return {"severity": "error", "count": 0, "items": []}


RAW_DIR = Path("raw")

# Em raw/mediuns/<medium>/, a próxima camada deve ser <autor-espiritual>/.
# Não há .pdf/.md soltos no nível do médium.
_MEDIUNS_REQUIRES_AUTHOR_LAYER = True


def check_raw_layout(pages: list[Path]) -> dict:
    """Check — raw/ deve seguir o esquema canônico de slugs e hierarquia.

    Regras (warnings — legado em migração):
    1. Subpasta direta de raw/ está em RAW_TOP_LEVEL_DIRS.
    2. Cada nome de pasta/arquivo (sem extensão) é kebab-case ASCII puro.
    3. Em raw/mediuns/<medium>/: o próximo nível é <autor-espiritual>/, não
       arquivo solto (CLAUDE.md §3 — "o médium não é o autor").
    4. Para cada <slug>.pdf, existe diretório <slug>/ com <slug>.md dentro.
    5. Imagens _page_*.jpeg ficam em assets/, não soltas no diretório <slug>/.
    6. Sem sufixos artefato (_compress, -min, c3a[0-9a-f]) em nomes.

    Nota: pares <TÍTULO>.md + summary-<TÍTULO>.md em palestras/ ficam lado
    a lado por convenção (.claude/regras/convencoes-palestras.md).
    """
    items: list[dict] = []

    if not RAW_DIR.exists():
        return {"severity": "warning", "count": 0, "items": []}

    # Regra 1: top-level allowlist
    for entry in sorted(RAW_DIR.iterdir()):
        if entry.name.startswith(".") or entry.is_file():
            continue
        if entry.name not in RAW_TOP_LEVEL_DIRS:
            items.append({
                "path": str(entry),
                "rule": "top_level_unknown",
                "detail": f"subpasta '{entry.name}' fora da allowlist {sorted(RAW_TOP_LEVEL_DIRS)}",
            })

    # Coletor genérico — visita tudo dentro das pastas conhecidas
    def _walk(base: Path):
        if not base.exists():
            return
        for p in base.rglob("*"):
            # ignora dot-files de sistema
            if any(part.startswith(".") for part in p.relative_to(RAW_DIR).parts):
                continue
            yield p

    # Regras 2 e 7: slug canônico + sem artefato (toda pasta/arquivo dentro de raw/)
    # Skip biblia-acf/ (slugs de livros e capítulos numerados são especiais) e kardec/
    # (estrutura própria validada manualmente).
    for top in RAW_TOP_LEVEL_DIRS - {"biblia-acf", "kardec", "assets"}:
        base = RAW_DIR / top
        for p in _walk(base):
            rel = p.relative_to(RAW_DIR)
            # Para arquivos: stem; para pastas: nome.
            name = p.stem if p.is_file() else p.name
            # Allowlist de nomes especiais (não-slug por desenho)
            if name in {"_meta", "_summaries", "assets", "_page_*"}:
                continue
            if name.startswith("_page_"):  # _page_0_Picture_0.jpeg etc.
                continue
            # Metadados de extração: `<slug>_meta.json` é a forma produzida pelo
            # extrator (marker-pdf etc.). Validar o slug sem o sufixo `_meta`.
            if p.is_file() and name.endswith("_meta"):
                name = name[: -len("_meta")]
            if has_artifact_marker(name):
                items.append({
                    "path": str(p),
                    "rule": "artifact_suffix",
                    "detail": f"nome contém marcador artefato (compress/min/c3a*): '{name}'",
                    "suggested": str(p.parent / canonical_for(p.name)),
                })
                continue
            if not is_canonical_slug(name):
                items.append({
                    "path": str(p),
                    "rule": "non_canonical_slug",
                    "detail": f"slug fora do padrão kebab-case ASCII: '{name}'",
                    "suggested": str(p.parent / canonical_for(p.name)),
                })

    # Regra 3: mediuns/<medium>/<autor-espiritual>/<obra>
    mediuns_dir = RAW_DIR / "mediuns"
    if mediuns_dir.exists() and _MEDIUNS_REQUIRES_AUTHOR_LAYER:
        for medium_dir in sorted(mediuns_dir.iterdir()):
            if not medium_dir.is_dir() or medium_dir.name.startswith("."):
                continue
            for child in sorted(medium_dir.iterdir()):
                if child.name.startswith("."):
                    continue
                # No nível do médium só pode haver pastas (autor espiritual).
                if child.is_file():
                    items.append({
                        "path": str(child),
                        "rule": "missing_author_layer",
                        "detail": (
                            f"arquivo direto em mediuns/{medium_dir.name}/ — "
                            f"deve estar dentro de <autor-espiritual>/"
                        ),
                    })

    # Regra 4: PDF ↔ diretório homônimo + Regra 5: imagens em assets/
    # Aplicamos em autores/ e mediuns/.
    for top in ("autores", "mediuns"):
        base = RAW_DIR / top
        if not base.exists():
            continue
        # Considera pares pdf/diretório no mesmo nível
        for parent in base.rglob("*"):
            if not parent.is_dir():
                continue
            stems_with_pdf: set[str] = set()
            stems_with_dir: set[str] = set()
            for child in parent.iterdir():
                if child.name.startswith("."):
                    continue
                if child.is_file() and child.suffix.lower() == ".pdf":
                    stems_with_pdf.add(child.stem)
                elif child.is_dir():
                    stems_with_dir.add(child.name)
            # PDF sem diretório de extrato (warning brando — pode ser intencional)
            for stem in stems_with_pdf - stems_with_dir:
                # ignora se há .md irmão com mesmo stem (extração single-file)
                if (parent / f"{stem}.md").exists():
                    continue
                items.append({
                    "path": str(parent / f"{stem}.pdf"),
                    "rule": "pdf_without_extract",
                    "detail": f"{stem}.pdf sem diretório homônimo {stem}/ (extrato ausente)",
                })
            # Diretório com .md mas sem PDF (apenas info — extrato órfão)
            for name in stems_with_dir - stems_with_pdf:
                d = parent / name
                if (d / f"{name}.md").exists() and not (parent / f"{name}.pdf").exists():
                    # info, não warning — ingest pode chegar como .md direto
                    pass

        # Regra 5: imagens _page_*.jpeg dentro de <slug>/ devem estar em assets/.
        # Skip o próprio `assets/` (é o destino canônico das imagens; flagga-lo
        # geraria detail "mover para assets/assets/", falso positivo).
        for slug_dir in base.rglob("*"):
            if not slug_dir.is_dir() or slug_dir.name == "assets":
                continue
            loose_images = [
                p for p in slug_dir.iterdir()
                if p.is_file() and p.name.startswith("_page_")
                and p.suffix.lower() in (".jpeg", ".jpg", ".png")
            ]
            if loose_images:
                items.append({
                    "path": str(slug_dir),
                    "rule": "images_not_in_assets",
                    "detail": f"{len(loose_images)} imagem(ns) _page_*.* solta(s) — mover para {slug_dir.name}/assets/",
                    "count_images": len(loose_images),
                })

    # Nota: pares <TÍTULO>.md + summary-<TÍTULO>.md em palestras/ são uma
    # convenção documentada (.claude/regras/convencoes-palestras.md). Os summaries
    # ficam lado a lado com a transcrição — só a slugificação se aplica
    # (já coberta pela Regra 2).

    return {"severity": "warning", "count": len(items), "items": items}


def check_skills_consistency(pages: list[Path]) -> dict:
    """Check — coerência interna entre CLAUDE.md, .claude/skills/ e .claude/regras/.

    Detecta três classes de drift entre as instruções de base e a realidade do repo:
    - referência a `wiki/<dir>/` inexistente (ex.: `wiki/parabolas/` fantasma);
    - skill em `.claude/skills/<name>/SKILL.md` sem menção em CLAUDE.md;
    - caminho de script (`uv run python ...` ou `python3 ...`) inexistente no disco.

    Não strippa inline code: paths em backticks (`wiki/x/`) são referências reais
    que precisam ser validadas, não exemplos a ignorar.
    """
    items = []

    meta_files: list[Path] = []
    if CLAUDE_MD_PATH.exists():
        meta_files.append(CLAUDE_MD_PATH)
    if SKILLS_DIR.exists():
        meta_files.extend(sorted(SKILLS_DIR.glob("*/SKILL.md")))
    if RULES_DIR.exists():
        meta_files.extend(sorted(RULES_DIR.glob("*.md")))

    # (a) referências wiki/<dir>/ a diretórios inexistentes
    wiki_dir_re = re.compile(r"\bwiki/([a-z0-9_-]+)/")
    seen_dir_refs: set[tuple[str, str]] = set()
    for f in meta_files:
        text = f.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), 1):
            for m in wiki_dir_re.finditer(line):
                dir_name = m.group(1)
                key = (str(f), dir_name)
                if key in seen_dir_refs:
                    continue
                seen_dir_refs.add(key)
                if not (WIKI_DIR / dir_name).is_dir():
                    items.append({
                        "source": str(f),
                        "line": lineno,
                        "detail": f"referência a wiki/{dir_name}/ — diretório não existe",
                    })

    # (b) skills sem menção em CLAUDE.md
    if CLAUDE_MD_PATH.exists() and SKILLS_DIR.exists():
        claude_text = CLAUDE_MD_PATH.read_text(encoding="utf-8")
        for skill_md in sorted(SKILLS_DIR.glob("*/SKILL.md")):
            skill_name = skill_md.parent.name
            if skill_name.startswith("_"):
                continue
            if f"/{skill_name}" not in claude_text:
                items.append({
                    "source": str(CLAUDE_MD_PATH),
                    "detail": f"skill /{skill_name} sem menção em CLAUDE.md",
                })

    # (c) caminhos `uv run python <path>` ou `python3 <path>` inexistentes
    script_path_re = re.compile(r"(?:uv run python|python3)\s+(\.claude/[\w/.-]+\.py)")
    seen_scripts: set[tuple[str, str]] = set()
    for f in meta_files:
        text = f.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), 1):
            for m in script_path_re.finditer(line):
                script = m.group(1)
                key = (str(f), script)
                if key in seen_scripts:
                    continue
                seen_scripts.add(key)
                if not Path(script).is_file():
                    items.append({
                        "source": str(f),
                        "line": lineno,
                        "detail": f"script {script} referenciado mas não existe",
                    })

    return {"severity": "warning", "count": len(items), "items": items}


VALID_DETENTORES = {"dominio-publico", "FEB", "Boa-Nova", "LEAL", "IDE", "desconhecido"}

QUOTE_MAX_WORDS = 400
QUOTE_MAX_PROPORTION = 0.25


def _count_words(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text))


def _extract_blockquotes(body: str) -> list[str]:
    """Retorna o texto de cada blockquote contíguo (linhas começando com `>`).

    Callouts (`> [!note]`, `> [!tip]` etc.) são excluídos — são UI/aviso, não citação
    de obra protegida.
    """
    blocks: list[str] = []
    current: list[str] = []
    is_callout = False
    for line in body.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(">"):
            content = stripped[1:].lstrip()
            if not current and content.startswith("[!"):
                is_callout = True
            current.append(content)
        else:
            if current and not is_callout:
                blocks.append("\n".join(current))
            current = []
            is_callout = False
    if current and not is_callout:
        blocks.append("\n".join(current))
    return blocks


def check_quote_proportion(pages: list[Path]) -> dict:
    """Check — proporção/tamanho de citações em obras protegidas (rule convencoes-direitos).

    Aplica-se a `tipo: obra` com `direitos.detentor` diferente de `dominio-publico`
    e `desconhecido`. Reporta como `info` (orienta revisão manual; severidade
    sobe para `warning` após calibração contra páginas existentes).
    """
    items: list[dict] = []
    for page in pages:
        fm, _ = parse_frontmatter(page)
        if fm.get("tipo") != "obra":
            continue
        direitos = fm.get("direitos")
        if not isinstance(direitos, dict):
            continue
        detentor = direitos.get("detentor")
        if detentor in {"dominio-publico", "desconhecido", None}:
            continue
        body = _body_for_metrics(page.read_text(encoding="utf-8"))
        body_words = _count_words(body)
        if body_words == 0:
            continue
        quotes = _extract_blockquotes(body)
        quote_words = sum(_count_words(q) for q in quotes)
        max_single = max((_count_words(q) for q in quotes), default=0)
        proportion = quote_words / body_words if body_words else 0
        violations = []
        if max_single > QUOTE_MAX_WORDS:
            violations.append(f"trecho único com {max_single} palavras (limite {QUOTE_MAX_WORDS})")
        if proportion > QUOTE_MAX_PROPORTION:
            violations.append(
                f"citação representa {proportion:.0%} do corpo (limite {QUOTE_MAX_PROPORTION:.0%})"
            )
        if violations:
            items.append({
                "path": str(page),
                "detentor": detentor,
                "body_words": body_words,
                "quote_words": quote_words,
                "max_single_quote": max_single,
                "violations": violations,
            })
    return {"severity": "info", "count": len(items), "items": items}


def check_direitos_obras(pages: list[Path]) -> dict:
    """Check — frontmatter `direitos:` em páginas tipo: obra.

    Severity `info` enquanto o backfill de massa está em andamento; será
    promovido a `warning` quando todas as obras tiverem o campo populado.
    Detentor fora do conjunto canônico é `error` desde já — é typo, não gap.
    """
    items_info: list[dict] = []
    items_error: list[dict] = []
    items_warning: list[dict] = []
    for page in pages:
        fm, _ = parse_frontmatter(page)
        if fm.get("tipo") != "obra":
            continue
        direitos = fm.get("direitos")
        if direitos is None:
            items_info.append({"path": str(page), "detail": "campo direitos: ausente"})
            continue
        if not isinstance(direitos, dict):
            items_error.append({
                "path": str(page),
                "detail": f"direitos: deve ser um mapa YAML, recebido {type(direitos).__name__}",
            })
            continue
        detentor = direitos.get("detentor")
        if detentor is None:
            items_error.append({"path": str(page), "detail": "direitos.detentor ausente"})
            continue
        if detentor not in VALID_DETENTORES:
            items_error.append({
                "path": str(page),
                "detail": f"direitos.detentor inválido: {detentor} "
                          f"(válidos: {', '.join(sorted(VALID_DETENTORES))})",
            })
            continue
        if detentor == "dominio-publico" and direitos.get("ano_dp_estimado"):
            items_warning.append({
                "path": str(page),
                "detail": "ano_dp_estimado presente mas detentor é dominio-publico (incoerente)",
            })
        if detentor not in {"dominio-publico", "desconhecido"} and not direitos.get("url_aquisicao"):
            items_info.append({
                "path": str(page),
                "detail": f"obra protegida ({detentor}) sem url_aquisicao",
            })

    # Erros tomam precedência: se há detentor inválido, severity = error.
    if items_error:
        return {"severity": "error", "count": len(items_error), "items": items_error}
    if items_warning:
        return {"severity": "warning", "count": len(items_warning), "items": items_warning}
    return {"severity": "info", "count": len(items_info), "items": items_info}


def _strip_blockquotes(body: str) -> str:
    """Substitui linhas começando com `>` por espaços, preservando offsets.

    Citações em blockquote (transcrições literais de fonte) podem usar a forma
    histórica de uma personalidade (ex.: "Rivail" em jornal de 1857) e devem
    ser preservadas. O canonical-name check ignora esse conteúdo.
    """
    out = []
    for line in body.splitlines(keepends=True):
        stripped = line.lstrip()
        if stripped.startswith(">"):
            out.append("".join(c if c == "\n" else " " for c in line))
        else:
            out.append(line)
    return "".join(out)


def _strip_wikilinks(body: str) -> str:
    """Substitui o conteúdo de cada `[[...]]` por espaços, preservando offsets.

    Necessário para o canonical-name check: aliases já citados via wikilink
    com label (`[[wiki/personalidades/allan-kardec|Rivail]]`) são uso correto
    e não devem ser sinalizados.
    """
    return re.sub(r"\[\[[^\]]*\]\]", lambda m: " " * len(m.group(0)), body)


_FONTES_HEADING_RE = re.compile(r"^#{1,2}\s+Fontes\b", re.IGNORECASE)
_H1_H2_RE = re.compile(r"^#{1,2}\s")


def _strip_fontes_section(body: str) -> str:
    """Blanqueia a seção `## Fontes` (até a próxima H1/H2 ou EOF), preservando offsets.

    Em `## Fontes` as referências bibliográficas citam o título da obra em itálico
    como forma canônica de citação (acompanhado de `Ver [[wiki/obras/...]]` em
    separado) e o nome do autor na forma bibliográfica (`SOBRENOME, Nome`). Esse
    título/nome plano é convenção de citação, não prosa onde se esperaria wikilink.
    O canonical-name check ignora esse trecho.
    """
    out = []
    in_fontes = False
    for line in body.splitlines(keepends=True):
        if in_fontes:
            if _H1_H2_RE.match(line) and not _FONTES_HEADING_RE.match(line):
                in_fontes = False
                out.append(line)
            else:
                out.append("".join(c if c == "\n" else " " for c in line))
        elif _FONTES_HEADING_RE.match(line):
            in_fontes = True
            out.append("".join(c if c == "\n" else " " for c in line))
        else:
            out.append(line)
    return "".join(out)


# Páginas de Escritura — os nomes próprios pertencem ao texto sagrado (tradução
# ACF) e não recebem wikilink inline; cross-references a personalidades se fazem
# por página dedicada/seção, não no versículo.
_SCRIPTURE_TIPOS = {"capitulo-biblico", "livro-biblico", "capitulo-pentateuco", "obra-pentateuco"}


def check_canonical_names(pages: list[Path]) -> dict:
    """Check — uso de alias registrado fora de wikilink/blockquote/inline code.

    Constrói o mapa alias → canonical a partir do campo `aliases:` no frontmatter
    de páginas em `wiki/personalidades/` e `wiki/obras/`. Para cada página da
    wiki, varre o corpo (sem frontmatter, sem blockquotes, sem inline code, sem
    wikilinks, sem a seção `## Fontes`) e sinaliza ocorrências de alias como
    whole-word. Skip explícito:

    - Página canônica da própria entidade (ela introduz seus próprios aliases
      em "Identificação", "Dados bibliográficos", etc.).
    - Aliases com menos de 4 caracteres (regra editorial em
      `convencoes-aliases.md`) — defesa profunda contra cadastro errado.
    - Páginas de Escritura (`tipo` em `_SCRIPTURE_TIPOS`): o nome próprio é texto
      sagrado, não prosa editorial a linkar.
    - Seção `## Fontes`: título/autor em forma bibliográfica é citação canônica
      (ver `_strip_fontes_section`).
    - Entidade já referenciada por wikilink em algum ponto da página: a cobertura
      de cross-reference já existe; menções planas subsequentes (2ª ocorrência,
      título original entre parênteses) são estilo correto, não omissão.

    Severity `info`: orienta passes incrementais; promover a `warning` após
    calibração contra falsos positivos.
    """
    aliases_map: dict[str, dict] = {}
    canonical_dirs = ("personalidades", "obras")
    for page in pages:
        if not any(f"/{d}/" in str(page) for d in canonical_dirs):
            continue
        fm, _ = parse_frontmatter(page)
        aliases = fm.get("aliases") or []
        if isinstance(aliases, str):
            aliases = [aliases]
        for alias in aliases:
            alias_str = alias.strip()
            if len(alias_str) < 4:
                continue
            # Em caso de colisão (alias registrado em duas páginas), preserva o
            # primeiro e ignora subsequentes — o cadastro deveria ser único.
            if alias_str in aliases_map:
                continue
            aliases_map[alias_str] = {
                "canonical_path": str(page),
                "canonical_link": page_key(page),
            }

    if not aliases_map:
        return {"severity": "info", "count": 0, "items": []}

    # Compila um regex por alias com word-boundary unicode-aware. \b padrão do
    # Python já trata letras acentuadas como parte da palavra na flag default,
    # mas a borda em "Rivail." casa porque "." não é \w — bom assim.
    alias_patterns = {
        alias: re.compile(rf"\b{re.escape(alias)}\b")
        for alias in aliases_map
    }

    items: list[dict] = []
    for page in pages:
        page_str = str(page)
        text = page.read_text(encoding="utf-8")
        fm, _ = parse_frontmatter(page)
        if fm.get("tipo") in _SCRIPTURE_TIPOS:
            continue  # nome próprio em versículo é texto sagrado, não prosa a linkar
        body = re.sub(r"^---.*?^---", "", text, count=1, flags=re.DOTALL | re.MULTILINE)
        body = strip_inline_code(body)
        body = _strip_blockquotes(body)
        body = _strip_wikilinks(body)
        body = _strip_fontes_section(body)
        for alias, info in aliases_map.items():
            if info["canonical_path"] == page_str:
                continue  # página canônica introduz seus próprios aliases
            if f"[[{info['canonical_link']}" in text:
                continue  # entidade já cross-referenciada por wikilink na página
            pat = alias_patterns[alias]
            for i, line in enumerate(body.splitlines(), 1):
                if pat.search(line):
                    items.append({
                        "path": page_str,
                        "line": i,
                        "alias": alias,
                        "canonical": info["canonical_link"],
                    })
                    break  # uma ocorrência por (página, alias) basta
    return {"severity": "info", "count": len(items), "items": items}


_MUNDOS_HABITADOS_CANONICAL_SLUGS = (
    "mundos-primitivos",
    "mundos-de-expiacao-e-provas",
    "mundos-regeneradores",
    "mundos-felizes",
    "mundos-celestes-ou-divinos",
    "pluralidade-dos-mundos-habitados",
)

# (descrição amigável, regex) — cada padrão captura UM tipo de drift.
_MUNDOS_HABITADOS_DRIFT_PATTERNS = (
    ("mundo regenerado (particípio)", re.compile(r"\bmundos?\s+regenerados?\b", re.IGNORECASE)),
    ("mundos ditosos (variante)", re.compile(r"\bmundos?\s+ditosos?\b", re.IGNORECASE)),
    ("ordem invertida 'provas e expiações'", re.compile(r"\bmundos?\s+de\s+provas\s+e\s+expia[cç][õo]es?\b", re.IGNORECASE)),
)

# "mundo de provas" sem "expiação" próximo na mesma linha — flagged separado
# porque exige verificação de contexto.
_MUNDOS_PROVAS_PATTERN = re.compile(r"\bmundos?\s+de\s+provas?\b", re.IGNORECASE)


def check_mundos_habitados_naming(pages: list[Path]) -> dict:
    """Check — variantes não-canônicas da escala dos mundos habitados.

    Kardec fixa em ESE cap. III, item 4 cinco categorias canônicas (mundos
    primitivos / de expiação e provas / de regeneração / felizes / celestes
    ou divinos). Em prosa, a wiki acaba usando variantes drift: "mundo de
    provas" (sem expiação), "mundo regenerado" (particípio), "mundos ditosos",
    "mundo de provas e expiações" (ordem invertida). Ver
    `.claude/regras/convencoes-mundos-habitados.md`.

    Skip: as 6 páginas-conceito da escala (introduzem suas próprias variantes
    em "Definição"/"Ensino de Kardec"), frontmatter, blockquotes, inline code,
    wikilinks. Severity `info` — orienta passes incrementais; promover a
    `warning` após calibração contra falsos positivos.
    """
    items: list[dict] = []
    for page in pages:
        page_str = str(page)
        slug = page.stem
        if slug in _MUNDOS_HABITADOS_CANONICAL_SLUGS:
            continue
        fm, _ = parse_frontmatter(page)
        if fm.get("tipo") in _CORPUS_TIPOS:
            continue  # texto verbatim — Kardec usa "mundos ditosos" etc., não normalizar
        text = page.read_text(encoding="utf-8")
        body = re.sub(r"^---.*?^---", "", text, count=1, flags=re.DOTALL | re.MULTILINE)
        body = strip_inline_code(body)
        body = _strip_blockquotes(body)
        body = _strip_wikilinks(body)
        seen_for_page: set[str] = set()
        for i, line in enumerate(body.splitlines(), 1):
            for label, pat in _MUNDOS_HABITADOS_DRIFT_PATTERNS:
                if label in seen_for_page:
                    continue
                if pat.search(line):
                    items.append({"path": page_str, "line": i, "variante": label})
                    seen_for_page.add(label)
            # "mundo de provas" sem "expiação" na mesma linha — drift.
            if "provas" in seen_for_page:
                continue
            if _MUNDOS_PROVAS_PATTERN.search(line) and "expia" not in line.lower():
                items.append({"path": page_str, "line": i, "variante": "mundo de provas (sem expiação)"})
                seen_for_page.add("provas")
    return {"severity": "info", "count": len(items), "items": items}


# ─── check_referencia_interna ──────────────────────────────────────────────

# Bastidor do projeto que não diz nada ao leitor do site.
_INTERNO_RE = re.compile(
    r"\braw/|(?<![\w/.])(?:scripts|tracking|reports)/\w|\bcite\.py\b|\bROADMAP\b|\bqmd\b"
    r"|(?<![\w/])/(?:ingest|critica|autocritica|dreno|lint|palestra|slides)\b|\bgrep\b"
)
# Páginas que descrevem a própria máquina da wiki ("Sobre" tem uma seção técnica).
_INTERNO_ISENTAS = {"estatisticas-da-wiki", "sobre"}


def check_referencia_interna(pages: list[Path]) -> dict:
    """Texto do leitor não cita diretórios, scripts ou skills do projeto.

    Wikilink `[[raw/…]]` é válido (vira referência no build), assim como
    comentário HTML (não é publicado) e URL.
    """
    items: list[dict] = []
    for page in pages:
        if page.stem in _INTERNO_ISENTAS:
            continue
        text = page.read_text(encoding="utf-8")
        vazio = lambda m: "\n" * m.group(0).count("\n")  # preserva nº de linha
        text = re.sub(r"\A---\n.*?\n---\n", vazio, text, count=1, flags=re.DOTALL)
        text = re.sub(r"<!--.*?-->", vazio, text, flags=re.DOTALL)
        text = re.sub(r"\[\[raw/[^\]]*\]\]", "", text)  # rótulo é traduzido no build
        text = re.sub(r"\[\[[^\]|]*", "", text)
        text = re.sub(r"https?://\S+|\]\([^)]*\)", "", text)
        for i, line in enumerate(text.splitlines(), 1):
            m = _INTERNO_RE.search(line)
            if m:
                items.append({"path": str(page), "line": i, "termo": m.group(0)})
    return {"severity": "error", "count": len(items), "items": items}


# ─── check_kardequiano ──────────────────────────────────────────────────────
# Formas adjetivais proibidas derivadas de "Kardec" (§13 do ROADMAP). Lidas do
# registro data-driven data/terminologia.json (vocabulário 'derivados-de-kardec'
# → mapa 'evitar'), não hardcoded: adicionar/remover uma forma é edição de JSON.
TERMINOLOGIA_PATH = Path(__file__).resolve().parents[4] / "data" / "terminologia.json"


def _load_kardequiano_forms() -> dict[str, str]:
    """{forma_proibida_lower: forma_canônica} do vocabulário 'derivados-de-kardec'.

    Vazio se o arquivo sumir/quebrar — o check então se abstém (count 0).
    """
    try:
        data = json.loads(TERMINOLOGIA_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    vocab = data.get("vocabularios", {}).get("derivados-de-kardec", {})
    forms: dict[str, str] = {}
    for termo in vocab.get("termos", []):
        for bad, good in termo.get("evitar", {}).items():
            forms[bad.lower()] = good
    return forms


_KARDEQUIANO_FORMS = _load_kardequiano_forms()
_KARDEQUIANO_RE = (
    re.compile(
        r"\b(" + "|".join(re.escape(f) for f in sorted(_KARDEQUIANO_FORMS, key=len, reverse=True)) + r")\b",
        re.IGNORECASE,
    )
    if _KARDEQUIANO_FORMS
    else None
)


def check_kardequiano(pages: list[Path]) -> dict:
    """Check — formas adjetivais proibidas derivadas de "Kardec" (§13 do ROADMAP).

    Regra dura do usuário (memória `feedback-kardequiano-vs-de-kardec`): nunca
    "kardequiano/a" (nem "kardeciano/a"); a forma correta é "de Kardec",
    reescrita conforme o contexto. "kardecista" é VÁLIDO e reservado ao
    movimento espírita — não sinalizado. As formas proibidas vêm do registro
    data-driven `data/terminologia.json` ('derivados-de-kardec').

    Skip: corpus verbatim (Bíblia/Pentateuco), frontmatter, blockquotes (citação
    literal de fonte secundária — não reescrever aspas), inline code, wikilinks
    (alias já correto). Severity `error` (CI gate): a varredura wiki-wide do §13
    zerou em 2026-06-07, então qualquer reintrodução em prosa reprova o PR.
    Nota: páginas de corpus (`livro-biblico` index) são puladas; o template
    editorial delas vive em `scripts/publish_biblia_nt.py` (corrigido na fonte).
    """
    if _KARDEQUIANO_RE is None:
        return {"severity": "error", "count": 0, "items": []}
    items: list[dict] = []
    for page in pages:
        fm, _ = parse_frontmatter(page)
        if fm.get("tipo") in _CORPUS_TIPOS:
            continue
        text = page.read_text(encoding="utf-8")
        body = re.sub(r"^---.*?^---", "", text, count=1, flags=re.DOTALL | re.MULTILINE)
        body = strip_inline_code(body)
        body = _strip_blockquotes(body)
        body = _strip_wikilinks(body)
        for i, line in enumerate(body.splitlines(), 1):
            for m in _KARDEQUIANO_RE.finditer(line):
                forma = m.group(0)
                items.append({
                    "path": str(page),
                    "line": i,
                    "forma": forma,
                    "sugestao": _KARDEQUIANO_FORMS.get(forma.lower(), "de Kardec"),
                })
    return {"severity": "error", "count": len(items), "items": items}


def check_frontmatter(pages: list[Path]) -> dict:
    """Check extra — frontmatter com campos obrigatórios ausentes."""
    required = {"tipo", "fontes", "tags", "atualizado_em", "status"}
    valid_tipos = {"conceito", "obra", "personalidade", "questao", "aprofundamento", "sintese", "divergencia", "capitulo-biblico", "livro-biblico", "capitulo-pentateuco", "obra-pentateuco"}
    valid_status = {"rascunho", "ativo", "revisar"}
    valid_status_divergencia = {"aberta", "concluída"}
    items = []
    for page in pages:
        fm, duplicates = parse_frontmatter(page)
        if duplicates:
            items.append({"path": str(page), "detail": f"chaves duplicadas: {', '.join(duplicates)}"})
        missing = required - set(fm.keys())
        if missing:
            items.append({"path": str(page), "detail": f"campos ausentes: {', '.join(sorted(missing))}"})
            continue
        if fm["tipo"] not in valid_tipos:
            items.append({"path": str(page), "detail": f"tipo inválido: {fm['tipo']}"})
        allowed_status = valid_status_divergencia if fm["tipo"] == "divergencia" else valid_status
        if fm["status"] not in allowed_status:
            items.append({"path": str(page), "detail": f"status inválido: {fm['status']}"})
        lida = str(fm.get("revisao_humana", ""))
        if lida and not (re.fullmatch(r"\d{4}-\d{2}-\d{2}", lida) and lida <= datetime.now().date().isoformat()):
            items.append({"path": str(page), "detail": f"revisao_humana deve ser data AAAA-MM-DD já passada: {lida}"})
    return {"severity": "error", "count": len(items), "items": items}


# Mudança de texto que já pede data nova; abaixo disso é conserto (vírgula, link, palavra).
DATA_MIN_PALAVRAS = 12


def _git(*args: str, cwd: Path) -> str | None:
    try:
        r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout if r.returncode == 0 else None


def _palavras_visiveis(text: str) -> Counter:
    """Palavras que o leitor lê: sem frontmatter, alvo de link nem pontuação."""
    corpo = re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.DOTALL)
    corpo = re.sub(r"\[\[(?:[^\[\]|\\]+\\?\|)?([^\[\]]+)\]\]", r"\1", corpo)
    corpo = re.sub(r"\]\([^()\s]*\)", "]", corpo)
    return Counter(re.findall(r"\w+", corpo.lower()))


def check_data_desatualizada(pages: list[Path]) -> dict:
    """Check extra — texto mudou em relação ao `main` publicado e `atualizado_em` ficou na data antiga.

    O sitemap e os dados estruturados usam essa data: sem ela, o buscador não relê
    a página. Compara com o ponto em que a branch saiu de `origin/main`, incluindo
    o que ainda não foi commitado. Sem esse histórico (CI com clone raso), não acusa.
    """
    vazio = {"severity": "warning", "count": 0, "items": []}
    if not pages:
        return vazio
    raiz = _git("rev-parse", "--show-toplevel", cwd=pages[0].resolve().parent)
    base = _git("merge-base", "HEAD", "origin/main", cwd=pages[0].resolve().parent)
    if not raiz or not base:
        return vazio
    topo, base = Path(raiz.strip()).resolve(), base.strip()
    mudadas = set((_git("diff", "--name-only", "--diff-filter=M", "-z", base, "--", "wiki", cwd=topo) or "").split("\0"))
    items = []
    for page in pages:
        try:
            rel = page.resolve().relative_to(topo).as_posix()
        except ValueError:
            continue
        # transcrições e estatísticas são geradas por script, que cuida da data
        if rel not in mudadas or rel.startswith(("wiki/biblia/", "wiki/pentateuco/")) or page.stem == "estatisticas-da-wiki":
            continue
        antes = _git("show", f"{base}:{rel}", cwd=topo)
        if antes is None:
            continue
        depois = page.read_text(encoding="utf-8")
        data_antes, data = (
            (m.group(1) if (m := re.search(r"^atualizado_em:\s*[\"']?(\d{4}-\d{2}-\d{2})", t, re.MULTILINE)) else "")
            for t in (antes, depois)
        )
        if data > data_antes or data >= date.today().isoformat():
            continue
        a, b = _palavras_visiveis(antes), _palavras_visiveis(depois)
        n = max(sum((a - b).values()), sum((b - a).values()))
        if n >= DATA_MIN_PALAVRAS:
            items.append({"path": str(page), "detail": f"texto mudou (~{n} palavras) e atualizado_em continua {data or 'vazio'}"})
    return {"severity": "warning", "count": len(items), "items": items}


def check_buscas(pages: list[Path]) -> dict:
    """Check extra — página de assunto sem `buscas:` (as palavras com que o leitor a procura)."""
    items = []
    for page in pages:
        partes = page.parts
        if page.name == "index.md" or "wiki" not in partes[:-2]:
            continue
        if partes[partes.index("wiki") + 1] not in {"conceitos", "questoes", "aprofundamentos", "sinteses", "trilhas"}:
            continue
        if not parse_frontmatter(page)[0].get("buscas"):
            items.append({"path": str(page), "detail": "sem `buscas:` — uv run python scripts/gerar_buscas.py --gerar"})
    return {"severity": "warning", "count": len(items), "items": items}


def check_alt_text(pages: list[Path]) -> dict:
    """Check (warning) — imagem ou <iframe> sem texto alternativo. Vídeo do YouTube
    fica de fora: o build põe o título da página (`embed_youtube_clips.py`).
    """
    items: list[dict] = []
    for page in pages:
        for i, line in enumerate(strip_inline_code(page.read_text(encoding="utf-8")).splitlines(), 1):
            sem_alt = [u for u in re.findall(r"!\[\s*\]\(([^)\s]+)", line) if "youtu" not in u]
            sem_alt += [t for t in re.findall(r"<(?:iframe|img)\b[^>]*>", line) if not re.search(r"\b(?:title|alt)=\"[^\"]", t)]
            items += [{"path": str(page), "line": i, "detail": f"sem texto alternativo: {x[:80]}"} for x in sem_alt]
    return {"severity": "warning", "count": len(items), "items": items}


SLIDES_DIR = Path("slides")
# Versões já apresentadas, congeladas como foram projetadas: não se corrigem.
SLIDES_ARQUIVO = "_arquivo"

# Geometria do slide Marp com o tema isabel (slides/themes/isabel.css).
# Os números abaixo saem do CSS que o Marp gera, não de estimativa:
# section 1280x720, padding 80/100 -> caixa de conteúdo de 1080 x 560 px.
_SLIDE_W, _SLIDE_H = 1280, 720
_PAD_X, _PAD_Y = 100, 80
_CONTENT_W = _SLIDE_W - 2 * _PAD_X   # 1080
_CONTENT_H = _SLIDE_H - 2 * _PAD_Y   # 560

# Razão largura-média-do-glifo / font-size. Calibrada contra a contagem de
# linhas realmente renderizada em slides/themes/preview.md (13 casos: h1 de
# capa, .pergunta curta e longa, bullets de síntese, citações, referências).
# Faixas de razão consistentes com o render: sans [0.474, 0.502],
# serif [0.326, 0.397] — os valores abaixo são o meio de cada faixa.
_GLYPH_SANS = 0.488
_GLYPH_SERIF = 0.360

# Box model de cada bloco, do CSS gerado:
#   headings           margin 24 topo / 16 base, line-height 1.25
#   p, ul, blockquote  margin-bottom 16, line-height 1.45 (blockquote 1.5)
#   li + li            margin-top 0.25em; ul padding-left 2em
#   h1 (isabel)        + padding-bottom 16 + borda 2, margin-bottom 32
#   .pergunta p        margin-top 32
# Margens verticais adjacentes COLAPSAM: o vão entre dois blocos é
# max(margin-bottom do anterior, margin-top do seguinte), não a soma. Somar
# os dois inflava ~60px num slide de 5 blocos e dava falso positivo.
_LH_HEADING, _LH_TEXT, _LH_QUOTE = 1.25, 1.45, 1.5
_MARGIN_BLOCK = 16
_MARGIN_HEADING_TOP = 24
_H1_RULE = 16 + 2                        # padding-bottom + borda da régua
_H1_MARGIN_BOTTOM = 32
_PERGUNTA_P_TOP = 32
_UL_INDENT = 64                          # padding-left: 2em a 32px
_LI_GAP = 7.5                            # 0.25em a 30px
_QUOTE_INSET = 48 + 4                    # padding 0 24px + borda
_LINE_PX = 30 * _LH_TEXT                 # linha de corpo, p/ reportar excesso

# font-size por (classe do slide, elemento). Espelha isabel.css.
_SLIDE_FONTS = {
    "default":  {"h1": 56, "h2": 44, "h3": 32, "p": 30, "li": 30, "quote": 30},
    "pergunta": {"h1": 56, "h2": 64, "h3": 32, "p": 24, "li": 30, "quote": 30},
    "quote":    {"h1": 56, "h2": 44, "h3": 32, "p": 30, "li": 30, "quote": 34},
    "section":  {"h1": 56, "h2": 56, "h3": 32, "p": 30, "li": 30, "quote": 30},
}

_BG_SPLIT_RE = re.compile(r"!\[bg\s+(?:right|left):(\d+)%\]")
_SLIDE_CLASS_RE = re.compile(r"^(_?)class:\s*(\S+)", re.MULTILINE)
_COMMENT_RE = re.compile(r"<!--(.*?)-->", re.DOTALL)
_MD_NOISE_RE = re.compile(r"\*\*|\*|`|~~")
_MD_LINK_RE = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_MD_IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")

# Marcador para o slide que existe justamente para transbordar — o caso que
# calibra este check, em slides/themes/preview.md.
_OVERFLOW_OPT_OUT = "lint: overflow-esperado"

# --- Títulos e perguntas (check `slide_titulos`) ---------------------------
# Carimbo que scaffold_deck.py deixa no deck apontando a página wiki de origem.
_ORIGEM_RE = re.compile(r"<!--\s*slides:\s*origem=(\S+?)\s*-->")
# "Parte 3", "III —", "Parte II -" sozinhos: numeração sem nome.
_PARTE_SEM_NOME_RE = re.compile(
    r"^(?:parte\s+)?(?:\d+|[ivxlc]+)\s*[—–-]?\s*$", re.IGNORECASE
)
# Prefixo de numeração a descartar antes de comparar com o heading da wiki.
_PARTE_PREFIXO_RE = re.compile(
    r"^(?:parte\s+)?(?:\d+|[ivxlc]+)\s*[—–-]\s*", re.IGNORECASE
)
# Quebra de frase: pontuação final + espaço + maiúscula/aspa. Abreviações do
# corpus ("cap.", "q. 886", "item 4.") não contam — daí o lookbehind negativo.
_ABREV = r"(?<!\bcap)(?<!\bitem)(?<!\bq)(?<!\bp)(?<!\bn)(?<!\bart)(?<!\bsr)(?<!\bsra)(?<!\bséc)(?<!\bed)(?<!\bvol)"
_FRASE_BREAK_RE = re.compile(_ABREV + r"[.!?]\s+(?=[A-ZÀ-ÞÁÉÍÓÚÂÊÔÃÕÇ\"“'])")

# Orçamento da pergunta socrática (convencoes-perguntas-socraticas.md):
# `section.pergunta h2` renderiza a 64px — 15 palavras é o teto de estilo,
# ~22 é onde vira parágrafo de palco.
_PERGUNTA_MAX_PALAVRAS = 15
_PERGUNTA_MAX_DURO = 22
# Título de parte: lido num golpe de vista (convencoes-titulos-slides.md).
_SECAO_MAX_PALAVRAS = 8
# Section headers estruturais do scaffold: não são partes temáticas, então não
# se exige deles título autoral (nem se compara com o heading da wiki).
_SECOES_ESTRUTURAIS = {
    "síntese", "sintese", "para meditar", "abertura", "encerramento",
    "pausa para conversa", "conversa com a plateia", "fontes",
}


def _wrapped_lines(text: str, font_size: float, width: float, serif: bool = False) -> int:
    """Quantas linhas o texto ocupa, quebrando por palavra como o navegador."""
    text = _MD_IMAGE_RE.sub("", text)
    text = _MD_LINK_RE.sub(r"\1", text)
    text = _MD_NOISE_RE.sub("", text).strip()
    if not text:
        return 0
    ratio = _GLYPH_SERIF if serif else _GLYPH_SANS
    max_chars = max(1, int(width / (font_size * ratio)))
    lines, cur = 1, 0
    for word in text.split():
        need = len(word) if cur == 0 else len(word) + 1
        if cur + need > max_chars:
            lines, cur = lines + 1, len(word)
        else:
            cur += need
    return lines


def split_slides(text: str) -> list[str]:
    """Fatia o markdown do deck em slides, descartando o front-matter YAML."""
    lines = text.split("\n")
    start = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break
    slides, cur = [], []
    for line in lines[start:]:
        if line.strip() == "---":
            slides.append("\n".join(cur))
            cur = []
        else:
            cur.append(line)
    slides.append("\n".join(cur))
    return [s for s in slides if s.strip()]


def estimate_slide_height(slide: str, inherited_class: str = "default") -> tuple[float, str]:
    """Altura estimada do conteúdo do slide, em px, e a classe aplicada.

    Modelo de camada 0: mede quantas linhas cada bloco ocupa na largura útil
    (estreitada quando há split background) e soma altura de linha + margens
    do box model do Marp. Calibrado no render real do preview — ver a
    geometria acima.
    """
    klass = inherited_class
    for body in _COMMENT_RE.findall(slide):
        for _, name in _SLIDE_CLASS_RE.findall(body.strip()):
            klass = name
    if klass not in _SLIDE_FONTS:
        klass = "default"
    fonts = _SLIDE_FONTS[klass]

    width = _CONTENT_W
    split = _BG_SPLIT_RE.search(slide)
    if split:
        width = _SLIDE_W * (1 - int(split.group(1)) / 100) - 2 * _PAD_X

    # (altura do conteúdo, margin-top, margin-bottom) de cada bloco.
    blocks: list[tuple[float, float, float]] = []
    prev_li = False
    for raw in _COMMENT_RE.sub("", slide).split("\n"):
        line = raw.strip()
        if not line or line.startswith("!["):
            prev_li = False
            continue

        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            tag = f"h{min(level, 3)}"
            size = fonts[tag]
            # .pergunta h2 tem max-width: 90%
            avail = width * 0.9 if (klass == "pergunta" and tag == "h2") else width
            n = _wrapped_lines(line.lstrip("#"), size, avail)
            content = n * size * _LH_HEADING
            if tag == "h1":
                blocks.append((content + _H1_RULE, _MARGIN_HEADING_TOP, _H1_MARGIN_BOTTOM))
            else:
                blocks.append((content, _MARGIN_HEADING_TOP, _MARGIN_BLOCK))
            prev_li = False
        elif line.startswith(">"):
            size = fonts["quote"]
            n = _wrapped_lines(line.lstrip(">"), size, width - _QUOTE_INSET, serif=True)
            blocks.append((n * size * _LH_QUOTE, 0, _MARGIN_BLOCK))
            prev_li = False
        elif line.startswith(("- ", "* ", "+ ")) or re.match(r"^\d+\.\s", line):
            size = fonts["li"]
            n = _wrapped_lines(line[2:], size, width - _UL_INDENT)
            # item seguinte da mesma lista: só o vão de 0.25em, sem margem de bloco
            blocks.append((n * size * _LH_TEXT, _LI_GAP if prev_li else 0,
                           0 if prev_li else _MARGIN_BLOCK))
            prev_li = True
        else:
            size = fonts["p"]
            n = _wrapped_lines(line, size, width)
            top = _PERGUNTA_P_TOP if klass == "pergunta" else 0
            blocks.append((n * size * _LH_TEXT, top, _MARGIN_BLOCK))
            prev_li = False

    # Margens adjacentes colapsam: vão = max(mb do anterior, mt do seguinte).
    height = 0.0
    prev_bottom = None
    for content, top, bottom in blocks:
        height += content + (top if prev_bottom is None else max(prev_bottom, top))
        prev_bottom = bottom
    return height, klass


def check_slide_overflow(pages: list[Path]) -> dict:
    """Check — slide de palestra cujo conteúdo estoura a caixa de 1080 x 560 px.

    Camada 0 do problema que custou uma palestra para descobrir (ROADMAP §7):
    ~5 bullets longos colidem com o rodapé e são cortados no PPTX/PDF, e isso
    só aparecia ao renderizar. Severidade `info` — é estimativa, não medição;
    o veredito final continua sendo olhar o PDF.

    Um slide pode declarar `<!-- lint: overflow-esperado -->` para ficar de
    fora (o caso de calibragem em slides/themes/preview.md usa isso).
    """
    items = []
    if not SLIDES_DIR.exists():
        return {"severity": "info", "count": 0, "items": []}

    for deck in sorted(SLIDES_DIR.rglob("*.md")):
        if SLIDES_ARQUIVO in deck.parts:
            continue
        text = deck.read_text(encoding="utf-8")
        if "marp: true" not in text:
            continue
        inherited = "default"
        for number, slide in enumerate(split_slides(text), start=1):
            height, klass = estimate_slide_height(slide, inherited)
            # `class:` sem underscore vale deste slide em diante.
            for body in _COMMENT_RE.findall(slide):
                for underscore, name in _SLIDE_CLASS_RE.findall(body.strip()):
                    if not underscore:
                        inherited = name
            if height <= _CONTENT_H or _OVERFLOW_OPT_OUT in slide:
                continue
            first = next(
                (ln.strip().lstrip("#> -").strip()
                 for ln in _COMMENT_RE.sub("", slide).split("\n")
                 if ln.strip() and not ln.strip().startswith("![")),
                "",
            )
            items.append({
                "path": str(deck),
                "slide": number,
                "classe": klass,
                "altura_estimada_px": round(height),
                "limite_px": _CONTENT_H,
                "excesso_linhas": round((height - _CONTENT_H) / _LINE_PX, 1),
                "detail": (f"slide {number} ({klass}): ~{round(height)}px estimados "
                           f"para {_CONTENT_H}px úteis — {first[:60]}"),
            })
    return {"severity": "info", "count": len(items), "items": items}


def _strip_frontmatter(text: str) -> str:
    """Corpo do markdown sem o bloco YAML de abertura."""
    if not text.startswith("---"):
        return text
    end = text.find("\n---", 3)
    return text if end < 0 else text[end + 4:].lstrip("\n")


def _norm_titulo(s: str) -> str:
    """Normaliza um título para comparação: sem markdown, aspas, caixa ou pontuação."""
    s = _MD_IMAGE_RE.sub("", s)
    s = _MD_LINK_RE.sub(r"\1", s)
    s = _MD_NOISE_RE.sub("", s)
    s = s.replace("“", "").replace("”", "").replace('"', "").replace("'", "")
    s = re.sub(r"[.:;,!?—–-]+$", "", s.strip())
    return " ".join(s.lower().split())


def _slide_headings(slide: str) -> list[tuple[str, str]]:
    """Todos os headings do slide → [(texto, nível)], na ordem."""
    out = []
    for line in _COMMENT_RE.sub("", slide).split("\n"):
        m = re.match(r"^(#{1,4})\s+(.+?)\s*$", line)
        if m:
            out.append((m.group(2).strip(), m.group(1)))
    return out


def check_slide_titulos(pages: list[Path]) -> dict:
    """Check — título de palestra/parte herdado da wiki, parte sem nome e
    pergunta socrática fora do orçamento.

    Camada 0 do problema descrito em `convencoes-titulos-slides.md` e no
    orçamento de `convencoes-perguntas-socraticas.md`. O scaffold herdava o H1
    da página wiki para a capa e cada `##` da página para as partes — verbete de
    índice não é título de palestra. E os critérios A/B/C empurraram as
    perguntas de 8 para 30 palavras a 64px (deck `indulgencia`, jun/2026).

    O que é decidível por código (e portanto mora aqui, não num prompt):

    - `## Parte 3` sem nome                            → error
    - pergunta com > 22 palavras                       → error
    - título de parte idêntico ao `##` da wiki         → warning
      (headings `##` costumam ser estruturais da wiki; a capa igual ao H1
      é permitida, pois o H1 costuma ser o nome do capítulo da Codificação)
    - pergunta com > 15 palavras, ou com duas frases   → warning
    - título de parte com > 8 palavras                 → warning

    Se o julgamento é "este título é um rótulo ou uma afirmação?", isso não é
    decidível aqui — fica na rule e no gate humano do Passo 4.
    """
    items = []
    if not SLIDES_DIR.exists():
        return {"severity": "warning", "count": 0, "items": []}

    for deck in sorted(SLIDES_DIR.rglob("*.md")):
        # slides/themes/preview.md é arquivo de calibragem do tema, não palestra.
        if "themes" in deck.parts or SLIDES_ARQUIVO in deck.parts:
            continue
        text = deck.read_text(encoding="utf-8")
        if "marp: true" not in text:
            continue

        # Página wiki de origem: carimbo do scaffold; senão, o slug do diretório.
        wiki_headings: set[str] = set()
        m = _ORIGEM_RE.search(text)
        origem = Path(m.group(1)) if m else None
        if origem is None:
            cand = list(Path("wiki").rglob(f"{deck.parent.name}.md"))
            origem = cand[0] if len(cand) == 1 else None
        if origem is not None and origem.exists():
            wbody = _strip_frontmatter(origem.read_text(encoding="utf-8"))
            wiki_headings = {
                _norm_titulo(h) for h in re.findall(r"^##\s+(.+)$", wbody, re.MULTILINE)
            }

        inherited = "default"
        for number, slide in enumerate(split_slides(text), start=1):
            klass = inherited
            for body in _COMMENT_RE.findall(slide):
                for underscore, name in _SLIDE_CLASS_RE.findall(body.strip()):
                    klass = name
                    if not underscore:
                        inherited = name
            headings = _slide_headings(slide)
            if not headings:
                continue
            heading, _ = headings[0]
            base = {"path": str(deck), "slide": number}

            # Capa igual ao H1 da wiki é permitida: em página de conceito o H1 é
            # o nome do capítulo da Codificação ("Lei de destruição"), e citar o
            # capítulo é desejável (decisão do autor, dez/2026).

            if klass == "section":
                # "Parte 3" + subtítulo em heading seguinte é parte nomeada — o
                # nome é o primeiro heading que não seja pura numeração.
                nome = ""
                for h, _ in headings:
                    cand_nome = _PARTE_PREFIXO_RE.sub("", h).strip()
                    if cand_nome and not _PARTE_SEM_NOME_RE.match(h.strip()):
                        nome = cand_nome
                        break
                estrutural = _norm_titulo(heading) in _SECOES_ESTRUTURAIS
                if not nome:
                    items.append({**base, "tipo": "parte_sem_nome", "severity": "error",
                                  "titulo": heading,
                                  "detail": (f"slide {number}: \"{heading}\" é "
                                             f"numeração sem nome — nomear a parte")})
                elif estrutural:
                    pass  # Síntese, Para meditar etc. não pedem título autoral.
                elif _norm_titulo(nome) in wiki_headings:
                    items.append({**base, "tipo": "secao_herdada", "severity": "warning",
                                  "titulo": nome,
                                  "detail": (f"slide {number}: \"{nome[:50]}\" é o "
                                             f"heading da wiki — reescrever como "
                                             f"afirmação ou cena")})
                elif len(nome.split()) > _SECAO_MAX_PALAVRAS:
                    items.append({**base, "tipo": "secao_longa", "severity": "warning",
                                  "titulo": nome,
                                  "detail": (f"slide {number}: título de parte com "
                                             f"{len(nome.split())} palavras "
                                             f"(máx. {_SECAO_MAX_PALAVRAS})")})

            if klass == "pergunta" and "?" in heading:
                n = len(_norm_titulo(heading).split())
                if n > _PERGUNTA_MAX_DURO:
                    items.append({**base, "tipo": "pergunta_longa", "severity": "error",
                                  "titulo": heading, "palavras": n,
                                  "detail": (f"slide {number}: pergunta com {n} palavras "
                                             f"a 64px (máx. {_PERGUNTA_MAX_DURO}) — "
                                             f"âncora vai para o subtítulo")})
                elif n > _PERGUNTA_MAX_PALAVRAS:
                    items.append({**base, "tipo": "pergunta_longa", "severity": "warning",
                                  "titulo": heading, "palavras": n,
                                  "detail": (f"slide {number}: pergunta com {n} palavras "
                                             f"(orçamento {_PERGUNTA_MAX_PALAVRAS})")})
                if _FRASE_BREAK_RE.search(heading):
                    items.append({**base, "tipo": "pergunta_duas_frases",
                                  "severity": "warning", "titulo": heading,
                                  "detail": (f"slide {number}: duas frases no h2 — "
                                             f"setup deve descer para o subtítulo")})

    severity = "error" if any(i["severity"] == "error" for i in items) else "warning"
    return {"severity": severity, "count": len(items), "items": items}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def compute_stats(pages: list[Path]) -> dict:
    by_tipo: dict[str, int] = {}
    for page in pages:
        fm, _ = parse_frontmatter(page)
        tipo = fm.get("tipo", "desconhecido")
        by_tipo[tipo] = by_tipo.get(tipo, 0) + 1
    return {"total": len(pages), "by_tipo": by_tipo}


CHECK_REGISTRY = {
    "broken_links": check_broken_links,
    "catalogo_broken": check_catalogo_broken,
    "catalogo_missing": check_catalogo_missing,
    "frontmatter": check_frontmatter,
    "orphan_pages": check_orphan_pages,
    "fontes_missing": check_fontes_section,
    "citation_format": check_citation_format,
    "citation_resolves": check_citation_resolves,
    "le_ranges": check_le_ranges,
    "literal_quote_exists": check_literal_quote_exists,
    "quote_misattributed": check_quote_misattributed,
    "quote_fabricated": check_quote_fabricated,
    "quote_in_cited_work": check_quote_in_cited_work,
    "low_citations": check_low_citations,
    "rascunho_stale": check_rascunho_stale,
    "divergencias_aberta": check_divergencias_aberta,
    "missing_concept_pages": check_missing_concept_pages,
    "frequent_missing_concepts": check_frequent_missing_concepts,
    "unlinked_concept_mention": check_unlinked_concept_mention,
    "pentateuco_completo": check_pentateuco_completo,
    "status_projeto": check_status_projeto,
    "broken_urls": check_broken_urls,
    "tag_taxonomy": check_tag_taxonomy,
    "tag_coverage": check_tag_coverage,
    "naming_consistency": check_naming_consistency,
    "canonical_names": check_canonical_names,
    "mundos_habitados_naming": check_mundos_habitados_naming,
    "kardequiano": check_kardequiano,
    "referencia_interna": check_referencia_interna,
    "skills_consistency": check_skills_consistency,
    "alt_text": check_alt_text,
    "buscas": check_buscas,
    "data_desatualizada": check_data_desatualizada,
    "raw_excluded": check_raw_excluded,
    "raw_layout": check_raw_layout,
    "direitos_obras": check_direitos_obras,
    "quote_proportion": check_quote_proportion,
    "slide_overflow": check_slide_overflow,
    "slide_titulos": check_slide_titulos,
}

# Checks rodados por padrão. broken_urls é opt-in via --check-urls (I/O externo).
DEFAULT_SKIP = {"broken_urls"}

# Checks isoláveis: operam sobre uma única página sem precisar de estado global
# (incoming links, agregação de tags entre páginas, índice/catálogo, config do
# Quartz). Usados pelo modo --file e pelo hook PostToolUse para feedback rápido
# pós-edit. Os checks de fora deste conjunto continuam exclusivos do `/lint` global.
SINGLE_FILE_CHECKS = (
    "frontmatter",
    "fontes_missing",
    "citation_format",
    "citation_resolves",
    "le_ranges",
    "quote_misattributed",
    "quote_fabricated",
    "quote_in_cited_work",
    "broken_links",
    "low_citations",
    "rascunho_stale",
    "divergencias_aberta",
    "tag_taxonomy",
    "tag_coverage",
    "direitos_obras",
    "quote_proportion",
    "mundos_habitados_naming",
    "kardequiano",
    "referencia_interna",
    "alt_text",
    "buscas",
    "data_desatualizada",
)


def _filter_items_to_target(check_result: dict, target_str: str) -> dict:
    """Mantém apenas items cujo `source` ou `path` aponta para `target_str`.

    Necessário porque alguns checks (notadamente `broken_links`) lêem fontes
    auxiliares como `index.md` mesmo quando rodam sobre uma única página —
    no modo single-file queremos só o ruído do arquivo recém-editado.
    """
    filtered = [
        item for item in check_result.get("items", [])
        if (item.get("source") or item.get("path")) == target_str
    ]
    return {
        "severity": check_result["severity"],
        "count": len(filtered),
        "items": filtered,
    }


def lint_single_file(target: Path) -> dict:
    """Roda os checks isoláveis sobre uma única página e devolve resultado filtrado.

    Estrutura espelha `main()` para que callers (CLI `--file`, hook PostToolUse)
    consumam o mesmo schema. Inclui apenas items cujo source/path bate com
    `target` — INDEX_PATH e similares são descartados.
    """
    if not target.exists():
        return {"error": f"arquivo não existe: {target}"}

    pages = [target]
    target_str = str(target)
    checks: dict[str, dict] = {}
    for name in SINGLE_FILE_CHECKS:
        result = CHECK_REGISTRY[name](pages)
        checks[name] = _filter_items_to_target(result, target_str)

    errors = sum(1 for c in checks.values() if c["severity"] == "error" and c["count"] > 0)
    warnings = sum(1 for c in checks.values() if c["severity"] == "warning" and c["count"] > 0)
    infos = sum(1 for c in checks.values() if c["severity"] == "info" and c["count"] > 0)
    total_items = sum(c["count"] for c in checks.values())

    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "file": target_str,
        "checks": checks,
        "summary": (
            f"{total_items} achados em {target_str}: "
            f"{errors} erro(s), {warnings} aviso(s), {infos} info"
        ),
    }


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Lint determinístico da wiki IsAbel")
    p.add_argument("--check", action="append", default=[], metavar="NAME",
                   help="Rodar apenas os checks listados (repetível).")
    p.add_argument("--skip", action="append", default=[], metavar="NAME",
                   help="Pular os checks listados (repetível).")
    p.add_argument("--check-urls", action="store_true",
                   help="Habilita check broken_urls (I/O externo, opt-in).")
    p.add_argument("--file", metavar="PATH",
                   help="Modo single-file: roda apenas checks isoláveis sobre PATH "
                        "(consumido pelo hook PostToolUse). Incompatível com --check/--skip.")
    p.add_argument("--include-pipeline", metavar="CONTENT",
                   help="Relinta a cópia do build em CONTENT (content/ do Quartz), depois dos "
                        "transforms, e sai. Usado pelo deploy.")
    p.add_argument("--list-checks", action="store_true",
                   help="Lista os checks (nome, descrição do docstring, modo) e sai.")
    return p.parse_args(argv)


def lint_pipeline(content: Path) -> dict:
    """Relinta a cópia já transformada pelo build (`link_citations`, glossário,
    embeds, direitos, `prepare_reader`): alvo interno que não existe e sintaxe que
    vazaria crua no HTML. `content` é a pasta `content/` do Quartz.
    """
    paginas = {p.relative_to(content).with_suffix("").as_posix() for p in content.rglob("*.md")}
    paginas |= {k.removesuffix("/index") for k in paginas if k.endswith("/index")}
    ancoras: dict[str, set[str]] = {}
    items: list[dict] = []
    for page in sorted(content.glob("wiki/**/*.md")) + [content / "index.md"]:
        rel = page.relative_to(content).as_posix()
        text = page.read_text(encoding="utf-8")
        body = strip_inline_code(text)
        for i, line in enumerate(body.splitlines(), 1):
            alvos = re.findall(r"(?<!!)\[\[([^\]|\\]+)", line)
            alvos += re.findall(r"\]\(((?:\.\./|/)*wiki/[^)\s]+)\)", line)
            for alvo in alvos:
                caminho, _, anc = re.sub(r"^(?:\.\./|/)+", "", alvo.strip()).partition("#")
                caminho = caminho.rstrip("/").removesuffix(".md")
                if not caminho.startswith("wiki/"):
                    continue
                if caminho not in paginas:
                    items.append({"path": rel, "line": i, "detail": f"link quebrado pelo build: {alvo}"})
                elif anc and caminho.startswith(("wiki/pentateuco/", "wiki/biblia/")):
                    if caminho not in ancoras:
                        f = content / f"{caminho}.md"
                        f = f if f.exists() else content / caminho / "index.md"
                        ancoras[caminho] = {
                            re.sub(r"[^\w-]", "", h.lower().replace(" ", "-"))
                            for h in re.findall(r"^#+ (.+?)\s*$", f.read_text(encoding="utf-8"), re.MULTILINE)
                        }
                    if anc not in ancoras[caminho] and re.sub(r"[^\w-]", "", anc.lower().replace(" ", "-")) not in ancoras[caminho]:
                        items.append({"path": rel, "line": i, "detail": f"âncora inexistente: {alvo}"})
            if re.search(r"\[\[[^\]]*\[\[|\]\([^)]*\[\[|<abbr[^>]*<", line):
                items.append({"path": rel, "line": i, "detail": f"marcação aninhada: {line[:100]}"})
    return {"severity": "error", "count": len(items), "items": items}


def list_checks() -> list[dict]:
    """Catálogo dos checks a partir do registro — fonte única para a skill /lint."""
    out = []
    for name, fn in CHECK_REGISTRY.items():
        doc = (fn.__doc__ or "").strip()
        first = doc.split("\n\n", 1)[0].replace("\n", " ")
        first = re.sub(r"\s+", " ", first)
        first = re.sub(r"^Check\b[^—]{0,12}—\s*", "", first)
        out.append({
            "name": name,
            "descricao": first,
            "single_file": name in SINGLE_FILE_CHECKS,
            "opt_in": name in DEFAULT_SKIP,
        })
    return out


def select_checks(args: argparse.Namespace) -> list[str]:
    all_names = list(CHECK_REGISTRY.keys())
    unknown = [n for n in (args.check + args.skip) if n not in CHECK_REGISTRY]
    if unknown:
        print(json.dumps({"error": f"Check desconhecido: {', '.join(unknown)}",
                          "valid": all_names}), file=sys.stdout)
        sys.exit(2)
    if args.check:
        selected = [n for n in all_names if n in args.check]
    else:
        selected = [n for n in all_names if n not in DEFAULT_SKIP]
        if args.check_urls and "broken_urls" not in selected:
            selected.append("broken_urls")
    selected = [n for n in selected if n not in args.skip]
    return selected


def main(argv: list[str] | None = None):
    args = parse_args(argv if argv is not None else sys.argv[1:])

    if args.list_checks:
        print(json.dumps(list_checks(), ensure_ascii=False, indent=2))
        return

    if args.include_pipeline:
        result = lint_pipeline(Path(args.include_pipeline))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(1 if result["count"] else 0)

    if not WIKI_DIR.exists():
        print(json.dumps({"error": "Diretório wiki/ não encontrado"}), file=sys.stdout)
        sys.exit(1)

    if args.file:
        if args.check or args.skip or args.check_urls:
            print(json.dumps({"error": "--file é incompatível com --check/--skip/--check-urls"}),
                  file=sys.stdout)
            sys.exit(2)
        target = Path(args.file)
        result = lint_single_file(target)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if "error" in result:
            sys.exit(1)
        errors = sum(
            1 for c in result["checks"].values()
            if c["severity"] == "error" and c["count"] > 0
        )
        if errors > 0:
            sys.exit(1)
        return

    pages = collect_pages()
    selected = select_checks(args)
    checks = {name: CHECK_REGISTRY[name](pages) for name in selected}

    errors = sum(1 for c in checks.values() if c["severity"] == "error" and c["count"] > 0)
    warnings = sum(1 for c in checks.values() if c["severity"] == "warning" and c["count"] > 0)
    infos = sum(1 for c in checks.values() if c["severity"] == "info" and c["count"] > 0)
    total_items = sum(c["count"] for c in checks.values())

    result = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "stats": compute_stats(pages),
        "checks": checks,
        "summary": f"{total_items} achados: {errors} categorias com erro, {warnings} com aviso, {infos} info",
    }

    print(json.dumps(result, ensure_ascii=False, indent=2))

    if errors > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
