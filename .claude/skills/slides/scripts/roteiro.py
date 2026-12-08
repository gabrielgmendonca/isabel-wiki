#!/usr/bin/env python3
"""Roteiro impresso do deck: o mapa dos slides + o que só está nas notas.

Plano B analógico para quando não há modo apresentador. Não reproduz os
slides: serve para consultar datas, números e referências faladas, não para
ler. Pensado para impressão em escala de cinza.

- Página 1, "cola": as partes com caixinha ☐ e minuto-alvo, os alertas
  (ATENÇÃO / Cuidado:) e o que pode ser pulado se a palestra atrasar.
- Depois, o roteiro: uma linha por slide, só as notas abaixo. Pergunta e
  resposta do LE viram uma linha; slides seguidos sem nota viram um intervalo.
- Linhas opcionais ("se houver tempo"…) ganham ◇.

Minuto-alvo: estimado pelo peso de cada slide (1 + tamanho das notas) dentro
da duração do deck (`N min` no comentário de metadados, ou `--duracao`).
Para fixar à mão, pôr `tempo: 14` num comentário do slide de seção.

Saída em `<deck>/build/<stem>-roteiro.html` e, se houver Chrome/Chromium,
`<stem>-roteiro.pdf`.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

# --- Tabelas editáveis: acrescentar aqui, não em `if`s espalhados. ---------

# Comentários que o Marp trata como diretiva (não viram nota).
DIRETIVAS = {
    "class", "footer", "header", "paginate", "backgroundColor", "backgroundImage",
    "backgroundPosition", "backgroundRepeat", "backgroundSize", "color", "theme",
    "size", "math", "style", "headingDivider", "lang", "transition",
}
# Comentários que são metadado do deck, não fala.
METADADOS = ("slides:", "skill:", "deck projetado", "Apresentações:", "tempo:")
# Linhas de nota que são bastidor (proveniência de imagem), não fala.
BASTIDOR = ("Imagem:", "Imagens:")
# Início de linha que marca alerta (negrito no roteiro, listado na cola).
ALERTAS = ("ATENÇÃO", "Cuidado:")
# Expressões que marcam fala opcional (◇), em qualquer ponto da linha.
OPCIONAIS = ("se houver tempo", "só se alguém perguntar", "opcional", "se couber")
# Abreviação de obra nos títulos do roteiro.
ABREVIA = {"O Livro dos Espíritos, ": "LE "}
# Duração assumida quando o deck não declara `N min` nem há --duracao.
DURACAO_PADRAO = 45
# Peso de tempo: cada slide vale 1 + (caracteres de nota / NOTA_POR_SLIDE).
NOTA_POR_SLIDE = 600

# ---------------------------------------------------------------------------

COMENTARIO = re.compile(r"<!--(.*?)-->", re.DOTALL)
SEPARADOR = re.compile(r"^---\s*$", re.MULTILINE)
DIRETIVA = re.compile(r"^\s*_?([A-Za-z]+)\s*:")
HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
TEMPO = re.compile(r"^\s*tempo:\s*(\d+)", re.MULTILINE)
DURACAO = re.compile(r"(\d+)\s*min\b")


@dataclass
class Slide:
    numero: int
    titulo: str
    secao: bool = False
    notas: list[str] = field(default_factory=list)
    tempo_fixo: int | None = None


@dataclass
class Item:
    """Uma linha do roteiro: um slide, um par P/R do LE ou um intervalo."""
    inicio: int
    fim: int
    titulo: str
    secao: bool = False
    notas: list[str] = field(default_factory=list)
    minuto: int | None = None

    @property
    def rotulo(self) -> str:
        return str(self.inicio) if self.inicio == self.fim else f"{self.inicio}–{self.fim}"


# --- Parse ------------------------------------------------------------------

def _sem_front_matter(texto: str) -> str:
    if texto.startswith("---"):
        partes = SEPARADOR.split(texto, maxsplit=2)
        if len(partes) == 3:
            return partes[2]
    return texto


def _eh_nota(comentario: str) -> bool:
    c = comentario.strip()
    if not c or c.startswith(METADADOS):
        return False
    linhas = [l for l in c.splitlines() if l.strip()]
    return not all((m := DIRETIVA.match(l)) and m.group(1) in DIRETIVAS for l in linhas)


def _limpa(t: str) -> str:
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)  # imagens
    t = t.replace("**", "").replace("*", "")
    return t.lstrip("> ").strip()


def _titulo(corpo: str) -> tuple[str, bool]:
    secao = bool(re.search(r"_class:\s*section", corpo))
    headings = [m.group(2) for l in corpo.splitlines() if (m := HEADING.match(l))]
    if secao and len(headings) >= 2:
        return f"{_limpa(headings[0])} — {_limpa(headings[1])}", True
    if headings:
        return _limpa(headings[0]), secao
    # Slide de citação sem heading: a atribuição em negrito identifica.
    for l in corpo.splitlines():
        if l.strip().startswith("**"):
            return _limpa(l), secao
    for l in corpo.splitlines():
        if (t := _limpa(l)) and not t.startswith("<!--"):
            return t[:90], secao
    return "(sem título)", secao


def parse_deck(texto: str) -> list[Slide]:
    slides = []
    for i, bruto in enumerate(SEPARADOR.split(_sem_front_matter(texto)), start=1):
        notas = [c.strip() for c in COMENTARIO.findall(bruto) if _eh_nota(c)]
        corpo = COMENTARIO.sub(lambda m: m.group(0) if "_class" in m.group(1) else "", bruto)
        titulo, secao = _titulo(corpo)
        fixo = TEMPO.search("\n".join(COMENTARIO.findall(bruto)))
        slides.append(Slide(i, titulo, secao, notas, int(fixo.group(1)) if fixo else None))
    return slides


def duracao_do_deck(texto: str) -> int | None:
    """Minutos declarados num comentário de metadados ("...; 60 min")."""
    for c in COMENTARIO.findall(texto):
        if c.strip().startswith(METADADOS) and (m := DURACAO.search(c)):
            return int(m.group(1))
    return None


# --- Agrupamento e tempo ----------------------------------------------------

def _abrevia(t: str) -> str:
    for longo, curto in ABREVIA.items():
        t = t.replace(longo, curto)
    return t


def minutos(slides: list[Slide], duracao: int | None) -> dict[int, int]:
    """Minuto estimado de início de cada slide; `tempo:` fixa a seção."""
    if not duracao:
        return {}
    pesos = [1 + sum(len(n) for n in s.notas) / NOTA_POR_SLIDE for s in slides]
    total, acum, out = sum(pesos), 0.0, {}
    for s, p in zip(slides, pesos):
        out[s.numero] = s.tempo_fixo if s.tempo_fixo is not None else round(duracao * acum / total)
        acum += p
    return out


def agrupa(slides: list[Slide], duracao: int | None = None) -> list[Item]:
    mins = minutos(slides, duracao)
    itens: list[Item] = []
    for s in slides:
        titulo = _abrevia(s.titulo)
        ant = itens[-1] if itens else None
        # Par pergunta/resposta do LE: dois slides seguidos com o mesmo título.
        if ant and not s.secao and not ant.secao and ant.fim == s.numero - 1 \
                and ant.inicio == ant.fim and not ant.notas and ant.titulo == titulo:
            ant.fim, ant.notas = s.numero, s.notas
            continue
        itens.append(Item(s.numero, s.numero, titulo, s.secao, list(s.notas), mins.get(s.numero)))
    # Itens seguidos sem nota viram um intervalo.
    out: list[Item] = []
    for it in itens:
        ant = out[-1] if out else None
        if ant and not it.secao and not ant.secao and not it.notas and not ant.notas:
            ant.fim = it.fim
            ant.titulo = f"{ant.titulo} · {it.titulo}"
            continue
        out.append(it)
    return out


# --- Render -----------------------------------------------------------------

def _opcional(linha: str) -> bool:
    baixa = linha.lower()
    return any(o in baixa for o in OPCIONAIS)


def _alerta(linha: str) -> bool:
    return linha.lstrip("- ").startswith(ALERTAS)


def _hhmm(m: int | None) -> str:
    return "" if m is None else f"{m // 60}:{m % 60:02d}"


def _linhas(notas: list[str]):
    for linha in "\n".join(notas).splitlines():
        linha = linha.strip()
        if linha and not linha.startswith(BASTIDOR):
            yield linha


def _notas_html(notas: list[str]) -> str:
    out, lista = [], []

    def fecha():
        if lista:
            out.append("<ul>" + "".join(lista) + "</ul>")
            lista.clear()

    for linha in _linhas(notas):
        item = linha.startswith("- ")
        texto = linha[2:] if item else linha
        esc = html.escape(texto)
        for a in ALERTAS:
            esc = re.sub(rf"^({re.escape(a)})", r"<b>\1</b>", esc)
        if _opcional(texto):
            esc = f'<span class="op">◇</span> {esc}'
        if item:
            lista.append(f"<li>{esc}</li>")
        else:
            fecha()
            out.append(f"<p>{esc}</p>")
    fecha()
    return "".join(out)


def _cola(itens: list[Item]) -> str:
    partes, alertas, opcionais = [], [], []
    if itens and not itens[0].secao:
        partes.append(f'<li><span class="box">☐</span><span class="t">{_hhmm(itens[0].minuto)}</span>Abertura</li>')
    for it in itens:
        if it.secao:
            partes.append(f'<li><span class="box">☐</span><span class="t">{_hhmm(it.minuto)}</span>{html.escape(it.titulo)}</li>')
        for linha in _linhas(it.notas):
            texto = linha.lstrip("- ")
            if _alerta(linha):
                alertas.append(f"<li><b>{it.rotulo}</b> {html.escape(texto)}</li>")
            elif _opcional(texto):
                opcionais.append(f"<li><b>{it.rotulo}</b> {html.escape(texto)}</li>")
    blocos = [f'<h3>Partes</h3><ul class="partes">{"".join(partes)}</ul>']
    if alertas:
        blocos.append(f'<h3>Cuidados</h3><ul class="cola">{"".join(alertas)}</ul>')
    if opcionais:
        blocos.append(f'<h3>Se atrasar, pular ◇</h3><ul class="cola">{"".join(opcionais)}</ul>')
    return '<section class="pag1">' + "".join(blocos) + "</section>"


def render_html(itens: list[Item], titulo: str, subtitulo: str) -> str:
    corpo = []
    for it in itens:
        t = html.escape(it.titulo)
        if it.secao:
            corpo.append(f'<h2><span class="box">☐</span><span class="n">{it.rotulo}</span>'
                         f'<span class="tt">{t}</span><span class="min">{_hhmm(it.minuto)}</span></h2>')
        else:
            classe = "s" if it.notas else "s vazio"
            corpo.append(f'<div class="{classe}"><span class="n">{it.rotulo}</span><span class="tt">{t}</span></div>')
        if it.notas:
            corpo.append(f'<div class="notas">{_notas_html(it.notas)}</div>')
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>{html.escape(titulo)} — roteiro</title>
<style>
@page {{ size: A4; margin: 14mm 16mm; }}
body {{ font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 11pt; color: #000; line-height: 1.35; }}
h1 {{ font-size: 17pt; margin: 0; }}
.sub {{ margin: 1mm 0 5mm; }}
h3 {{ font-size: 12pt; text-transform: uppercase; letter-spacing: 0.03em; border-bottom: 1pt solid #000; margin: 6mm 0 2mm; }}
.pag1 {{ break-after: page; }}
ul.partes {{ list-style: none; padding: 0; font-size: 13pt; line-height: 1.8; }}
.box {{ font-size: 16pt; line-height: 1; margin-right: 2mm; }}
ul.partes .t {{ display: inline-block; min-width: 13mm; font-weight: bold; }}
ul.cola {{ padding-left: 5mm; }} ul.cola li {{ margin-bottom: 1.5mm; }}
h2 {{ display: flex; align-items: baseline; font-size: 12pt; text-transform: uppercase; letter-spacing: 0.03em; border-top: 2pt solid #000; padding-top: 1.5mm; margin: 6mm 0 2mm; break-after: avoid; }}
h2 .min {{ margin-left: auto; padding-left: 4mm; }}
.n {{ flex: none; width: 15mm; font-weight: bold; }}
h2 .n {{ width: 13mm; }}
.tt {{ flex: 1; }}
.s {{ display: flex; font-weight: bold; margin-top: 2.5mm; break-after: avoid; }}
.s.vazio {{ font-weight: normal; margin-top: 1mm; }}
.notas {{ margin: 0.5mm 0 0 15mm; }}
.notas p, .notas li {{ break-inside: avoid; }}
.notas p {{ margin: 0 0 1mm; }}
.notas ul {{ margin: 0 0 1mm; padding-left: 5mm; }}
.op {{ font-weight: bold; }}
</style></head><body>
<h1>{html.escape(titulo)} — roteiro</h1>
<div class="sub">{html.escape(subtitulo)}</div>
{_cola(itens)}
{''.join(corpo)}
</body></html>
"""


