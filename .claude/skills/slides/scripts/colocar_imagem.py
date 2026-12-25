#!/usr/bin/env python3
"""Leva ao deck a imagem que o palestrante escolheu no dossiê do `/palestra`.

    # 1. ver momentos e candidatos (grátis, não baixa nada)
    uv run python .claude/skills/slides/scripts/colocar_imagem.py <dados.json>
    # 2. baixar o escolhido: momento 1, candidato 2
    uv run python .claude/skills/slides/scripts/colocar_imagem.py <dados.json> --deck slides/<slug> --pegar 1.2

Baixa para `assets/`, reduz até caber em ~500 KB (`sips`, macOS), registra em `creditos.json` e
imprime as duas linhas Marp a colar no slide. Não edita o `deck.md`: em que slide a
imagem entra é escolha de quem fala. Recusa candidato sem licença livre.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import unicodedata
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

# A Wikimedia recusa cliente sem User-Agent; genérico, sem dados de quem usa.
UA = "isabel-slides/1.0 (offline slide deck builder)"
LIVRE = re.compile(r"dom[íi]nio p[úu]blico|public domain|\bPD\b|\bCC0\b|\bCC[ -]BY(?:-SA)?\b(?!-N)", re.IGNORECASE)
RESTRITA = re.compile(r"\bN[CD]\b|n[ãa]o confirmad|a confirmar|incert|⚠", re.IGNORECASE)
EXT = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}


def momentos(dados: dict) -> list[dict]:
    return (dados.get("detalhe") or dados).get("iconografia") or []


def licenca_livre(c: dict) -> bool:
    lic = c.get("licenca", "")
    return bool(LIVRE.search(lic)) and not RESTRITA.search(lic)


def slug(texto: str) -> str:
    s = unicodedata.normalize("NFD", texto.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:48].rstrip("-")


def baixar(url: str, destino: Path) -> Path:
    if urlsplit(url).scheme != "https":
        raise SystemExit(f"erro: só https ({url})")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
        ext = EXT.get(r.headers.get_content_type())
        if not ext:
            raise SystemExit(f"erro: {url} não é imagem ({r.headers.get_content_type()}); abra a fonte e pegue a URL do arquivo")
        arq = destino.with_suffix(ext)
        arq.write_bytes(r.read())
    if sys.platform == "darwin":
        # Recomprime só o JPEG: em PNG/WebP o `formatOptions` não reduz e pode falhar.
        jpg = ["-s", "formatOptions", "70"] if ext == ".jpg" else []
        for lado in ("1800", "1400", "1100"):  # gravura detalhada só cabe em 500 KB menor
            subprocess.run(["sips", "-Z", lado, *jpg, str(arq)], check=True, capture_output=True)
            if arq.stat().st_size <= 500 * 1024:
                break
    return arq


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dados", type=Path)
    ap.add_argument("--deck", type=Path, help="pasta do deck (slides/<slug>)")
    ap.add_argument("--pegar", metavar="M.C", help="momento.candidato, como na listagem")
    a = ap.parse_args()
    lista = momentos(json.loads(a.dados.read_text(encoding="utf-8")))
    if not lista:
        raise SystemExit("dossiê sem iconografia: rode o /palestra com --imagens")

    if not a.pegar:
        for i, m in enumerate(lista, 1):
            print(f"\n{i}. {m.get('momento', '')[:140]}")
            for j, c in enumerate(m.get("candidatos") or [], 1):
                trava = "" if licenca_livre(c) else "  [licença não livre: não baixa]"
                trava = trava or ("" if c.get("imagem_url") else "  [sem URL do arquivo]")
                print(f"   {i}.{j} {c['titulo']}, {c.get('autor', '?')}{trava}\n       {c['fonte_url']}")
        return 0

    if not a.deck or not (a.deck / "deck.md").exists():
        raise SystemExit("erro: --deck precisa apontar para uma pasta com deck.md")
    try:
        i, j = (int(x) for x in a.pegar.split("."))
        if min(i, j) < 1:
            raise IndexError
        m = lista[i - 1]
        c = m["candidatos"][j - 1]
    except (ValueError, IndexError, KeyError):
        raise SystemExit(f"erro: {a.pegar} não existe; rode sem --pegar para listar") from None
    if not licenca_livre(c):
        raise SystemExit(f"erro: licença não livre ou não confirmada: {c.get('licenca')}")
    if not c.get("imagem_url"):
        raise SystemExit(f"erro: sem URL do arquivo; baixe à mão de {c['fonte_url']}")

    assets = a.deck / "assets"
    assets.mkdir(exist_ok=True)
    arq = baixar(c["imagem_url"], assets / slug(f"{c.get('autor', '').split()[-1] if c.get('autor') else ''} {c['titulo']}"))
    manifesto = assets / "creditos.json"
    cred = json.loads(manifesto.read_text(encoding="utf-8")) if manifesto.exists() else {
        "deck": a.deck.name, "politica": "Ver .claude/regras/convencoes-imagens.md.", "imagens": []}
    atrib = c.get("atribuicao") or f"{c.get('autor', '')}, {c['titulo']} · {c['licenca']}"
    cred["imagens"] = [x for x in cred["imagens"] if x["arquivo"] != arq.name] + [{
        "arquivo": arq.name, "uso": m.get("momento", "")[:120], "titulo": c["titulo"], "autor": c.get("autor", ""),
        "ano": c.get("ano", ""), "licenca": c["licenca"], "fonte_url": c["fonte_url"], "atribuicao": atrib}]
    manifesto.write_text(json.dumps(cred, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    kb = arq.stat().st_size // 1024
    print(f"{arq} ({kb} KB{'; ainda acima de 500' if kb > 500 else ''})\n\nCole no slide:\n")
    print(f"![bg right:45%](assets/{arq.name})\n<!-- _footer: '{atrib.replace(chr(39), '’')}' -->")
    return 0


if __name__ == "__main__":
    sys.exit(main())
