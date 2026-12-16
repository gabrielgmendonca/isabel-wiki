#!/usr/bin/env python3
"""PostToolUse hook (Bash): depois de um build de slides, reabre o PPTX no PowerPoint.

Dispara quando o comando Bash rodou `.claude/skills/slides/scripts/build_deck.py <deck.md>`.
Fecha a apresentação `<deck>/build/deck.pptx` no PowerPoint (sem salvar), se estiver
aberta, e abre a versão recém-gerada. Sem efeito quando:

- o comando não é um build de deck, ou `--formats` não inclui pptx;
- o PPTX não foi regravado nos últimos 10 minutos (build falhou);
- o Microsoft PowerPoint não está instalado (outra máquina, CI).

Nunca bloqueia: qualquer erro é engolido e o hook sai 0.
"""

import json
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

POWERPOINT = Path("/Applications/Microsoft PowerPoint.app")
JANELA_S = 600


def deck_do_comando(cmd: str) -> tuple[str, bool] | None:
    """Devolve (deck.md, inclui_pptx) do primeiro build_deck.py no comando."""
    for trecho in re.split(r"&&|\|\||;|\|", cmd):
        if "build_deck.py" not in trecho:
            continue
        try:
            args = shlex.split(trecho)
        except ValueError:
            continue
        idx = next((i for i, a in enumerate(args) if a.endswith("build_deck.py")), None)
        if idx is None:
            continue
        resto = args[idx + 1 :]
        deck = next((a for a in resto if a.endswith(".md")), None)
        if not deck:
            continue
        formatos = None
        for i, a in enumerate(resto):
            if a == "--formats" and i + 1 < len(resto):
                formatos = resto[i + 1]
            elif a.startswith("--formats="):
                formatos = a.split("=", 1)[1]
        return deck, formatos is None or "pptx" in formatos
    return None


def main() -> None:
    dados = json.load(sys.stdin)
    if dados.get("tool_name") != "Bash":
        return
    achado = deck_do_comando(dados.get("tool_input", {}).get("command", ""))
    if not achado or not achado[1] or not POWERPOINT.exists():
        return
    deck = Path(achado[0])
    if not deck.is_absolute():
        deck = Path(dados.get("cwd") or ".") / deck
    pptx = (deck.parent / "build" / "deck.pptx").resolve()
    if not pptx.exists() or time.time() - pptx.stat().st_mtime > JANELA_S:
        return

    caminho = str(pptx).replace("\\", "\\\\").replace('"', '\\"')
    fechar = f'''
if application "Microsoft PowerPoint" is running then
  tell application "Microsoft PowerPoint"
    repeat with p in (get presentations)
      try
        if (full name of p) is "{caminho}" then close p saving no
      end try
    end repeat
  end tell
end if
'''
    subprocess.run(["osascript", "-e", fechar], capture_output=True, timeout=20)
    subprocess.run(["open", "-a", str(POWERPOINT), str(pptx)], capture_output=True, timeout=20)
    print(json.dumps({"systemMessage": f"PowerPoint: reaberto {pptx.parent.parent.name}/build/deck.pptx"}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
