#!/usr/bin/env python3
"""Pré-processa páginas da wiki transformando citações inline em links.

- Citações Kardec (LE, LM, ESE, C&I, Gênese) → página interna em
  `wiki/pentateuco/`, na questão ou item quando há âncora, senão no capítulo;
  Introdução, Prolegômenos e Conclusão também têm página. Só o que não está
  publicado aqui abre a Kardecpédia.
- Citações da *Revista Espírita* `(RE, mês/ano, …)` → link para o primeiro
  artigo do mês na Kardecpédia (ou para o índice do ano, se o mês não casar).
- Kardec complementar `(OPE, …)`, `(OQE, …)`, `(Viagem Espírita em 1862, …)` →
  página da obra em `wiki/obras/`.
- Citações de complementares no formato `(Autor, *Obra*, ref)` → link para
  `wiki/obras/<slug-da-obra>` quando a página existir.
- Wikilinks com `*ênfase*` no rótulo (gerados aqui ou escritos à mão) → link
  Markdown equivalente, porque o Quartz não converte wikilink com ênfase.

Não toca citações dentro de [[wikilinks]] existentes, [texto](url) já linkado,
`código inline` ou ``` blocos cercados ```.

Uso:
  uv run python scripts/link_citations.py --check wiki/aprofundamentos/expiacao-e-arrependimento.md
  uv run python scripts/link_citations.py --apply /tmp/quartz/content
"""

import argparse
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MAPPING = ROOT / "data" / "kardec-mapping.json"
DEFAULT_REVISTA = ROOT / "data" / "revista-espirita-mapping.json"
DEFAULT_BIBLIA = ROOT / "data" / "biblia-livros.json"
DEFAULT_PENTATEUCO = ROOT / "data" / "pentateuco-anchors.json"
DEFAULT_OBRAS = ROOT / "wiki" / "obras"

# ─── safe zones ───────────────────────────────────────────────────────────────
# Match (in order): fenced code, inline code, wikilinks, existing markdown links.
# These are returned untouched.
SAFE_RE = re.compile(
    r"```.*?```"                  # fenced code (DOTALL)
    r"|`[^`\n]+`"                 # inline code
    r"|^#+\s[^\n]*"               # ATX heading — auto-link em heading não renderiza
    r"|\[\[[^\]\n]+\]\]"          # [[wikilink]] or [[wikilink|alias]]
    r"|\[[^\]\n]+\]\([^)\n]+\)",  # [text](url)
    re.DOTALL | re.MULTILINE,
)

# ─── Kardec citations ─────────────────────────────────────────────────────────
# Captura a citação inteira para passar a um parser específico.
KARDEC_RE = re.compile(
    r"\(\s*(?P<sigla>LE|LM|ESE|C&I|Gênese|Genese)\b(?P<rest>[^)]*)\)"
)

# Citação sem sigla, "(q. 330-343)": só obra com questões numeradas pode ser a dona, e
# é a última citada antes dela no texto. Liga apenas quando essa obra é o LE.
SEM_SIGLA_RE = re.compile(r"\((?P<rest>q\.\s*\d+[^()]*)\)")
DONA_LE_RE = re.compile(r"\bLE\b|Livro dos Esp[íi]ritos")
DONA_OUTRA_RE = re.compile(
    r"Consolador|Leis de Amor|Plantão de Respostas|O que é o Espiritismo|\bOQE\b|\*[^*\n]+\*[^()\n]{0,40}\bq\.",
    re.IGNORECASE,
)

PART_NUM_RE = re.compile(r"(?P<n>[1-5])\s*[ªa°]?\s*parte", re.IGNORECASE)
CAP_RE      = re.compile(r"caps?\.\s*(?P<r>[ivxlcdm]+)\b", re.IGNORECASE)
Q_RE        = re.compile(r"q\.\s*(?P<n>\d+)")
ITEM_RE     = re.compile(r"ite(?:m|ns)\s+(?P<n>\d+)", re.IGNORECASE)
INTRO_RE    = re.compile(r"introdu[çc][ãa]o", re.IGNORECASE)
INTRO_IT_RE = re.compile(r"introdu[çc][ãa]o[^,]*,\s*item\s+(?P<r>[ivxlcdm]+)", re.IGNORECASE)

