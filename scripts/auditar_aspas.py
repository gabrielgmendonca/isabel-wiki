#!/usr/bin/env python3
"""Confere as aspas da wiki contra a obra citada — fora do Pentateuco.

O Pentateuco tem `reverse_locus.py` (índice por questão/item). Este módulo cobre
o resto: autores complementares (`(Autor / Médium, *Obra*, cap. N)`), Kardec
complementar (OPE, OQE, Viagem), *Revista Espírita* (por mês), a Bíblia (ACF) e
as aspas das páginas de `wiki/obras/` contra o texto da própria obra. É a
comparação por código da auditoria de dez/2026, refeita como ferramenta.

Uma aspa **bate** quando cada pedaço entre `[...]` aparece no texto-fonte, na
ordem em que foi citado (acento, caixa e pontuação não contam). Se não bate,
`cobertura` diz que fração das palavras cai em sequências de 4 palavras da fonte:
perto de 1 é variação de transcrição; perto de 0, frase que não está na obra.

Quando a obra não está em `raw/`, a aspa é **abstida**, nunca acusada. Casos
lidos e aceitos à mão ficam em `data/citacao-aspas-aceitas.json`, chave
`complementares`.

    python3 scripts/auditar_aspas.py                    # resumo + suspeitas
    python3 scripts/auditar_aspas.py --min 0.9 --json   # tudo que não é literal
    python3 scripts/auditar_aspas.py wiki/conceitos/caridade.md
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / ".claude" / "skills"))

from _lib.wiki_utils import strip_inline_code  # noqa: E402
from _slug import canonical_for  # noqa: E402
from link_citations import MONTHS_NORM  # noqa: E402
from reverse_locus import normalize  # noqa: E402

RAW = ROOT / "raw"
ACEITAS = ROOT / "data" / "citacao-aspas-aceitas.json"
MIN_PALAVRAS = 6
NGRAMA = 4
# Abaixo disto a frase é suspeita. Entre isto e 1.0 fica a variação de edição e
# de transcrição (raw com OCR, colchete de adaptação), que só o `--min` mostra.
COBERTURA_MIN = 0.5

_ASPA_RE = re.compile(r'["“]([^"”\n]{20,}?)["”]([\s,.:;…–—*_-]*)(\((?:[^()\n]|\([^()\n]*\))*\))?')
_ELISAO_RE = re.compile(r"\[[^\]]*\]|\(\s*(?:\.\.\.|…)\s*\)|\.\.\.|…")
_ALIAS_RE = re.compile(r"\[\[([^\]|]*?)\\?\|([^\]]+)\]\]")
_OBRA_ITALICO_RE = re.compile(r"\*([^*\n]+)\*")
_OBRA_LINK_RE = re.compile(r"\[\[wiki/obras/([a-z0-9-]+)")
_RE_RE = re.compile(r"\(\s*\*?(?:RE|Revista Esp[íi]rita)\*?\s*,\s*([A-Za-zçÇ]+)\.?\s*(?:/|de|\s)\s*(1[89]\d\d)")
_PENTATEUCO_RE = re.compile(r"\b(?:LE|LM|ESE|C&I|G[êe]nese)\b")
_COMPL = {
    "OPE": "obras-postumas-feb", "OQE": "o-que-e-o-espiritismo",
    "Viagem Espírita em 1862": "viagem-espirita-em-1862",
}
_COMPL_RE = re.compile(r"\(\s*\*?(OPE|OQE|Viagem Espírita em 1862)\b")


@dataclass
class Achado:
    path: str
    line: int
    quote: str
    citation: str
    fonte: str
    cobertura: float


@lru_cache(maxsize=1)
def _indice_raw() -> dict[str, tuple[Path, ...]]:
    """slug canônico → arquivos de texto em `raw/` (menos Bíblia, RE e palestras)."""
    idx: dict[str, list[Path]] = {}
    for base in ("autores", "mediuns", "kardec/complementares", "artigos", "kardec/biografias"):
        for p in (RAW / base).rglob("*.md"):
            if p.name.endswith((".index.md", ".resumo.md")):
                continue
            # Obra em tomos: `<obra>-vol-2.md` também responde por `<obra>`.
            # Slug com o crédito colado (`…-psicografia-divaldo-…`) também.
            chave = re.sub(r"-(?:vol-\d+|psicografia-.+|pelo-espirito-.+)$", "", p.stem)
            for k in {chave, p.stem}:
                idx.setdefault(k, []).append(p)
    return {k: tuple(v) for k, v in idx.items()}


@lru_cache(maxsize=None)
def _texto(p: Path) -> str:
    # Hifenização de fim de linha do PDF partiria a palavra em duas.
    t = p.read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"(\w)[-¬]\n\s*(\w)", r"\1\2", t)
    t = re.sub(r"\[\^?\d+\]|<[^>\n]+>", " ", t)
    return f" {normalize(t)} "


@lru_cache(maxsize=None)
def _ngramas(p: Path) -> frozenset[tuple[str, ...]]:
    w = _texto(p).split()
    return frozenset(tuple(w[i:i + NGRAMA]) for i in range(len(w) - NGRAMA + 1))


def _slug(titulo: str) -> str:
    return canonical_for(re.sub(r"[*_]", "", titulo).strip())


# Transcrição de vídeo com conferência própria (`pinga_fogo.py checar`, no CI).
_FORA = {"pinga-fogo", "pinga-fogo-ii"}


def _raw_da_obra(slug: str) -> tuple[Path, ...]:
    return () if slug in _FORA else _indice_raw().get(slug, ())


@lru_cache(maxsize=1)
def _livros() -> tuple[re.Pattern, dict[str, str]]:
    dados = json.loads((ROOT / "data" / "biblia-livros.json").read_text(encoding="utf-8"))
    v2s = {v: b["slug"] for b in dados["books"] for v in b["variants"]}
    alt = "|".join(re.escape(v) for v in sorted(v2s, key=len, reverse=True))
    return re.compile(rf"(?<!\w)({alt})\.?\s+(\d+)\s*[:.,]\s*\d+"), v2s


def fontes_da_citacao(cit: str) -> tuple[Path, ...]:
    """Arquivos de `raw/` em que a aspa pode estar; vazio = abster."""
    limpo = _ALIAS_RE.sub(r"\2", cit)
    if m := _RE_RE.search(limpo):
        mes = MONTHS_NORM.get(m[1].lower())
        pasta = RAW / "kardec" / "revista-espirita" / m[2]
        return tuple(sorted(pasta.glob(f"*-{mes}.md"))) if mes else ()
    if _PENTATEUCO_RE.search(limpo):
        return ()  # coberto por reverse_locus
    if m := _COMPL_RE.search(limpo):
        return _raw_da_obra(_COMPL[m[1]])
    # A primeira obra nomeada é a fonte; as seguintes são comparação.
    if m := _OBRA_ITALICO_RE.search(cit):
        link = _OBRA_LINK_RE.search(cit)
        if link and link.start() < m.start():
            return _raw_da_obra(link[1])
        return _raw_da_obra(_slug(m[1]))
    if m := _OBRA_LINK_RE.search(cit):
        return _raw_da_obra(m[1])
    # Só a citação que COMEÇA pela referência bíblica dá a fonte: "(cap. 5; cf.
    # Mt 17:21)" e "(3:10, citando Dt 27:26)" apontam o eco, não a origem.
    livro_re, v2s = _livros()
    if not re.match(r"\(\s*" + livro_re.pattern, limpo) or re.search(r"\bcitad[oa]\b", limpo):
        return ()
    caps = {RAW / "biblia-acf" / v2s[m[1]] / f"{m[2]}.md" for m in livro_re.finditer(limpo)}
    caps = {c for c in caps if c.exists()}
    if caps:
        # Kardec cita os Evangelhos por outra tradução; a aspa pode vir dele.
        return tuple(sorted(caps)) + tuple(
            p for p in sorted((RAW / "kardec" / "pentateuco").glob("*.md"))
            if not p.name.endswith((".index.md", ".resumo.md"))
        ) + _raw_da_obra(_COMPL["OPE"])
    return ()


def cobertura(aspa: str, fontes: tuple[Path, ...]) -> float:
    """1.0 se os pedaços aparecem na ordem em alguma fonte; senão, a fração de
    palavras dentro de n-gramas da melhor fonte."""
    pedacos = [f" {n} " for x in _ELISAO_RE.split(aspa) if (n := normalize(x))]
    if not pedacos:
        return 1.0
    for f in fontes:
        pos, texto = 0, _texto(f)
        for ped in pedacos:
            pos = texto.find(ped, pos)
            if pos < 0:
                break
            pos += len(ped) - 1
        else:
            return 1.0
    melhor = 0.0
    listas = [ped.split() for ped in pedacos]
    total = sum(map(len, listas))
    for f in fontes:
        gramas, dentro = _ngramas(f), 0
        for w in listas:
            if len(w) < NGRAMA:
                dentro += len(w) if f" {' '.join(w)} " in _texto(f) else 0
                continue
            marcadas: set[int] = set()
            for i in range(len(w) - NGRAMA + 1):
                if tuple(w[i:i + NGRAMA]) in gramas:
                    marcadas.update(range(i, i + NGRAMA))
            dentro += len(marcadas)
        melhor = max(melhor, dentro / total)
    return min(melhor, 0.99)


def _aceitas() -> list[dict]:
    try:
        return json.loads(ACEITAS.read_text(encoding="utf-8")).get("complementares", [])
    except (OSError, json.JSONDecodeError):
        return []


def _aceita(path: str, aspa: str, lista: list[dict]) -> bool:
    n = normalize(aspa)
    return any(path.endswith(e["path"]) and normalize(e["quote_contem"]) in n for e in lista)


def auditar(pages: list[Path], limite: float = COBERTURA_MIN, linhas=None) -> tuple[list[Achado], dict[str, int]]:
    """Achados com cobertura < `limite` e a contagem conferidas/abstidas."""
    if linhas is None:  # uso pela CLI; o lint passa a sua (e evita o ciclo)
        sys.path.insert(0, str(ROOT / ".claude" / "skills" / "lint" / "scripts"))
        from lint_wiki import _logical_lines as linhas

    achados: list[Achado] = []
    n = {"conferidas": 0, "abstidas": 0}
    aceitas = _aceitas()
    for page in pages:
        partes = page.parts
        if "biblia" in partes or "pentateuco" in partes:
            continue
        propria = _raw_da_obra(page.stem) if "obras" in partes else ()
        body = strip_inline_code(page.read_text(encoding="utf-8"))
        for linha, texto in linhas(body):
            for m in _ASPA_RE.finditer(texto):
                aspa, cit = m[1], m[3] or ""
                aspa = _ALIAS_RE.sub(r"\2", aspa)
                if len(normalize(_ELISAO_RE.sub(" ", aspa)).split()) < MIN_PALAVRAS:
                    continue
                fontes = fontes_da_citacao(cit) if cit else ()
                # Na página da obra, "(cap. 22)" sem outra obra é a própria.
                if not fontes and propria and re.match(r"\(\s*(?:cap|q|p|parte|item|pref|intro|\d)", cit, re.I):
                    fontes = propria
                elif fontes and propria:
                    fontes += propria  # versículo como a própria obra o cita
                if not fontes:
                    n["abstidas"] += 1
                    continue
                n["conferidas"] += 1
                c = cobertura(aspa, fontes)
                if c < limite and not _aceita(str(page), aspa, aceitas):
                    achados.append(Achado(str(page), linha, aspa, cit, fontes[0].stem, round(c, 2)))
    return achados, n


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paginas", nargs="*", type=Path)
    ap.add_argument("--min", type=float, default=COBERTURA_MIN, help="listar cobertura abaixo disto")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    pages = a.paginas or sorted(Path("wiki").rglob("*.md"))
    achados, n = auditar(pages, a.min)
    achados.sort(key=lambda x: x.cobertura)
    if a.json:
        print(json.dumps({"contagem": n, "achados": [asdict(x) for x in achados]}, ensure_ascii=False, indent=1))
    else:
        for x in achados:
            print(f"{x.cobertura:.2f} {x.path}:{x.line} [{x.fonte}] {x.citation}\n     “{x.quote[:200]}”")
        print(f"\n{n['conferidas']} conferidas, {n['abstidas']} abstidas, {len(achados)} abaixo de {a.min}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