# --- Build ------------------------------------------------------------------

def _chrome() -> str | None:
    candidatos = [
        os.environ.get("CHROME_PATH"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("chromium"), shutil.which("google-chrome"), shutil.which("chrome"),
    ]
    return next((c for c in candidatos if c and Path(c).exists()), None)


def _front_matter(texto: str, chave: str) -> str:
    m = re.search(rf"^{chave}:\s*'?(.*?)'?\s*$", texto, re.MULTILINE)
    return m.group(1) if m else ""


def build_roteiro(deck: Path, out_dir: Path, duracao: int | None = None) -> dict:
    texto = deck.read_text(encoding="utf-8")
    slides = parse_deck(texto)
    duracao = duracao or duracao_do_deck(texto) or DURACAO_PADRAO
    itens = agrupa(slides, duracao)
    titulo = _front_matter(texto, "header") or deck.parent.name
    rodape = _front_matter(texto, "footer")
    partes = [rodape, f"{len(slides)} slides"] + ([f"{duracao} min"] if duracao else [])
    sub = " · ".join(p for p in partes if p)

    out_dir.mkdir(parents=True, exist_ok=True)
    html_path = out_dir / f"{deck.stem}-roteiro.html"
    html_path.write_text(render_html(itens, titulo, sub), encoding="utf-8")
    res = {"html": str(html_path), "pdf": None, "ok": True, "message": ""}

    chrome = _chrome()
    if not chrome:
        res["message"] = "Chrome não encontrado (defina CHROME_PATH); só o HTML foi gerado"
        return res
    pdf_path = out_dir / f"{deck.stem}-roteiro.pdf"
    pdf_path.unlink(missing_ok=True)  # não confundir PDF velho com sucesso
    proc = subprocess.run(
        [chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer",
         f"--print-to-pdf={pdf_path.resolve()}", html_path.resolve().as_uri()],
        capture_output=True, text=True, stdin=subprocess.DEVNULL,
    )
    if pdf_path.exists():
        res["pdf"] = str(pdf_path)
    else:
        res["ok"] = False
        res["message"] = (proc.stderr or proc.stdout).strip()[-500:]
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck", type=Path, help="Caminho para deck.md")
    ap.add_argument("--duracao", type=int, help="Minutos da palestra (senão, lê 'N min' do deck)")
    args = ap.parse_args()
    if not args.deck.exists():
        print(json.dumps({"error": f"deck not found: {args.deck}"}))
        return 1
    res = build_roteiro(args.deck, args.deck.parent / "build", args.duracao)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