# Partes fora dos capítulos → nome da página em wiki/pentateuco/<obra>/.
SECAO_RES = [
    (re.compile(r"introdu[çc][ãa]o", re.IGNORECASE), "introducao"),
    (re.compile(r"proleg[ôo]menos", re.IGNORECASE), "prolegomenos"),
    (re.compile(r"conclus[ãa]o", re.IGNORECASE), "conclusao"),
    (re.compile(r"pref[áa]cio", re.IGNORECASE), "prefacio"),
    (re.compile(r"nota sobre esta nova edi[çc][ãa]o", re.IGNORECASE), "nota-sobre-esta-nova-edicao"),
]
# "Introdução, item IV" · "Conclusão, IX"
SECAO_ITEM_RE = re.compile(r"^\s*,?\s*(?:ite(?:m|ns)\s+)?(?P<r>[IVX]+)\b")

# Trecho de citação composta que já é de outra obra: "(ESE, cap. X; LE, q. 999)".
OUTRA_OBRA_RE = re.compile(r"\b(?:LE|LM|ESE|C&I|G[êe]nese|RE|OPE|OQE)\b|\*")

SIGLA_NORM = {"Gênese": "Genese"}

# ─── Revista Espírita ─────────────────────────────────────────────────────────
# (RE, jan/1858, p. 12) | (RE, janeiro/1858) | (RE, fev. de 1860, p. 45)
RE_CITE_RE = re.compile(
    r"\(\s*RE\s*,\s*"
    r"(?P<mes>[A-Za-zçÇãÃáéíóúÁÉÍÓÚâêôÂÊÔ]+)\.?"
    r"(?:\s*/\s*|\s+(?:de\s+)?)"
    r"(?P<ano>1[89]\d{2})"
    r"\b[^)]*\)"
)

MONTHS_NORM = {
    "janeiro": "janeiro", "jan": "janeiro",
    "fevereiro": "fevereiro", "fev": "fevereiro",
    "março": "marco", "marco": "marco", "mar": "marco",
    "abril": "abril", "abr": "abril",
    "maio": "maio", "mai": "maio",
    "junho": "junho", "jun": "junho",
    "julho": "julho", "jul": "julho",
    "agosto": "agosto", "ago": "agosto",
    "setembro": "setembro", "set": "setembro", "sept": "setembro",
    "outubro": "outubro", "out": "outubro",
    "novembro": "novembro", "nov": "novembro",
    "dezembro": "dezembro", "dez": "dezembro",
}

# ─── Kardec complementar ──────────────────────────────────────────────────────
# Sem `;`: citação composta tem outras fontes e não pertence a uma obra só.
KARDEC_COMPL_RE = re.compile(
    r"\((?P<sigla>OPE|OQE|\*?Viagem Espírita em 1862\*?)(?=[,)])[^();\[\]\n]*\)"
)
KARDEC_COMPL_SLUG = {
    "OPE": "obras-postumas",
    "OQE": "o-que-e-o-espiritismo",
    "Viagem Espírita em 1862": "viagem-espirita-em-1862",
}

# ─── Complementares ───────────────────────────────────────────────────────────
# `(Autor, *Obra*, qualquer-coisa)` — pega o primeiro *itálico* dentro do paren.
COMPL_RE = re.compile(
    r"\((?P<head>[^()*]*?),\s*\*(?P<obra>[^*\n]+)\*(?P<tail>[^)]*)\)"
)

