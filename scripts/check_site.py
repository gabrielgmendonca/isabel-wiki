#!/usr/bin/env python3
"""Confere o site já construído, antes de publicar: links, metadados e tempo de build.

O lint vê o markdown; daqui para a frente quem escreve os links é o Quartz (slug,
pasta com index, assuntos, breadcrumbs). Este é o último ponto em que um 404 ainda
não chegou ao leitor.

    python3 scripts/check_site.py /tmp/quartz/public
    python3 scripts/check_site.py /tmp/quartz/public --segundos 95

Também confere o que buscadores e assistentes de IA leem: endereço canônico e dados
estruturados em cada página, `noindex` só nas listas por assunto, `robots.txt` e `llms.txt`.

Link interno quebrado ou metadado errado sai com código 1. Tempo acima de `LIMITE` × a referência de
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
SITE = "https://isabel.wiki.br"
_HREF_RE = re.compile(r'<a\b[^>]*?\bhref="([^"]+)"')
_CANONICO_RE = re.compile(r'<link rel="canonical" href="([^"]+)"')
_NOINDEX_RE = re.compile(r'<meta name="robots" content="[^"]*\bnoindex\b')
_JSONLD_RE = re.compile(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', re.DOTALL)
_LLMS_RE = re.compile(r"\]\((https?://[^)\s]+)\)")


def links_quebrados(public: Path) -> Counter[tuple[str, str]]:
    """(alvo, página de exemplo) → ocorrências. Alvo é relativo a `public`."""
    arquivos = {p.relative_to(public).as_posix() for p in public.rglob("*") if p.is_file()}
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
                alvo = Path(caminho.lstrip("/"))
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


def _existe(url: str, site: str, arquivos: set[str]) -> bool:
    nome = unquote(url.removeprefix(site)).strip("/")
    return bool({nome, f"{nome}.html", f"{nome}/index.html".lstrip("/")} & arquivos)


def erros_descoberta(public: Path, site: str = SITE) -> list[str]:
    """O que impediria um buscador ou assistente de achar e identificar as páginas."""
    arquivos = {p.relative_to(public).as_posix() for p in public.rglob("*") if p.is_file()}
    erros: list[str] = []
    vistos: dict[str, str] = {}
    for html in sorted(public.rglob("*.html")):
        nome = html.relative_to(public).as_posix()
        if nome == "404.html" or nome.startswith("static/"):
            continue
        texto = html.read_text(encoding="utf-8")
        if 'http-equiv="refresh"' in texto:  # endereço antigo que só redireciona
            continue
        if bool(_NOINDEX_RE.search(texto)) != nome.startswith("tags/"):
            erros.append(f"{nome}: noindex " + ("ausente" if nome.startswith("tags/") else "indevido"))
        canonicos = _CANONICO_RE.findall(texto)
        if len(canonicos) != 1 or not canonicos[0].startswith(site + "/"):
            erros.append(f"{nome}: endereço canônico ausente ou errado {canonicos}")
        elif not _existe(canonicos[0], site, arquivos):
            erros.append(f"{nome}: endereço canônico não existe: {canonicos[0]}")
        elif outro := vistos.get(canonicos[0]):
            erros.append(f"{nome}: mesmo endereço canônico de {outro}")
        else:
            vistos[canonicos[0]] = nome
        try:
            (dados,) = [json.loads(d) for d in _JSONLD_RE.findall(texto)]
            if not dados.get("@type") or dados.get("url") != canonicos[0]:
                erros.append(f"{nome}: dados estruturados não batem com a página")
        except (ValueError, IndexError):
            erros.append(f"{nome}: dados estruturados ausentes ou inválidos")
    robots = public / "robots.txt"
    if not robots.is_file() or f"Sitemap: {site}/sitemap.xml" not in robots.read_text(encoding="utf-8"):
        erros.append("robots.txt ausente ou sem o sitemap")
    llms = public / "llms.txt"
    if not llms.is_file():
        erros.append("llms.txt ausente")
    else:
        for url in _LLMS_RE.findall(llms.read_text(encoding="utf-8")):
            if url.startswith(site) and not _existe(url, site, arquivos):
                erros.append(f"llms.txt: página não existe: {url}")
    return erros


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
    erros = erros_descoberta(a.public)
    for e in erros[:40]:
        print(f"::error::{e}")
    print(f"{len(erros)} problema(s) de metadados")
    return 1 if ruins or erros else 0


if __name__ == "__main__":
    sys.exit(main())
