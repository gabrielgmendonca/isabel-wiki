#!/usr/bin/env python3
"""Posts do Instagram: confere o texto e monta as imagens de um lote.

Um lote é uma pasta em `instagram/` com `posts.json`. A conferência vem antes e barra:
aspa que não está na passagem citada, aspa dentro de explicação nossa (o leitor precisa saber quem fala), página fora de `wiki/instagram.md` (o link da bio), página em rascunho ou inexistente, texto que não
cabe no quadro, legenda acima do limite e sem o aviso de IA, e página já usada em outro lote.

    uv run python scripts/gerar_posts.py instagram/2027-01-piloto-1 --checar
    uv run python scripts/gerar_posts.py instagram/2027-01-piloto-1

Saída, ao lado do JSON: `<id>/1.jpg`…, `<id>/legenda.txt` (legenda e texto alternativo de
cada imagem) e `previa.html`, para aprovar o lote inteiro de uma vez. Usa o Chrome
instalado (`CHROME_PATH` se não houver); JPEG porque é o que a API do Instagram aceita.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from cite import literal_text  # noqa: E402
from prepare_reader import fm_value, split_frontmatter  # noqa: E402

# o Chrome comum antes do CHROME_PATH: o "for Testing" do puppeteer trava ao fotografar no macOS
_CHROME_MAC = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CHROME = _CHROME_MAC if Path(_CHROME_MAC).exists() else os.environ.get("CHROME_PATH", "google-chrome")
AVISO = "Post feito com ajuda de IA e revisão humana"
MAX = {"capa": 60, "chamada": 70, "citacao": 260, "texto": 260, "titulo": 45, "credito": 110, "convite": 60}
MAX_LEGENDA = 2200  # limite do Instagram
LARGURA, ALTURA = 1080, 1350
LINKS_DA_BIO = "wiki/instagram"
LIVRO_RE = re.compile(r"(O Livro dos Espíritos|O Livro dos Médiuns|O Evangelho segundo o Espiritismo|O Céu e o Inferno|A Gênese|Obras Póstumas|Palavras de Vida Eterna)")


def normal(s: str) -> str:
    s = re.sub(r"[*\\]", "", s).translate(str.maketrans("“”‘’–—", "\"\"''--"))
    return re.sub(r"\s+", " ", s).strip()


def rico(s: str) -> str:
    """Texto do quadro em HTML, com título de livro em itálico."""
    return LIVRO_RE.sub(r"<i>\1</i>", html.escape(s, quote=False))


def quebras(s: str) -> str:
    """Título em HTML; `\\n` no JSON fixa a quebra de linha."""
    return html.escape(s, quote=False).replace("\n", "<br>")


def aspa_confere(trecho: str, fonte: str) -> bool:
    """Cada pedaço entre `[...]` está na fonte, na ordem. Aspa dentro de aspa vira simples: não é diferença."""
    def sem_tipo(s: str) -> str:
        return normal(s).replace('"', "'")

    alvo, pos = sem_tipo(fonte), 0
    for parte in filter(None, (sem_tipo(p) for p in trecho.split("[...]"))):
        i = alvo.find(parte, pos)
        if i < 0:
            return False
        pos = i + len(parte)
    return True


def texto_fonte(livro: str, ref: str, raiz: Path = ROOT) -> str | None:
    """Pentateuco pelo `cite.py`; livro de `raw/` (caminho .md) pelo capítulo `## N`, sem os números de frase."""
    if not livro.endswith(".md"):
        return literal_text(livro, ref)
    arquivo = raiz / livro
    if not arquivo.is_file():
        return None
    m = re.search(rf"^## {re.escape(ref)}[ \t]*\n(.*?)(?=^## |\Z)", arquivo.read_text(encoding="utf-8"), re.M | re.S)
    return re.sub(r"(?:(?<=\s)|^)\d+ (?=\S)", "", m[1]) if m else None


def erros_do_post(post: dict, usadas: dict[str, str], raiz: Path = ROOT) -> list[str]:
    erros = []
    pagina = raiz / f"{post['pagina']}.md"
    if not pagina.is_file():
        erros.append(f"página não existe: {post['pagina']}")
    elif fm_value(split_frontmatter(pagina.read_text(encoding="utf-8"))[0], "status") != "ativo":
        erros.append(f"página não está ativa: {post['pagina']}")
    bio = raiz / f"{LINKS_DA_BIO}.md"
    if not bio.is_file() or f"[[{post['pagina']}|" not in bio.read_text(encoding="utf-8"):
        erros.append(f"falta o link em {LINKS_DA_BIO}.md: {post['pagina']}")
    if post["pagina"] in usadas:
        erros.append(f"página já usada em {usadas[post['pagina']]}")
    for quadro in [post, *post["quadros"]]:
        for campo, limite in MAX.items():
            if len(quadro.get(campo, "")) > limite:
                erros.append(f"{campo} com mais de {limite} caracteres: {quadro[campo][:40]}…")
    for q in post["quadros"]:
        # um quadro é citação ou explicação nossa, nunca os dois: misturadas, o leitor não sabe quem fala
        trechos = [q["citacao"]] if "citacao" in q else []
        if re.search(r"[“”\"]", q.get("texto", "")):
            erros.append(f"explicação com aspa (usar um quadro de citação): {q['titulo']}")
        if not q.get("credito"):
            erros.append(f"quadro sem fonte: {q['titulo']}")
        if trechos and not q.get("fonte"):
            erros.append(f"aspa sem passagem para conferir: {q['titulo']}")
            continue
        for t in trechos:
            fonte = texto_fonte(*q["fonte"], raiz)
            if fonte is None or not aspa_confere(t, fonte):
                erros.append(f"aspa não confere com {' '.join(q['fonte'])}: {t[:60]}…")
    if len(post["legenda"]) > MAX_LEGENDA:
        erros.append("legenda acima do limite")
    if AVISO not in post["legenda"]:
        erros.append("legenda sem o aviso de IA")
    return erros


def paginas_usadas(lote: Path) -> dict[str, str]:
    usadas = {}
    for outro in lote.resolve().parent.glob("*/posts.json"):
        if outro.parent != lote.resolve():
            for p in json.loads(outro.read_text(encoding="utf-8"))["posts"]:
                usadas[p["pagina"]] = outro.parent.name
    return usadas


CSS = """
*{box-sizing:border-box;margin:0}
.quadro{width:1080px;height:1350px;background:#fcfcf9;color:#20261f;font-family:'EB Garamond',serif;
 display:flex;flex-direction:column;padding:92px 96px 72px;border-top:18px solid #28583a}
main{flex:1;display:flex;flex-direction:column;justify-content:center;gap:52px}
footer{display:flex;justify-content:space-between;align-items:center;font:600 32px 'Source Sans 3',sans-serif;color:#28583a}
footer span:last-child{color:#5b6659;font-weight:400}
.logo svg{height:112px;display:block}
h1{font-size:132px;line-height:1.04;font-weight:600;color:#28583a;text-wrap:balance}
h2{font-size:58px;line-height:1.15;font-weight:600;color:#28583a;text-wrap:balance}
p{font-size:66px;line-height:1.3;text-wrap:pretty}
.longo p{font-size:58px}
.chamada{font-size:50px;color:#2f362e}
blockquote{border-left:10px solid #c9899b;padding-left:44px}
.nosso p{font-family:'Source Sans 3',sans-serif;font-size:54px;line-height:1.38}
.credito{font-size:40px;line-height:1.35;text-wrap:balance;color:#7d2f48}
.fim{background:#28583a;color:#fcfcf9;border-color:#28583a}
.fim main{align-items:center;text-align:center;gap:44px}
.fim .marca svg{width:380px;height:380px;display:block}
.fim h1{font-size:92px;color:#fcfcf9}
.fim p{font-size:50px}
.fim .site{font:600 56px 'Source Sans 3',sans-serif;color:#9ccfa6}
.fim footer,.fim footer span:last-child{color:#d5e6d8;font-weight:400}
"""
FONTES = "https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,600;1,400&family=Source+Sans+3:wght@400;600&display=swap"


def quadros_html(post: dict) -> list[tuple[str, str]]:
    """(<section>, texto alternativo) de cada imagem do carrossel."""
    e = html.escape
    logo = re.sub(r"<rect [^>]*/>", "", (ROOT / "logo-isabel.svg").read_text(encoding="utf-8"), count=1)
    marca = (ROOT / "static/marca-isabel.svg").read_text(encoding="utf-8")
    total = len(post["quadros"]) + 2
    corpos = [("capa", f'<div class="logo">{logo}</div><main><h1>{quebras(post["capa"])}</h1><p class="chamada">{rico(post["chamada"])}</p></main>',
               f"{normal(post['capa'])} {post['chamada']}.")]
    for q in post["quadros"]:
        if "citacao" in q:
            texto, credito = f"“{q['citacao']}”", q["credito"]
            classe, miolo = "longo" if len(texto) > 125 else "", f"<blockquote><p>{rico(texto)}</p></blockquote>"
        else:
            texto, credito = q["texto"], f"Explicação nossa, com base em: {q['credito']}"
            classe, miolo = "nosso", f"<p>{rico(texto)}</p>"
        corpos.append((classe, f'<main><h2>{e(q["titulo"])}</h2>{miolo}<div class="credito">{rico(credito)}</div></main>',
                       f"{q['titulo']} {texto} {credito}."))
    corpos.append(("fim", f'<main><div class="marca">{marca}</div><h1>{quebras(post["convite"])}</h1><p>Continue a leitura no link da bio</p><div class="site">isabel.wiki.br</div></main>',
                   f"{normal(post['convite'])} Continue a leitura em isabel.wiki.br, no link da bio. {AVISO}."))
    saida = []
    for i, (classe, corpo, alt) in enumerate(corpos, 1):
        esquerda = AVISO if classe == "fim" else "isabel.wiki.br"
        saida.append((f'<section class="quadro {classe}">{corpo}<footer><span>{esquerda}</span><span>{i} de {total}</span></footer></section>', alt))
    return saida


def fotografar(quadros: list[str], pasta: Path) -> None:
    """Uma foto só, com os quadros empilhados, recortada em `1.jpg`, `2.jpg`…"""
    from PIL import Image  # só aqui: o CI confere os textos sem instalar o Pillow

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        pagina, png = Path(d) / "q.html", Path(d) / "q.png"
        pagina.write_text(f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><link rel="stylesheet" href="{html.escape(FONTES)}">'
                          f'<style>{CSS}</style><body>{"".join(quadros)}</body></html>', encoding="utf-8")
        proc = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={d}/perfil",
                                 f"--window-size={LARGURA},{ALTURA * len(quadros)}", "--virtual-time-budget=8000",
                                 f"--screenshot={png}", pagina.as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:  # o Chrome às vezes não sai sozinho depois de salvar: vale o arquivo completo
            limite = time.monotonic() + 45
            while not (png.is_file() and b"IEND" in png.read_bytes()[-12:]):
                if time.monotonic() > limite:
                    raise RuntimeError(f"o Chrome não gerou as imagens de {pasta}")
                time.sleep(0.2)
        finally:
            proc.kill()  # a foto já está no disco; terminate() pode ficar sem resposta
            proc.wait()
        foto = Image.open(png).convert("RGB")
        if foto.size != (LARGURA, ALTURA * len(quadros)):
            raise RuntimeError(f"tamanho inesperado em {pasta}: {foto.size}")
        for i in range(len(quadros)):
            foto.crop((0, i * ALTURA, LARGURA, (i + 1) * ALTURA)).save(pasta / f"{i + 1}.jpg", quality=92, subsampling=0)


def previa(lote: dict) -> str:
    e, blocos = html.escape, []
    for p in lote["posts"]:
        n = len(p["quadros"]) + 2
        imgs = "".join(f'<img src="{p["id"]}/{i}.jpg" alt="Imagem {i} de {n}">' for i in range(1, n + 1))
        blocos.append(f'<section><h2>{e(p["capa"])}</h2><div class="faixa">{imgs}</div><p>{e(p["legenda"])}</p>'
                      f'<a href="https://isabel.wiki.br/{p["pagina"]}">Página na wiki</a></section>')
    return ('<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            f'<title>{e(lote["titulo"])}</title><style>body{{font:17px/1.5 system-ui;margin:0 auto;max-width:1500px;padding:24px;color:#20261f}}'
            '.faixa{display:flex;gap:12px;overflow-x:auto}img{width:280px;border:1px solid #d5dbd0}p{white-space:pre-line;max-width:60ch}'
            f'section{{border-top:1px solid #d5dbd0;padding:12px 0 32px}}</style><h1>{e(lote["titulo"])}</h1>{"".join(blocos)}</html>')


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lote", type=Path)
    ap.add_argument("--checar", action="store_true", help="só confere, sem gerar imagens")
    a = ap.parse_args()
    lote = json.loads((a.lote / "posts.json").read_text(encoding="utf-8"))
    usadas, falhas = paginas_usadas(a.lote), 0
    for post in lote["posts"]:
        for erro in erros_do_post(post, usadas):
            falhas += 1
            print(f"{post['id']}: {erro}")
        usadas[post["pagina"]] = post["id"]
    print(f"{len(lote['posts'])} posts, {falhas} problema(s)")
    if falhas or a.checar:
        return 1 if falhas else 0

    tarefas = []
    for post in lote["posts"]:
        pasta = a.lote / post["id"]
        pasta.mkdir(exist_ok=True)
        quadros = quadros_html(post)
        alts = "\n".join(f"{i}. {alt}" for i, (_, alt) in enumerate(quadros, 1))
        (pasta / "legenda.txt").write_text(f"{post['legenda']}\n\n--- Texto alternativo de cada imagem ---\n{alts}\n", encoding="utf-8")
        tarefas.append(([q for q, _ in quadros], pasta))
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda t: fotografar(*t), tarefas))
    (a.lote / "previa.html").write_text(previa(lote), encoding="utf-8")
    print(f"{sum(len(q) for q, _ in tarefas)} imagens; prévia em {a.lote / 'previa.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