# ─── Wikilink com ênfase no rótulo ────────────────────────────────────────────
# O Quartz só converte wikilink contido num único nó de texto; `*itálico*` no
# rótulo parte o nó e o `[[…|…]]` sai literal no HTML. Link Markdown aceita
# ênfase no rótulo, então esses casos são reescritos como `[rótulo](alvo)`.
WIKILINK_ALIAS_RE = re.compile(
    r"\[\[(?P<target>[^\[\]|\n]+?)\\?\|(?P<alias>[^\[\]\n]+)\]\]"
)
EMPHASIS_RE = re.compile(r"\*[^*\s][^*\n]*\*|(?<!\w)_[^_\s][^_\n]*_(?!\w)")

# Stop-words removidas do início do título antes do slug match (artigos PT-BR).
STOP_PREFIXES = ("o ", "a ", "os ", "as ", "um ", "uma ")

# ─── Bíblia ───────────────────────────────────────────────────────────────────
# `(Mateus 5:3)` → wikilink interno para NT (publicado em wiki/biblia/<slug>/<cap>),
# URL externa bibliaonline.com.br para AT. Variantes (Mt, S. Mateus, 1Co, 1 Cor…)
# vêm de data/biblia-livros.json. Anchor `#<vers>` casa com o heading `## <N>`
# usado em cada capítulo NT publicado.
def build_biblia_mapping(data: dict) -> dict:
    variant_to_book: dict[str, dict] = {}
    for book in data["books"]:
        for v in book["variants"]:
            variant_to_book[v] = book
    # Alternação ordenada por tamanho desc — "1 Coríntios" antes de "1 Co".
    variants_sorted = sorted(variant_to_book.keys(), key=lambda s: -len(s))
    pattern = (
        r"\(\s*"
        r"(?P<livro>(?:" + "|".join(re.escape(v) for v in variants_sorted) + r"))"
        r"\.?\s+"                              # ponto opcional após abreviação
        r"(?P<cap>\d+):"
        r"(?P<vers>\d+(?:\s*[-–—,]\s*\d+)*)"  # 3 | 3-5 | 3–5 | 3,5
        r"\s*\)"
    )
    return {
        "regex": re.compile(pattern),
        "variant_to_book": variant_to_book,
        "at_base": data["_at_base"],
        "nt_prefix": data["_nt_prefix"],
    }


def link_biblia(mapping: dict | None) -> callable:
    if not mapping:
        return lambda m: m.group(0)
    variant_to_book = mapping["variant_to_book"]
    at_base = mapping["at_base"]
    nt_prefix = mapping["nt_prefix"]

    def repl(m: re.Match) -> str:
        original = m.group(0)
        book = variant_to_book.get(m.group("livro"))
        if not book:
            return original
        cap = m.group("cap")
        first_vers = re.match(r"\d+", m.group("vers")).group(0)
        if book["testamento"] == "NT":
            label = original.replace("|", r"\|")
            return f"[[{nt_prefix}/{book['slug']}/{cap}#{first_vers}|{label}]]"
        return f"[{original}]({at_base}/{book['abbrev']}/{cap})"
    return repl


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    text = re.sub(r"[-\s]+", "-", text)
    return text


def load_obras_index(obras_dir: Path) -> set[str]:
    if not obras_dir.is_dir():
        return set()
    return {p.stem for p in obras_dir.glob("*.md") if p.stem != "index"}


def resolve_obra_slug(obra_title: str, obras_index: set[str]) -> str | None:
    """Tenta casar o título da obra com um slug em wiki/obras/.

    Estratégias, em ordem:
      1. Slug exato do título.
      2. Slug sem artigo inicial (ex.: "O Consolador" → "consolador").
      3. Slug exato sem prefixo `o-`/`a-` candidato (ambiguidade resolvida só
         se houver match único).
    """
    s = slugify(obra_title)
    if s in obras_index:
        return s

    lowered = obra_title.lower().strip()
    for prefix in STOP_PREFIXES:
        if lowered.startswith(prefix):
            stripped = slugify(obra_title[len(prefix):])
            if stripped in obras_index:
                return stripped
            break

    candidates = [name for name in obras_index if name.endswith("-" + s) or name == s]
    if len(candidates) == 1:
        return candidates[0]
    return None


