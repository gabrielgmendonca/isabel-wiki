#!/usr/bin/env python3
"""Enriquece `wiki/biblia/<livro>/index.md` com dados que já estão na wiki:

- o que cada capítulo traz, dos títulos `**Cap. N — …**` da página da obra;
- as passagens que Kardec transcreve no ESE e em *A Gênese*, com o item.

    python3 scripts/build_nt_index.py            # regrava os 27 índices
    python3 scripts/build_nt_index.py --check    # sai com 1 se algum difere

Nada é escrito à mão aqui: corrigir na página da obra e rodar de novo.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIBLIA = ROOT / "wiki" / "biblia"
FONTES = {"ESE": "evangelho-segundo-o-espiritismo", "Gênese": "genese"}
# Locus errado na própria edição: o chamado de Mateus está em 9:9; o interrogatório
# de Jesus em Marcos, em 14:60 (o cap. 16 tem 20 versículos).
ERRATAS = {"S. Mateus, 4:9.": "S. Mateus, 9:9.", "S. Marcos, 16:60 a 63.": "S. Marcos, 14:60 a 63."}
_LOCUS = r"(\d+):(\d+)((?:\s*(?:,|-|–|a|e)\s*\d+(?!:))*)"


def passagens() -> dict[str, dict[tuple[int, int], tuple[str, list[str]]]]:
    """slug do livro → {(cap, vers): ("5:3–12", [link do item em Kardec, …])}"""
    livros = json.loads((ROOT / "data" / "biblia-livros.json").read_text(encoding="utf-8"))["books"]
    v2s = {v: b["slug"] for b in livros for v in b["variants"]}
    v2s |= {re.sub(r"^([12]) (.+)", r"\1ª Epístola aos \2", v): s for v, s in v2s.items()}
    minusculo = {v.lower(): s for v, s in v2s.items()}
    nomes = "|".join(re.escape(v) for v in sorted(v2s, key=len, reverse=True))
    ref = re.compile(rf"(?<![\w])({nomes}),? {_LOCUS}(?:; {_LOCUS})*", re.IGNORECASE)
    r: dict[str, dict] = defaultdict(dict)
    for sigla, obra in FONTES.items():
        for arq in sorted((ROOT / "wiki" / "pentateuco" / obra).glob("cap-*.md")):
            cap = arq.stem.removeprefix("cap-").upper()
            blocos = re.split(r"^## item (\d+)$", arq.read_text(encoding="utf-8"), flags=re.MULTILINE)
            for item, corpo in zip(blocos[1::2], blocos[2::2]):
                for par in re.findall(r"\(([^()]*\d+:\d+[^()]*)\)", re.sub(r"[\s>]+", " ", corpo)):
                    par = ERRATAS.get(par.strip(), par.split("Ver também")[0])
                    for m in ref.finditer(par):
                        slug = minusculo[m[1].lower()]
                        if not (BIBLIA / slug).is_dir():  # Antigo Testamento
                            continue
                        for c, v, resto in re.findall(_LOCUS, m[0]):
                            texto = f"{c}:{v}" + re.sub(r"\s*(?:-|–|\ba\b)\s*", "–", resto).rstrip()
                            link = f"[[wiki/pentateuco/{obra}/{arq.stem}#item {item}\\|{sigla}, cap. {cap}, item {item}]]"
                            _, links = r[slug].setdefault((int(c), int(v)), (texto, []))
                            if link not in links:
                                links.append(link)
    return r


def titulos(obra: Path) -> dict[int, str]:
    if not obra.exists():
        return {}
    t = {}
    for n, titulo in re.findall(r"^\s*(?:[-*] )?\*\*Cap\. (\d+)\s*[—–-]\s*(.+?)\.?\*\*", obra.read_text(encoding="utf-8"), re.MULTILINE):
        titulo = re.sub(r"\[\[[^\]|]+\|([^\]]+)\]\]", r"\1", titulo).replace("*", "").strip()
        t.setdefault(int(n), titulo)
    return t


def gerar(index: Path, refs: dict) -> str:
    slug = index.parent.name
    texto = index.read_text(encoding="utf-8")
    cabeca = texto.split("## Capítulos")[0].rstrip()
    obra = re.search(r"\[\[(wiki/obras/[^\]|]+)", cabeca)
    tit = titulos(ROOT / f"{obra[1]}.md") if obra else {}
    caps = sorted(int(p.stem) for p in index.parent.glob("[0-9]*.md"))
    partes = [cabeca, "", "## Capítulos", ""]
    if len([c for c in caps if c in tit]) * 2 >= len(caps):
        partes += [f"- [[wiki/biblia/{slug}/{c}|Capítulo {c}]]" + (f": {tit[c]}" if c in tit else "") for c in caps]
    else:
        partes.append(", ".join(f"[[wiki/biblia/{slug}/{c}|{c}]]" for c in caps))
    if refs:
        partes += ["", "## Passagens que Kardec comenta", "",
                   "Trechos deste livro transcritos em *O Evangelho segundo o Espiritismo* (ESE) e em *A Gênese*, com o item em que aparecem.", "",
                   "| Passagem | Onde Kardec a comenta |", "|---|---|"]
        for (c, v), (loc, links) in sorted(refs.items()):
            partes.append(f"| [[wiki/biblia/{slug}/{c}#{v}\\|{loc}]] | {' · '.join(links)} |")
    return "\n".join(partes) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    refs, mudou = passagens(), []
    for index in sorted(BIBLIA.glob("*/index.md")):
        novo = gerar(index, refs.get(index.parent.name, {}))
        if novo != index.read_text(encoding="utf-8"):
            mudou.append(index.parent.name)
            if not a.check:
                index.write_text(novo, encoding="utf-8")
    print(f"{len(mudou)} índice(s) {'desatualizado(s)' if a.check else 'regravado(s)'}: {', '.join(mudou)}")
    return 1 if a.check and mudou else 0


if __name__ == "__main__":
    sys.exit(main())
