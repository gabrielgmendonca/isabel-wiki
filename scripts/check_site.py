#!/usr/bin/env python3
"""Confere o site já construído, antes de publicar: links internos e tempo de build.

O lint vê o markdown; daqui para a frente quem escreve os links é o Quartz (slug,
pasta com index, assuntos, breadcrumbs). Este é o último ponto em que um 404 ainda
não chegou ao leitor.

    python3 scripts/check_site.py /tmp/quartz/public
    python3 scripts/check_site.py /tmp/quartz/public --segundos 95

Link interno quebrado sai com código 1. Tempo acima de `LIMITE` × a referência de
`data/build-baseline.json` só avisa (`::warning::`): build lento não é site errado.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
BASELINE = ROOT / "data" / "build-baseline.json"
LIMITE = 1.5
_HREF_RE = re.compile(r'<a\b[^>]*?\bhref="([^"]+)"')


def links_quebrados(public: Path) -> Counter[tuple[str, str]]:
    """(alvo, página de exemplo) → ocorrências. Alvo é relativo a `public`."""
    arquivos = {p.relative_to(public).as_posix() for p in public.rglob("*") if p.is_file()}
    base = f"/{json.loads(BASELINE.read_text(encoding='utf-8'))['base']}/"
    ruins: Counter[str] = Counter()
    exemplo: dict[str, str] = {}
    for html in public.rglob("*.html"):
        pagina = html.relative_to(public)
        for href in set(_HREF_RE.findall(html.read_text(encoding="utf-8"))):
            u = urlsplit(href.replace("&amp;", "&"))
            if u.scheme or u.netloc or not u.path:
                continue
            caminho = unquote(u.path)
            if caminho.startswith("/"):
                alvo = Path(caminho.removeprefix(base).lstrip("/"))
            else:
                alvo = pagina.parent / caminho
            partes: list[str] = []
            for parte in alvo.parts:
                if parte == "..":
                    partes = partes[:-1]
                elif parte != ".":
                    partes.append(parte)
            nome = "/".join(partes)
            if not ({nome, f"{nome}.html", f"{nome}/index.html".lstrip("/")} & arquivos):
                ruins[nome] += 1
                exemplo.setdefault(nome, pagina.as_posix())
    return Counter({(k, exemplo[k]): n for k, n in ruins.items()})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("public", type=Path)
    ap.add_argument("--segundos", type=float, help="duração do build, para comparar com a referência")
    a = ap.parse_args()

    if a.segundos is not None:
        ref = json.loads(BASELINE.read_text(encoding="utf-8"))["segundos"]
        print(f"build: {a.segundos:.0f}s (referência {ref}s)")
        if a.segundos > LIMITE * ref:
            print(f"::warning::build do Quartz levou {a.segundos:.0f}s, mais de {LIMITE}× a referência "
                  f"de {ref}s. Se for o novo normal, atualize data/build-baseline.json.")

    ruins = links_quebrados(a.public)
    for (alvo, pagina), n in ruins.most_common(40):
        print(f"::error::link interno quebrado: {alvo} ({n}×, ex.: {pagina})")
    print(f"{len(ruins)} alvo(s) interno(s) quebrado(s)")
    return 1 if ruins else 0


if __name__ == "__main__":
    sys.exit(main())