def trechos_da_obra(rest: str) -> list[str]:
    """Trechos de `rest`, separados por `;`, que pertencem à obra da sigla.

    Sem isto, "(Gênese, cap. XVIII; ESE, cap. III, item 18)" abria o item 18 da
    Gênese: capítulo de um trecho, item do outro."""
    primeiro, *demais = rest.split(";")
    return [primeiro] + [d for d in demais if not OUTRA_OBRA_RE.search(d)]


def kardec_url(mapping: dict, sigla_raw: str, rest: str) -> str | None:
    sigla = SIGLA_NORM.get(sigla_raw, sigla_raw)
    book = mapping["books"].get(sigla)
    if not book:
        return None
    base = mapping["_base"]

    # Introdução com item: (LE, Introdução, item IV)
    m = INTRO_IT_RE.search(rest)
    if m:
        path = book.get("intro_items", {}).get(m.group("r").upper())
        return base + path if path else None

    # Introdução sem item
    if INTRO_RE.search(rest):
        path = book.get("intro")
        return base + path if path else None

    # Capítulo (com ou sem parte): (ESE, cap. III, ...) | (C&I, 1ª parte, cap. VII, ...)
    cap_m = CAP_RE.search(rest)
    if cap_m:
        cap = cap_m.group("r").upper()
        part_m = PART_NUM_RE.search(rest)
        key = f"{part_m.group('n')}:{cap}" if part_m else cap
        # Item dentro do capítulo: (ESE, cap. XVII, item 4) → item_urls["XVII:4"]
        # (ESE/C&I/Gênese reiniciam o nº por capítulo). LM cita item global junto do
        # capítulo (LM, 2ª parte, cap. XX, item 230) → casa no fallback flat item_urls["230"].
        item_m = ITEM_RE.search(rest)
        if item_m:
            items = book.get("item_urls", {})
            ipath = items.get(f"{key}:{item_m.group('n')}") or items.get(item_m.group("n"))
            if ipath:
                return base + ipath
        path = book.get("chapters", {}).get(key)
        return base + path if path else None

    # Item sem capítulo (LM contínuo): (LM, item 230) → item_urls["230"] (chave flat).
    item_m = ITEM_RE.search(rest)
    if item_m:
        ipath = book.get("item_urls", {}).get(item_m.group("n"))
        if ipath:
            return base + ipath

    # Questão (LE): (LE, q. 990) | (LE, q. 149–164) — usa primeira do range.
    # Prefere a URL da própria questão; cai para o capítulo se a questão faltar no mapa.
    q_m = Q_RE.search(rest)
    if q_m:
        n = q_m.group("n")
        qpath = book.get("question_urls", {}).get(n)
        if qpath:
            return base + qpath
        chap_key = book.get("questions", {}).get(n)
        if chap_key:
            path = book.get("chapters", {}).get(chap_key)
            return base + path if path else None
    return None


