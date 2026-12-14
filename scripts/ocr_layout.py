"""Monta markdown a partir do JSONL do ocr_pdf (Vision). Chamado por ocr_pdf_to_md.sh.

Uso: uv run python scripts/ocr_layout.py <titulo-h1> <cabecalho-md> <saida.md> <pagina.jsonl>...

Regras (calibradas em livro de prosa francês, 1 coluna):
- cabeçalho corrido: linhas no topo (y < 0.10) de fonte pequena; o número impresso
  vira o marcador <!-- p. N --> (páginas sem número herdam o offset vizinho);
- parágrafo novo: recuo > margem+0.012 ou linha anterior curta (x1 < margem dir-0.04);
- título: linha centralizada (recuo dos dois lados) em caixa alta → ##;
- rodapé: a partir da 1ª linha "(n) ..." na metade de baixo, vira bloco "> ";
- hifenização no fim de linha é desfeita, inclusive na virada de página.
"""
import json
import re
import statistics
import sys
import unicodedata
from collections import Counter

ALLOWED_EXTRA = set("«»—–…•„“”‘’œŒæÆ°")


def clean(t: str) -> str:
    t = unicodedata.normalize("NFC", t)
    return "".join(c for c in t if ord(c) < 0x180 or c in ALLOWED_EXTRA).strip()


def is_upper_heading(t: str) -> bool:
    letters = [c for c in t if c.isalpha()]
    return len(letters) >= 3 and sum(c.isupper() for c in letters) / len(letters) > 0.8


def parse_page(p):
    lines = [dict(x, t=clean(x["t"])) for x in p["lines"]]
    lines = [x for x in lines if x["t"]]
    lines.sort(key=lambda x: (round(x["y"], 3), x["x0"]))
    printed = None
    body = []
    for x in lines:
        if x["y"] < 0.10 and x["h"] < 0.026:  # título de capítulo tem h ≈ 0.04
            if re.fullmatch(r"\d{1,4}", x["t"]):
                printed = int(x["t"])
            continue  # cabeçalho corrido
        body.append(x)
    wide = [x for x in body if x["x1"] - x["x0"] > 0.5]
    if wide:
        L = statistics.median(x["x0"] for x in wide)
        R = statistics.median(x["x1"] for x in wide)
    else:
        L, R = 0.12, 0.86
    # rodapé: 1ª linha "(n)" na metade de baixo e daí até o fim
    foot_i = next((i for i, x in enumerate(body)
                   if x["y"] > 0.5 and re.match(r"^\(\d+\)", x["t"])), len(body))
    # continuação de nota da página anterior: começa no último salto vertical
    # grande antes da 1ª "(n)" (o salto separa corpo e rodapé)
    if 0 < foot_i < len(body):
        gaps = [i for i in range(1, foot_i + 1)
                if body[i]["y"] - body[i - 1]["y"] > 0.032 and body[i]["y"] > 0.55]
        if gaps and gaps[-1] < foot_i:
            foot_i = gaps[-1]
    return printed, body[:foot_i], body[foot_i:], L, R


def paragraphs(lines, L, R):
    paras, cur, prev = [], [], None
    last_h_y = -1.0
    for x in lines:
        centered = x["x0"] > L + 0.06 and x["x1"] < R - 0.06
        # título: centralizado, caixa alta, sem pontuação final (que marca
        # assinatura ou vocativo de carta: "L. A. LISTER.", "MONSIEUR LE DIRECTEUR,")
        if centered and is_upper_heading(x["t"]) and not x["t"].rstrip().endswith((".", ",", ";", ":")):
            if cur:
                paras.append(("p", cur))
            if paras and paras[-1][0] == "h" and not cur and x["y"] - last_h_y < 0.03:
                paras[-1][1][0] += " " + x["t"]  # título em duas linhas coladas
            else:
                paras.append(("h", [x["t"]]))
            last_h_y = x["y"]
            cur, prev = [], None
            continue
        new = prev is None or x["x0"] > L + 0.012 or prev["x1"] < R - 0.04
        if new and cur:
            paras.append(("p", cur))
            cur = []
        cur.append(x["t"])
        prev = x
    if cur:
        paras.append(("p", cur))
    return paras


def join(lines):
    out = ""
    for t in lines:
        if out.endswith("-") and t[:1].islower():
            out = out[:-1] + t
        elif out:
            out += " " + t
        else:
            out = t
    return re.sub(r"\s{2,}", " ", out)


def main():
    h1, header, dest, *files = sys.argv[1:]
    pages = []
    for f in files:
        pages += [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
    pages.sort(key=lambda p: p["page"])
    parsed = [(p["page"], *parse_page(p)) for p in pages]

    # offset impresso-pdf por consenso local: o OCR erra números isolados
    # (21→31, 33→433), e pranchas de foto sem número mudam o offset de verdade.
    # Vale o offset mais frequente entre as páginas lidas a ±6 da atual.
    known = sorted((n, pr - n) for n, pr, *_ in parsed if pr is not None)
    # erro sistemático de dígito (133→183) chega a empatar a votação local:
    # antes, descarta leituras a mais de 25 da mediana numa janela larga (±40)
    known = [(k, o) for k, o in known
             if abs(o - statistics.median(oo for kk, oo in known if abs(kk - k) <= 40)) <= 25]

    def printed_of(n):
        if not known:
            return None
        near = [(k, o) for k, o in known if abs(k - n) <= 6]
        if not near:
            near = [min(known, key=lambda ko: abs(ko[0] - n))]
        votes = Counter(o for _, o in near)
        top = max(votes.values())
        off = min((o for o in votes if votes[o] == top),
                  key=lambda o: min(abs(k - n) for k, oo in near if oo == o))
        v = n + off
        return v if v >= 1 else None

    out = [f"# {h1}", "", header.strip(), ""]
    last_body = None  # índice em out do último parágrafo de corpo
    for n, pr, body, foot, L, R in parsed:
        num = printed_of(n)
        marker = f"<!-- p. {num} (pdf {n}) -->" if num else f"<!-- pdf p. {n} -->"
        if not any(x["x1"] - x["x0"] > 0.5 for x in body):
            # folha de rosto/dedicatória: sem linha larga, nada de título
            paras = [("p", [" / ".join(x["t"] for x in body)])] if body else []
        else:
            paras = paragraphs(body, L, R)
        # hifenização na virada de página: puxa o fragmento para o parágrafo anterior
        if paras and paras[0][0] == "p" and last_body is not None and out[last_body].endswith("-"):
            first = paras[0][1]
            frag, _, rest = first[0].partition(" ")
            if frag[:1].islower():
                out[last_body] = out[last_body][:-1] + frag
                first[0] = rest
                if not rest:
                    first.pop(0)
                if not first:
                    paras.pop(0)
        out += ["", marker, ""]
        for kind, ls in paras:
            if kind == "h":
                out.append(f"## {ls[0]}")
            else:
                out.append(join(ls))
                last_body = len(out) - 1
            out.append("")
        if foot:
            notes, cur = [], []
            for x in foot:
                if re.match(r"^\(\d+\)", x["t"]) and cur:
                    notes.append(cur)
                    cur = []
                cur.append(x["t"])
            notes.append(cur)
            out += [f"> {join(nt)}" for nt in notes]
            out.append("")
        while out and out[-1] == "":
            out.pop()
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip() + "\n"
    open(dest, "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    main()
