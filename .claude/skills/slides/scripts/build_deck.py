#!/usr/bin/env python3
"""Build de deck Marp em PPTX e PDF via npx @marp-team/marp-cli, mais o roteiro.

Requer Node disponível no PATH. Não instala nada globalmente — usa `npx -y`.
O formato `roteiro` (ver roteiro.py) não usa o Marp: lê as notas do deck.md.

Junto do PPTX fiel (slides como imagem, para projetar), gera `<deck>-editavel.pptx`
com texto editável via `--pptx-editable` (experimental; exige LibreOffice/`soffice`).
A fonte de verdade continua sendo o deck.md: edição feita no PowerPoint não volta.
"""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from roteiro import build_roteiro

THEME = Path("slides/themes/isabel.css")


def run_marp(deck: Path, out: Path, fmt: str, editable: bool = False) -> tuple[int, str]:
    cmd = [
        "npx", "-y", "@marp-team/marp-cli@latest",
        str(deck),
        f"--{fmt}",
        "--allow-local-files",
        "-o", str(out),
    ]
    if editable:
        cmd.append("--pptx-editable")
    if THEME.exists():
        cmd.extend(["--theme", str(THEME)])
    # stdin fechado: sem TTY, o marp-cli espera markdown pelo stdin e trava.
    proc = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return proc.returncode, (proc.stderr or proc.stdout).strip()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("deck", type=Path, help="Caminho para deck.md")
    ap.add_argument("--formats", nargs="+", default=["pptx", "pdf", "roteiro"],
                    choices=["pptx", "pdf", "html", "roteiro"])
    ap.add_argument("--no-editable", action="store_true", help="Não gerar o PPTX editável")
    args = ap.parse_args()

    if not args.deck.exists():
        print(json.dumps({"error": f"deck not found: {args.deck}"}))
        return 1
    if shutil.which("npx") is None:
        print(json.dumps({"error": "npx not found in PATH; install Node.js to build slides"}))
        return 1

    build_dir = args.deck.parent / "build"
    build_dir.mkdir(parents=True, exist_ok=True)

    results = {}
    failed = False
    for fmt in args.formats:
        if fmt == "roteiro":
            res = build_roteiro(args.deck, build_dir)
            results[fmt] = res
            failed = failed or not res["ok"]
            continue
        out = build_dir / f"{args.deck.stem}.{fmt}"
        code, msg = run_marp(args.deck, out, fmt)
        results[fmt] = {"path": str(out), "ok": code == 0, "message": msg}
        if code != 0:
            failed = True

    if "pptx" in args.formats and not args.no_editable:
        out = build_dir / f"{args.deck.stem}-editavel.pptx"
        if shutil.which("soffice") is None:
            results["pptx-editavel"] = {"path": None, "ok": False, "skipped": True,
                                        "message": "soffice (LibreOffice) não encontrado; PPTX editável pulado"}
        else:
            code, msg = run_marp(args.deck, out, "pptx", editable=True)
            # experimental: falha aqui não derruba o build principal
            results["pptx-editavel"] = {"path": str(out), "ok": code == 0, "message": msg}

    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