def kardec_internal_path(anchors: dict, sigla_raw: str, rest: str) -> str | None:
    """Caminho interno para `(sigla, rest)` em wiki/pentateuco/ (manifest
    data/pentateuco-anchors.json): `<obra>/<cap>#<âncora>` quando a questão ou o
    item tem âncora, senão `<obra>/<cap>`; partes fora dos capítulos, `<obra>/<seção>`.
    `None` quando a wiki não publica o trecho — o caller cai no link externo (Kardecpédia)."""
    sigla = SIGLA_NORM.get(sigla_raw, sigla_raw)
    book = anchors.get(sigla)
    if not book:
        return None

    for secao_re, nome in SECAO_RES:
        m = secao_re.match(rest.lstrip(" ,"))
        if m:
            secao = book.get("sections", {}).get(nome)
            if not secao:
                return None
            item = SECAO_ITEM_RE.match(rest.lstrip(" ,")[m.end():])
            return secao["items"].get(item.group("r") if item else "", secao["path"])

    # Questão (LE) — numeração global.
    q_m = Q_RE.search(rest)
    if q_m:
        p = book.get("questions", {}).get(q_m.group("n"))
        if p:
            return p

    # Item: dentro do capítulo (ESE/C&I/Gênese, chave "CAP:n" ou "PARTE:CAP:n")
    # ou global contínuo (LM, chave flat "n").
    item_m = ITEM_RE.search(rest)
    if item_m:
        items = book.get("items", {})
        cap_m = CAP_RE.search(rest)
        if cap_m:
            cap = cap_m.group("r").upper()
            part_m = PART_NUM_RE.search(rest)
            key = f"{part_m.group('n')}:{cap}" if part_m else cap
            p = items.get(f"{key}:{item_m.group('n')}")
            if p:
                return p
        p = items.get(item_m.group("n"))  # LM contínuo
        if p:
            return p

    # Capítulo: citação sem item, ou item sem âncora (C&I 2ª parte, preces do ESE).
    cap_m = CAP_RE.search(rest)
    if cap_m:
        cap = cap_m.group("r").upper()
        part_m = PART_NUM_RE.search(rest)
        key = f"{part_m.group('n')}:{cap}" if part_m else cap
        return book.get("chapters", {}).get(key)
    return None


def link_kardec(mapping: dict, anchors: dict | None = None) -> callable:
    """Prefere link interno (wikilink p/ wiki/pentateuco/) quando a wiki publica
    o trecho; senão, link externo p/ Kardecpedia; senão, deixa intacto."""
    prefix = (anchors or {}).get("_prefix", "wiki/pentateuco")

    def repl(m: re.Match) -> str:
        original = m.group(0)
        trechos = trechos_da_obra(m.group("rest"))
        for trecho in trechos if anchors else []:
            ipath = kardec_internal_path(anchors, m.group("sigla"), trecho)
            if ipath:
                label = original.replace("|", r"\|")
                return f"[[{prefix}/{ipath}|{label}]]"
        for trecho in trechos:
            url = kardec_url(mapping, m.group("sigla"), trecho)
            if url:
                return f"[{original}]({url})"
        return original
    return repl


def link_sem_sigla(text: str, anchors: dict | None) -> str:
    """"(q. 358)" → link para o LE, se o LE é a última obra de questões citada antes."""
    if not anchors:
        return text
    prefix = anchors.get("_prefix", "wiki/pentateuco")
    seguras = [m.span() for m in SAFE_RE.finditer(text)]
    ultima = lambda rx, fim: max((m.start() for m in rx.finditer(text, 0, fim)), default=-1)

    def repl(m: re.Match) -> str:
        if any(a <= m.start() < b for a, b in seguras):
            return m.group(0)
        le = ultima(DONA_LE_RE, m.start())
        if le < 0 or ultima(DONA_OUTRA_RE, m.start()) > le or OUTRA_OBRA_RE.search(m.group("rest")):
            return m.group(0)
        ipath = kardec_internal_path(anchors, "LE", m.group("rest"))
        return f"[[{prefix}/{ipath}|{m.group(0)}]]" if ipath else m.group(0)

    return SEM_SIGLA_RE.sub(repl, text)


def revista_url(mapping: dict, mes_raw: str, ano_raw: str, titulo: str = "") -> str | None:
    """Resolve (RE, mês/ano) → URL.

    Estratégia:
      0. Se a citação traz o título entre aspas e ele casa com um só artigo do
         mês, retorna a URL desse artigo.
      1. Se o mês casa com algum artigo daquele ano, retorna a URL do
         **primeiro artigo do mês** (proximidade máxima dentro do que a
         Kardecpédia expõe — não há âncora por página da revista).
      2. Caso contrário, retorna a URL do índice do ano.
    """
    ano = mapping.get("anos", {}).get(ano_raw)
    if not ano:
        return None
    mes = MONTHS_NORM.get(mes_raw.lower())
    if mes:
        do_mes = [a for a in ano.get("artigos", []) if a.get("mes") == mes]
        alvo = slugify(titulo)
        if alvo:
            urls = {a["url"] for a in do_mes if a.get("url")
                    and f"-{alvo}-" in f"-{a['url'].rstrip('/').rsplit('/', 1)[-1]}-"}
            if len(urls) == 1:
                return urls.pop()
        if do_mes:
            return do_mes[0].get("url") or ano.get("url")
    return ano.get("url")


