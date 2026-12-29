#!/usr/bin/env python3
"""Gera `llms.txt`: o que é a wiki, como citá-la e o índice das páginas de estudo.

Formato de https://llmstxt.org. Roda no build, depois de `prepare_reader.py`, que é
quem põe `title:` e `description:` nas páginas. Obras e personalidades (centenas de
páginas) entram só pelo índice; o sitemap traz todas.

    python3 scripts/gerar_llms.py /tmp/quartz/content
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from prepare_reader import deslug, first_paragraph, fm_value, page_title, split_frontmatter  # noqa: E402

SITE = "https://isabel.wiki.br"

ABERTURA = f"""# IsAbel — Wiki Espírita

> Wiki de estudo da Doutrina Espírita codificada por Allan Kardec, em português do Brasil. Cada ensino traz a referência da obra, e os cinco livros de Kardec e o Novo Testamento estão no site na íntegra.

## Como usar e citar

- **Cite a obra original e a página.** Exemplo: *O Livro dos Espíritos*, questão 1, em {SITE}/wiki/conceitos/deus
- **Hierarquia das fontes:** primeiro os ensinos morais de Jesus, lidos à luz dos cinco livros de Kardec; depois as demais obras de Kardec; depois autores consagrados, como Léon Denis, Emmanuel, André Luiz e Joanna de Ângelis. Quando um autor diverge de Kardec, a divergência é registrada e Kardec prevalece.
- **Atribua a cada autor o que é dele.** O que André Luiz ou Emmanuel escreveram não deve ser citado como se fosse de Kardec.
- **Siglas:** LE, *O Livro dos Espíritos*; LM, *O Livro dos Médiuns*; ESE, *O Evangelho segundo o Espiritismo*; C&I, *O Céu e o Inferno*; Gênese, *A Gênese*.
- **Limites:** as páginas de estudo são redigidas com ajuda de inteligência artificial, e a maioria ainda não passou por revisão humana completa. As marcadas aqui como "rascunho" pedem mais cautela. Na dúvida, vale o livro.
- **Licença:** CC BY-NC-SA 4.0 para os textos da wiki. As obras citadas pertencem aos seus autores e editoras.
- **Projeto pessoal**, sem vínculo com instituição espírita: {SITE}/wiki/sobre
"""

# (pasta, título da seção). Pasta nova em `wiki/` entra aqui ou em INDICES (tests/test_gerar_llms.py)
SECOES = [
    ("questoes", "Perguntas"),
    ("conceitos", "Temas"),
    ("aprofundamentos", "Estudos aprofundados"),
    ("sinteses", "Panoramas"),
    ("divergencias", "Divergências entre autores"),
    ("trilhas", "Roteiros de estudo"),
]

INDICES = f"""## Textos na íntegra e índices

- [Os cinco livros de Kardec]({SITE}/wiki/pentateuco/): texto completo, por capítulo
- [Novo Testamento]({SITE}/wiki/biblia/): tradução Almeida Corrigida e Fiel
- [Obras]({SITE}/wiki/obras/): resumos de livros espíritas
- [Personalidades]({SITE}/wiki/personalidades/): autores, médiuns e personagens
- [Todas as páginas]({SITE}/sitemap.xml)
"""


def linha(path: Path, content: Path) -> str | None:
    text = path.read_text(encoding="utf-8")
    fm, body = split_frontmatter(text)
    if path.stem == "index" or fm_value(fm, "index") == "false":
        return None
    slug = path.relative_to(content).with_suffix("").as_posix()
    titulo = page_title(text) or deslug(slug)
    resumo = first_paragraph(body, 140)
    nota = " (rascunho)" if fm_value(fm, "status") == "rascunho" else ""
    titulo = re.sub(r"[\[\]]", "", titulo)
    return f"- [{titulo}]({SITE}/{slug}){nota}" + (f": {resumo}" if resumo else "")


def gerar(content: Path) -> str:
    partes = [ABERTURA]
    for pasta, nome in SECOES:
        linhas = [l for p in sorted((content / "wiki" / pasta).rglob("*.md")) if (l := linha(p, content))]
        if linhas:
            partes.append(f"## {nome}\n\n" + "\n".join(linhas) + "\n")
    partes.append(INDICES)
    return "\n".join(partes)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("content", type=Path)
    a = ap.parse_args()
    texto = gerar(a.content)
    (a.content / "llms.txt").write_text(texto, encoding="utf-8")
    print(f"llms.txt: {texto.count(chr(10) + '- [')} links, {len(texto) // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
