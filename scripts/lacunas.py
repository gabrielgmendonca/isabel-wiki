#!/usr/bin/env python3
"""Onde a wiki tem buraco: capítulos do Pentateuco sem citação e links sem volta.

    python3 scripts/lacunas.py capitulos            # capítulos que nenhuma página cita
    python3 scripts/lacunas.py links --de epistola  # A cita B, B não cita A
    python3 scripts/lacunas.py links --de parabola --para conceito --min 2

`links` é lista de candidatos, não de erros: o site já mostra os links de entrada
("Páginas que citam esta"), então só vale escrever a volta quando ela ajuda a ler.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / ".claude" / "skills"))
from _lib.wiki_utils import collect_pages, parse_frontmatter  # noqa: E402
from kardec_structure import NEXT_SIGLA_RE, _roman_to_int  # noqa: E402

FORA = ("wiki/pentateuco/", "wiki/biblia/", "wiki/sinteses/catalogo", "wiki/sinteses/estatisticas")
GRUPOS = {
    "epistola": lambda s: s.startswith("wiki/obras/") and "epistola-" in s,
    "parabola": lambda s: "parabola" in s,
    "conceito": lambda s: s.startswith("wiki/conceitos/") and "parabola" not in s,
    "lei": lambda s: s.startswith("wiki/conceitos/leis-morais/"),
    "personalidade": lambda s: s.startswith("wiki/personalidades/"),
    "obra": lambda s: s.startswith("wiki/obras/"),
    "questao": lambda s: s.startswith("wiki/questoes/"),
}


def paginas() -> dict[str, str]:
    r = {}
    for p in collect_pages():
        rel = p.as_posix().removesuffix(".md")
        if not rel.startswith(FORA):
            r[rel] = p.read_text(encoding="utf-8")
    return r


OBRA_DIR = {"LE": "livro-dos-espiritos", "LM": "livro-dos-mediuns", "ESE": "evangelho-segundo-o-espiritismo",
            "C&I": "ceu-e-inferno", "Gênese": "genese"}


def capitulos(pags: dict[str, str]) -> dict[str, list[str]]:
    """Capítulos (do Pentateuco publicado) que nenhuma página cita, por obra.
    LE fica de fora: cita-se por questão, e a cobertura dela está em /stats."""
    faltam = {}
    for sigla in ("LM", "ESE", "C&I", "Gênese"):
        citados = set()
        for texto in pags.values():
            for m in re.finditer(rf"(?<![\w&]){sigla},? ([^)\]]*)", texto):
                trecho = NEXT_SIGLA_RE.split(m[1])[0]
                parte = re.search(r"([12])ª parte", trecho)
                for ini, fim in re.findall(r"caps?\. ([IVXLC]+)(?:\s*[-–—e]\s*([IVXLC]+)\b)?", trecho):
                    a = _roman_to_int(ini)
                    b = _roman_to_int(fim) if fim else a
                    citados |= {(parte and parte[1], n) for n in range(a, b + 1)}
        falta = []
        for arq in sorted((ROOT / "wiki/pentateuco" / OBRA_DIR[sigla]).glob("*cap-*.md")):
            m = re.fullmatch(r"(?:parte-(\d)-)?cap-([ivxlc]+)", arq.stem)
            if m and (m[1], _roman_to_int(m[2].upper())) not in citados:
                falta.append(arq.stem)
        faltam[sigla] = falta
    return faltam


def links(pags: dict[str, str], de: str, para: str) -> list[tuple[int, str, str]]:
    saida = {p: Counter(a.rstrip("/\\") for a in re.findall(r"\[\[([^\]|#\\]+)", t)) for p, t in pags.items()}
    return sorted(
        ((n, a, b) for a in pags if GRUPOS[de](a) for b, n in saida[a].items()
         if b in pags and b != a and GRUPOS[para](b) and a not in saida[b]),
        key=lambda x: (-x[0], x[1], x[2]),
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("capitulos")
    ln = sub.add_parser("links")
    ln.add_argument("--de", choices=GRUPOS, default="parabola")
    ln.add_argument("--para", choices=GRUPOS, default="conceito")
    ln.add_argument("--min", type=int, default=1, help="mínimo de menções de A a B")
    a = ap.parse_args()
    pags = paginas()
    if a.cmd == "capitulos":
        for sigla, falta in capitulos(pags).items():
            print(f"{sigla}: {', '.join(falta) or 'todos citados'}")
        return 0
    pares = [x for x in links(pags, a.de, a.para) if x[0] >= a.min]
    for n, de, para in pares:
        print(f"{n}×  {de} → {para}")
    print(f"{len(pares)} par(es) sem volta")
    return 0


if __name__ == "__main__":
    sys.exit(main())