def link_revista(mapping: dict | None) -> callable:
    if not mapping:
        return lambda m: m.group(0)
    def repl(m: re.Match) -> str:
        original = m.group(0)
        titulo = re.search(r'["“]([^"”]+)["”]', original)
        url = revista_url(mapping, m.group("mes"), m.group("ano"), titulo.group(1) if titulo else "")
        return f"[{original}]({url})" if url else original
    return repl


def link_kardec_complementar(obras_index: set[str]) -> callable:
    def repl(m: re.Match) -> str:
        slug = KARDEC_COMPL_SLUG[m.group("sigla").strip("*")]
        if slug not in obras_index:
            return m.group(0)
        label = m.group(0).replace("|", r"\|")
        return f"[[wiki/obras/{slug}|{label}]]"
    return repl


def link_complementar(obras_index: set[str]) -> callable:
    def repl(m: re.Match) -> str:
        original = m.group(0)
        slug = resolve_obra_slug(m.group("obra"), obras_index)
        if not slug:
            return original
        # Wikilink Obsidian; o pipe preserva o texto da citação como label.
        label = original.replace("|", r"\|")
        return f"[[wiki/obras/{slug}|{label}]]"
    return repl


def emphasis_wikilinks_to_markdown(text: str) -> str:
    """Reescreve `[[alvo|rótulo com *ênfase*]]` como `[rótulo com *ênfase*](alvo)`."""
    def repl(m: re.Match) -> str:
        alias = m.group("alias")
        if not EMPHASIS_RE.search(alias):
            return m.group(0)
        target = m.group("target").strip()
        if " " in target:
            target = f"<{target}>"
        return f"[{alias}]({target})"

    out, last = [], 0
    for safe in SAFE_RE.finditer(text):
        out.append(text[last:safe.start()])
        zone = safe.group(0)
        # Só a zona que é o próprio wikilink; code, heading e embed (`![[…]]`)
        # seguem intactos.
        is_embed = safe.start() > 0 and text[safe.start() - 1] == "!"
        if zone.startswith("[[") and not is_embed:
            zone = WIKILINK_ALIAS_RE.sub(repl, zone)
        out.append(zone)
        last = safe.end()
    out.append(text[last:])
    return "".join(out)


def transform(
    text: str,
    mapping: dict,
    obras_index: set[str],
    revista_mapping: dict | None = None,
    biblia_mapping: dict | None = None,
    pentateuco_anchors: dict | None = None,
) -> str:
    text = link_sem_sigla(text, pentateuco_anchors)
    repl_kardec = link_kardec(mapping, pentateuco_anchors)
    repl_revista = link_revista(revista_mapping)
    repl_biblia = link_biblia(biblia_mapping)
    repl_kcompl = link_kardec_complementar(obras_index)
    repl_compl = link_complementar(obras_index)

    def dispatch(segment: str) -> str:
        # 1) Kardec Pentateuco/complementares
        segment = KARDEC_RE.sub(repl_kardec, segment)
        # 2) Revista Espírita
        segment = RE_CITE_RE.sub(repl_revista, segment)
        # 3) Bíblia (Mateus 5:3) — antes do complementar genérico, que pegaria *itálico*.
        if biblia_mapping is not None:
            segment = biblia_mapping["regex"].sub(repl_biblia, segment)
        # 4) Kardec complementar (OPE, OQE, Viagem)
        segment = KARDEC_COMPL_RE.sub(repl_kcompl, segment)
        # 5) Complementares (após Kardec — se já virou link, está dentro de safe zone na próxima passada)
        segment = COMPL_RE.sub(repl_compl, segment)
        return segment

    out, last = [], 0
    for safe in SAFE_RE.finditer(text):
        out.append(dispatch(text[last:safe.start()]))
        out.append(safe.group(0))
        last = safe.end()
    out.append(dispatch(text[last:]))
    return emphasis_wikilinks_to_markdown("".join(out))


