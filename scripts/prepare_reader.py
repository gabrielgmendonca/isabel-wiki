#!/usr/bin/env python3
"""Última etapa do build: troca convenções de edição por texto de leitor.

O markdown-fonte da wiki é escrito para quem edita: abre com `# Título` sem
`title:`, linka por caminho (`[[wiki/conceitos/prece]]`) e aponta para `raw/`,
que não é publicado. Sem este passo o visitante vê "penas-eternas" no lugar de
"Penas eternas" (busca, abas, listas, links) e clica em "Edição" para cair num
404. Roda sobre a cópia do build, como `link_citations.py`; nunca sobre o repo.

O que faz em cada página:

- `title:` a partir do primeiro `# H1`;
- `lastmod:` a partir de `atualizado_em` (sem isso o Quartz mostra a data do build);
- `description:` com o primeiro parágrafo de prosa (listas, busca, compartilhamento);
- rótulo nos wikilinks sem alias, com o título da página de destino;
- links para `raw/` viram link para a página pública correspondente (texto
  integral ou ficha da obra), para o vídeo da palestra ou, se não houver, texto simples;
- em *O Livro dos Espíritos*, quebra de linha entre pergunta, resposta e comentário
  (o Markdown juntava tudo num parágrafo), com a pergunta e o comentário de Kardec marcados;
- página com pasta homônima (`pinga-fogo.md` + `pinga-fogo/`) vira o `index.md` da
  pasta: o Quartz publicava as duas, e a da pasta saía com todos os links quebrados;
- em Kardec na íntegra, restos de markup da digitalização (`****`, `\\*`, itálico partido);
- marcadores de rodapé `[[1]](#_ftn1)` viram sobrescrito;
- `sequencias:` nas páginas que são passo de uma trilha ou capítulo de um livro
  publicado na íntegra (lido por SequenceNav.tsx: anterior/continuar);
- remove a seção `## Fontes` das páginas de índice que só diz "Página meta".

Uso:
    uv run python scripts/prepare_reader.py --apply /tmp/quartz/content
    uv run python scripts/prepare_reader.py --check /tmp/quartz/content
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# trilhas em sequência (`### N.` sob "Sequência recomendada"); as demais são
# listas de recursos, sem "anterior/próximo"
TRILHAS_SEQUENCIAIS = ("primeiros-passos", "decisoes-dificeis")

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
H1_RE = re.compile(r"^#\s+(.+?)\s*#*$", re.MULTILINE)
CODE_RE = re.compile(r"```.*?```|`[^`\n]+`", re.DOTALL)
WIKILINK_RE = re.compile(r"(!?)\[\[([^\[\]|\\\n]+?)(?:(\\?\|)([^\[\]\n]+))?\]\]")
MD_RAW_LINK_RE = re.compile(r"(?<!!)\[([^\[\]\n]+)\]\((?!https?:)[^()\s]*raw/[^()\s]*\)")
FOOTNOTE_RE = re.compile(r"\[\[(\d+)\]\]\(#_ftn(?:ref)?\d+\)")
META_FONTES_RE = re.compile(r"\n## Fontes\n+Página meta\.[^\n]*\n*\Z")
INTEGRAL_RE = re.compile(r"^- \*\*Texto integral:\*\*.*$", re.MULTILINE)
RAW_LINK = r"\[\[(?:\.\./)*raw/[^\[\]\n]+\]\]"
# "Edição: [[raw/…]]", "Transcrição em [[raw/…]]" e variantes: o rótulo introduz só o link
EDICAO_RE = re.compile(rf"(?P<rotulo>\bEdição(?: local)?:|\bTranscrição(?:(?: integral)? em|:)) *(?P<link>{RAW_LINK})")


def split_frontmatter(text: str) -> tuple[str, str]:
    m = FRONTMATTER_RE.match(text)
    return (m.group(1), text[m.end():]) if m else ("", text)


def fm_value(fm: str, key: str) -> str | None:
    m = re.search(rf"^{re.escape(key)}:[ \t]*(\S.*)$", fm, re.MULTILINE)
    return m.group(1).strip().strip("\"'") if m else None


def plain(md: str) -> str:
    """Markdown inline → texto simples."""
    md = re.sub(r"<[^>]+>", "", md)
    md = re.sub(r"!?\[\[([^\[\]|\\]+)\\?\|([^\[\]]+)\]\]", r"\2", md)
    md = re.sub(r"!?\[\[([^\[\]]+)\]\]", lambda m: deslug(m.group(1)), md)
    md = re.sub(r"!?\[([^\[\]]*)\]\([^()]*\)", r"\1", md)
    md = re.sub(r"(\*\*|__|\*|`|⭐)", "", md)
    return re.sub(r"\s+", " ", html.unescape(md)).strip()


def deslug(path: str) -> str:
    stem = path.split("#")[0].rstrip("/").split("/")[-1]
    text = stem.removesuffix(".md").replace("-", " ").strip()
    return text[:1].upper() + text[1:]


def page_title(text: str) -> str | None:
    fm, body = split_frontmatter(text)
    if explicit := fm_value(fm, "title"):
        return explicit
    m = H1_RE.search(CODE_RE.sub("", body))
    return plain(m.group(1)) or None if m else None


def first_paragraph(body: str, limit: int = 180) -> str | None:
    """Primeiro parágrafo de prosa; citação em bloco serve se vier antes."""
    for block in re.split(r"\n\s*\n", CODE_RE.sub("", body)):
        block = block.strip()
        if re.match(r"> \[!", block):  # callout (direitos, rascunho): não é resumo
            continue
        block = re.sub(r"^> ?", "", block, flags=re.MULTILINE)
        if re.match(r"(#|[-*+] |\d+\. |\||<|---|!\[)", block):
            continue
        text = plain(block)
        if len(text) < 40:
            continue
        if len(text) <= limit:
            return text
        return text[:limit].rsplit(" ", 1)[0].rstrip(" ,;:—–(") + "…"
    return None


class Site:
    """Mapa das páginas publicadas: caminho sem `.md` → título."""

    def __init__(self, content: Path, raw_dir: Path = ROOT / "raw"):
        self.content = content
        self.raw_dir = raw_dir
        self.titles: dict[str, str] = {}
        self.by_stem: dict[str, list[str]] = {}
        self.raw_page: dict[str, str] = {}
        texts = {}
        for path in sorted(content.glob("wiki/**/*.md")) + [content / "index.md"]:
            if not path.exists():
                continue
            key = path.relative_to(content).with_suffix("").as_posix()
            texts[key] = path.read_text(encoding="utf-8")
            self.titles[key] = page_title(texts[key]) or deslug(key)
            self.by_stem.setdefault(path.stem, []).append(key)
        for key, text in texts.items():
            if key.startswith("wiki/obras/"):
                for line in INTEGRAL_RE.findall(text):
                    for raw in re.findall(r"raw/[^\]|\\]+", line):
                        self.raw_page.setdefault(raw.strip().removesuffix(".md"), key)
        self.sequences = self._sequences(texts)

    def resolve(self, target: str) -> str | None:
        target = target.split("#")[0].strip().rstrip("/").removesuffix(".md")
        target = re.sub(r"^(\.\./)+", "", target)
        for key in (target, f"{target}/index"):
            if key in self.titles:
                return key
        matches = self.by_stem.get(target, [])
        return matches[0] if len(matches) == 1 else None

    def public_page_for_raw(self, raw: str) -> str | None:
        raw = raw.strip().rstrip("/").removesuffix(".md")
        parts = raw.split("/")
        if raw in self.raw_page and not raw.startswith("raw/kardec/pentateuco/"):
            return self.raw_page[raw]
        if parts[1:3] == ["kardec", "pentateuco"] and len(parts) > 3:
            return self.resolve(f"wiki/pentateuco/{parts[3].split('.')[0]}/index")
        if parts[1:3] == ["kardec", "revista-espirita"] and len(parts) > 3:
            return self.resolve(f"wiki/obras/revista-espirita-{parts[3]}")
        if parts[1] == "biblia-acf" and len(parts) > 2:
            return self.resolve("/".join(["wiki/biblia", *parts[2:]]))
        return None

    def _raw_file(self, raw: str) -> Path:
        return self.raw_dir.parent / (raw.strip().rstrip("/").removesuffix(".md") + ".md")

    def video_url(self, raw: str) -> str | None:
        """Palestra transcrita: a transcrição não é pública, mas o vídeo é."""
        path = self._raw_file(raw)
        if not raw.startswith("raw/palestras/") or not path.is_file():
            return None
        head = path.read_text(encoding="utf-8", errors="replace")[:600]
        m = re.search(r"^Fonte: (https?://\S+)", head, re.MULTILINE)
        return m.group(1).replace("\\", "") if m else None

    def raw_title(self, raw: str) -> str:
        path = self._raw_file(raw)
        if path.is_file():
            title = page_title(path.read_text(encoding="utf-8", errors="replace"))
            if title and len(title) <= 140:
                return title
        return deslug(raw)

    def _sequences(self, texts: dict[str, str]) -> dict[str, list[dict]]:
        out: dict[str, list[dict]] = {}
        for key, text in texts.items():
            if re.fullmatch(r"wiki/(pentateuco|biblia)/[^/]+/index", key):
                def paginas(secao: str) -> list[str]:
                    trecho = text.partition(f"\n## {secao}\n")[2].partition("\n## ")[0]
                    links = [self.resolve(m.group(2)) for m in WIKILINK_RE.finditer(trecho)]
                    return [p for p in links if p and p.startswith(key.removesuffix("index"))]

                capitulos = paginas("Capítulos")
                # número 0: faz parte da leitura, mas não é capítulo (Introdução, Conclusão)
                seq = [(0, p) for p in paginas("Abertura")]
                seq += enumerate(capitulos, 1)
                seq += [(0, p) for p in paginas("Encerramento")]
                self._add_sequence(out, key, "capítulo", seq, len(capitulos))
        for slug in TRILHAS_SEQUENCIAIS:
            key = f"wiki/trilhas/{slug}"
            if key not in texts:
                continue
            section = re.search(
                r"^## Sequência recomendada\n(.*?)(?=^## |\Z)", texts[key], re.DOTALL | re.MULTILINE
            )
            steps = re.findall(
                r"^### (\d+)\. [^\n]*\n(.*?)(?=^### |\Z)",
                section.group(1) if section else "",
                re.DOTALL | re.MULTILINE,
            )
            seq: list[tuple[int, str]] = []
            for number, block in steps:
                for line in re.findall(r"^- .*$", block, re.MULTILINE):
                    m = WIKILINK_RE.search(line)
                    page = self.resolve(m.group(2)) if m else None
                    if page and page not in [p for _, p in seq]:
                        seq.append((int(number), page))
            self._add_sequence(out, key, "passo", seq, len(steps))
        return out

    def _add_sequence(self, out, key: str, unit: str, seq: list[tuple[int, str]], total: int):
        def link(page: str) -> dict:
            # "A Gênese — Cap. II — Deus" → "Cap. II — Deus": o livro já aparece acima
            return {"slug": page, "titulo": self.titles[page].removeprefix(f"{self.titles[key]} — ")}

        for i, (number, page) in enumerate(seq):
            out.setdefault(page, []).append({
                "origem": link(key),
                "unidade": unit,
                "numero": number,
                "total": total,
                "anterior": link(seq[i - 1][1]) if i else None,
                "proximo": link(seq[i + 1][1]) if i + 1 < len(seq) else None,
            })


def label(text: str) -> str:
    """Título seguro dentro de `[[alvo|…]]`."""
    return re.sub(r"[\[\]|]", "", text)


def replace_links(body: str, site: Site, current: str) -> str:
    def wikilink(m: re.Match) -> str:
        bang, target, pipe, alias = m.groups()
        if bang:
            return m.group(0)
        clean = re.sub(r"^(\.\./)+", "", target.strip())
        in_table = body.rfind("\n", 0, m.start()) + 1
        sep = "\\|" if body[in_table:m.start()].lstrip().startswith("|") else "|"
        if clean.startswith("raw/"):
            page = site.public_page_for_raw(clean)
            own_label = alias if alias and "raw/" not in alias else None
            if page and page != current:
                return f"[[{page}{sep}{own_label or label(site.titles[page])}]]"
            if url := site.video_url(clean):
                starts = body[in_table:m.start()].rstrip()[-1:] in ("", ".", "-", ":", "*")
                return f"[{own_label or ('Vídeo da palestra' if starts else 'vídeo da palestra')}]({url})"
            return own_label or site.raw_title(clean)
        if clean.startswith(("slides/", "reports/")):  # também não são publicados
            return alias or deslug(clean)
        if pipe:
            return m.group(0)
        page = site.resolve(clean)
        return f"[[{target}{sep}{label(site.titles[page])}]]" if page else m.group(0)

    def edicao(m: re.Match) -> str:
        raw = re.search(r"raw/[^\]|\\]+", m.group("link")).group(0)
        page = site.public_page_for_raw(raw)
        if page and page != current:
            integral = page.startswith(("wiki/pentateuco/", "wiki/biblia/"))
            return f"[[{page}|{'Ler na íntegra' if integral else 'Sobre a obra'}]]"
        if url := site.video_url(raw):
            return f"[Vídeo da palestra]({url})"
        return ""

    # Texto integral: só sobrevive quando a íntegra está mesmo publicada aqui
    def integral(m: re.Match) -> str:
        line = m.group(0)
        raws = re.findall(r"raw/[^\]|\\]+", line)
        pages = [p for p in map(site.public_page_for_raw, raws) if p and p != current]
        if not raws or pages or "http" in line:
            return line
        return "\0"

    body = INTEGRAL_RE.sub(integral, body).replace("\0\n", "").replace("\0", "")
    body = FOOTNOTE_RE.sub(r"<sup>\1</sup>", body)
    # a frase some junto com o link quando não há página pública para onde mandar
    body = re.sub(rf"^[ \t]*- {EDICAO_RE.pattern}\.?[ \t]*$",
                  lambda m: (f"- {t}" if (t := edicao(m)) else f"- {_raw_text(m, site)}"),
                  body, flags=re.MULTILINE)
    body = re.sub(rf"(?P<antes> ?){EDICAO_RE.pattern}(?P<ponto>\.?)",
                  lambda m: f"{m['antes']}{t}{m['ponto']}" if (t := edicao(m)) else "", body)
    body = MD_RAW_LINK_RE.sub(r"\1", body)

    out, pos = [], 0
    for code in CODE_RE.finditer(body):
        out.append((pos, code.start(), False))
        out.append((code.start(), code.end(), True))
        pos = code.end()
    out.append((pos, len(body), False))
    # finditer sobre o corpo inteiro: `wikilink` consulta o início da linha
    protected = [(a, b) for a, b, is_code in out if is_code]
    return WIKILINK_RE.sub(
        lambda m: m.group(0) if any(a <= m.start() < b for a, b in protected) else wikilink(m),
        body,
    )


def break_dialogue(body: str) -> str:
    """Mantém separadas as falas que a fonte traz em linhas próprias."""
    return re.sub(r"(?<=[.?!:”\"*)])[ \t]*\n(?=[“\"*A-ZÀ-Ú]|[a-z]\) )", "  \n", body)


def mark_dialogue(body: str) -> str:
    """LE: pergunta em destaque, resposta em parágrafo próprio e comentário de Kardec à parte.

    Cada fala já ocupa uma linha (`break_dialogue`). O número da questão sai da frente da
    pergunta porque o cabeçalho logo acima já o traz; o itálico integral é como a edição
    distingue o comentário do autor (nota da q. 3). As palavras não mudam.
    """
    out: list[str] = []
    numero = None
    for linha in body.split("\n"):
        if m := re.match(r"## q\. (\d+)$", linha):
            numero = m.group(1)
        elif numero and (m := re.match(rf"{numero}\.\s*(\S.*?)\s*$", linha)):
            linha, numero = f"**{m.group(1)}**\n", None
        elif re.match(r"\*(?!\*)[^“\"].*(?<!\*)\*\s*$", linha):
            linha = f'\n<div class="comentario">\n\n{linha.strip()}\n\n</div>\n'
        elif linha.endswith("  "):
            linha = linha.rstrip() + "\n"
        out.append(linha)
    return "\n".join(out)


def clean_markup(body: str) -> str:
    """Restos de formatação da digitalização, só nas páginas de Kardec na íntegra.

    `\\*nota\\*\\*` é chamada de rodapé (vira sobrescrito); `****` é negrito vazio;
    `*varieda**de*` é um itálico partido em dois. O texto não muda.
    """
    body = re.sub(r"(?:\\\*)+", lambda m: f"<sup>{m.group(0)}</sup>", body)
    body = re.sub(r"(?<!\*)\*{4}(?!\*)", "", body)
    partido = re.compile(r"(?<!\*)\*(?![\s*])([^*\n]+)\*\*([^*\n]+)\*(?!\*)")
    while (novo := partido.sub(lambda m: f"*{m[1]}{'' if m[1][-1].isalnum() else ' '}{m[2]}*", body)) != body:
        body = novo
    return body


def _raw_text(m: re.Match, site: Site) -> str:
    return site.raw_title(re.search(r"raw/[^\]|\\]+", m.group("link")).group(0))


def transform(text: str, site: Site, key: str) -> str:
    fm, body = split_frontmatter(text)
    body = META_FONTES_RE.sub("\n", body)
    body = replace_links(body, site, key)
    if key.startswith("wiki/pentateuco/") and not key.endswith("/index"):
        body = clean_markup(body)
    if key.startswith("wiki/pentateuco/livro-dos-espiritos/") and not key.endswith("/index"):
        body = mark_dialogue(break_dialogue(body))

    extra = []
    if not fm_value(fm, "title") and (title := page_title(text)):
        extra.append(f"title: {json.dumps(title, ensure_ascii=False)}")
    if not fm_value(fm, "lastmod") and (date := fm_value(fm, "atualizado_em")):
        # meio-dia: só a data seria meia-noite UTC, véspera no fuso do Brasil
        extra.append(f"lastmod: {date}T12:00:00Z")
    if not fm_value(fm, "description") and (desc := first_paragraph(body)):
        extra.append(f"description: {json.dumps(desc, ensure_ascii=False)}")
    if key in site.sequences:
        extra.append(f"sequencias: {json.dumps(site.sequences[key], ensure_ascii=False)}")
    fm = "\n".join(filter(None, [fm, *extra]))
    return f"---\n{fm}\n---\n{body}" if fm else body


def merge_folder_notes(content: Path) -> None:
    for path in list(content.glob("wiki/**/*.md")):
        folder = path.with_suffix("")
        if folder.is_dir() and not (folder / "index.md").exists():
            path.rename(folder / "index.md")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--check", action="store_true", help="só conta o que mudaria")
    ap.add_argument("content", type=Path, help="pasta content/ do Quartz (contém wiki/ e index.md)")
    args = ap.parse_args()
    if args.apply and args.content.resolve() == ROOT:
        ap.error("roda só sobre a cópia do build, nunca sobre o repositório")
    if args.apply:
        merge_folder_notes(args.content)
    site = Site(args.content)
    if not site.titles:
        ap.error(f"nenhuma página em {args.content}/wiki")
    changed = 0
    for key in site.titles:
        path = args.content / f"{key}.md"
        text = path.read_text(encoding="utf-8")
        new = transform(text, site, key)
        if new != text:
            changed += 1
            if args.apply:
                path.write_text(new, encoding="utf-8")
    print(f"prepare_reader: {changed} de {len(site.titles)} páginas"
          f"{'' if args.apply else ' mudariam'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