def process_path(
    path: Path,
    mapping: dict,
    obras_index: set[str],
    apply: bool,
    revista_mapping: dict | None = None,
    biblia_mapping: dict | None = None,
    pentateuco_anchors: dict | None = None,
) -> bool:
    """Returns True se houve mudança."""
    original = path.read_text(encoding="utf-8")
    new = transform(original, mapping, obras_index, revista_mapping, biblia_mapping,
                    pentateuco_anchors)
    if new == original:
        return False
    if apply:
        path.write_text(new, encoding="utf-8")
    else:
        diff = difflib.unified_diff(
            original.splitlines(keepends=True),
            new.splitlines(keepends=True),
            fromfile=str(path), tofile=str(path) + " (linked)",
        )
        sys.stdout.writelines(diff)
    return True


def iter_md(target: Path):
    if target.is_file():
        if target.suffix == ".md":
            yield target
    else:
        yield from sorted(target.rglob("*.md"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true", help="diff em stdout, não escreve")
    g.add_argument("--apply", action="store_true", help="escreve in-place no path")
    ap.add_argument("path", type=Path, help="arquivo .md ou diretório de conteúdo")
    ap.add_argument("--mapping", type=Path, default=DEFAULT_MAPPING)
    ap.add_argument("--revista-mapping", type=Path, default=DEFAULT_REVISTA,
                    help="mapping da Revista Espírita (json gerado por download_revista_espirita.py)")
    ap.add_argument("--biblia-mapping", type=Path, default=DEFAULT_BIBLIA,
                    help="tabela dos 66 livros bíblicos (NT → link interno wiki/biblia/, AT → URL externa)")
    ap.add_argument("--pentateuco-anchors", type=Path, default=DEFAULT_PENTATEUCO,
                    help="manifest de âncoras do Pentateuco (gerado por publish_pentateuco.py); "
                         "habilita link interno preferencial p/ wiki/pentateuco/")
    ap.add_argument("--obras-dir", type=Path, default=DEFAULT_OBRAS,
                    help="diretório com wiki/obras/*.md para indexar slugs")
    args = ap.parse_args(argv)

    mapping = json.loads(args.mapping.read_text(encoding="utf-8"))
    revista_mapping = (
        json.loads(args.revista_mapping.read_text(encoding="utf-8"))
        if args.revista_mapping.exists() else None
    )
    biblia_mapping = (
        build_biblia_mapping(json.loads(args.biblia_mapping.read_text(encoding="utf-8")))
        if args.biblia_mapping.exists() else None
    )
    pentateuco_anchors = (
        json.loads(args.pentateuco_anchors.read_text(encoding="utf-8"))
        if args.pentateuco_anchors.exists() else None
    )
    # Quando --apply em /tmp/quartz/content, obras está em <content>/wiki/obras
    obras_dir = args.obras_dir
    if not obras_dir.is_dir() and (args.path / "wiki" / "obras").is_dir():
        obras_dir = args.path / "wiki" / "obras"
    obras_index = load_obras_index(obras_dir)

    changed = 0
    total = 0
    for p in iter_md(args.path):
        total += 1
        if process_path(p, mapping, obras_index, apply=args.apply,
                        revista_mapping=revista_mapping,
                        biblia_mapping=biblia_mapping,
                        pentateuco_anchors=pentateuco_anchors):
            changed += 1

    verb = "modificados" if args.apply else "com mudanças pendentes"
    print(f"\n{changed}/{total} arquivos {verb}", file=sys.stderr)
    return 0 if (args.apply or changed == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
