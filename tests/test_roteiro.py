"""Testes de `roteiro.py` — o roteiro impresso de /slides.

O que se trava aqui é a fronteira entre nota e não-nota: diretiva do Marp
(`_class`, `_footer`) e metadado do deck (`slides:`, histórico de
apresentações) não podem vazar para o papel; a nota de fala, sim. E o título
de cada slide precisa identificar o slide sem a imagem dele.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "slides" / "scripts"))

from roteiro import (  # noqa: E402
    _notas_html,
    agrupa,
    duracao_do_deck,
    minutos,
    parse_deck,
    render_html,
)

DECK = """---
marp: true
footer: 'Gabriel · 08/12/2026'
---

<!-- slides: origem=wiki/x.md -->
<!--
Apresentações:
- 05/11/2026 · Casa A
-->

# Tema

---

<!-- _class: section -->

## Parte 1

### O corpo se desfaz

---

<!-- _class: quote -->

> "Citação."

**O Livro dos Espíritos, q. 728**

<!-- destruir = transformar -->

---

![bg right:50%](assets/x.jpg)

<!-- _footer: 'Autor, obra · domínio público' -->

## Niterói, 1961

<!--
O fato: 17/12/1961.
- Pitanguy atendeu
ATENÇÃO: não dizer que toda vítima pagava.
Imagem: circo genérico de 1907.
-->
"""


class TestParse(unittest.TestCase):
    def setUp(self):
        self.slides = parse_deck(DECK)

    def test_um_slide_por_separador(self):
        self.assertEqual([s.numero for s in self.slides], [1, 2, 3, 4])

    def test_metadado_do_deck_nao_vira_nota(self):
        self.assertEqual(self.slides[0].notas, [])
        self.assertEqual(self.slides[0].titulo, "Tema")

    def test_secao_junta_parte_e_titulo(self):
        s = self.slides[1]
        self.assertTrue(s.secao)
        self.assertEqual(s.titulo, "Parte 1 — O corpo se desfaz")
        self.assertEqual(s.notas, [])

    def test_citacao_sem_heading_usa_atribuicao(self):
        s = self.slides[2]
        self.assertEqual(s.titulo, "O Livro dos Espíritos, q. 728")
        self.assertEqual(s.notas, ["destruir = transformar"])

    def test_diretiva_footer_nao_vira_nota(self):
        s = self.slides[3]
        self.assertEqual(s.titulo, "Niterói, 1961")
        self.assertEqual(len(s.notas), 1)
        self.assertNotIn("domínio público", s.notas[0])


class TestRender(unittest.TestCase):
    def test_bastidor_some_e_alerta_em_negrito(self):
        nota = parse_deck(DECK)[3].notas
        out = _notas_html(nota)
        self.assertIn("<b>ATENÇÃO</b>", out)
        self.assertIn("<li>Pitanguy atendeu</li>", out)
        self.assertNotIn("circo genérico", out)

    def test_html_nao_reproduz_o_texto_dos_slides(self):
        out = render_html(agrupa(parse_deck(DECK)), "Tema", "")
        self.assertNotIn("Citação.", out)
        self.assertIn("O fato: 17/12/1961.", out)

    def test_cor_nenhuma_impressao_em_cinza(self):
        out = render_html(agrupa(parse_deck(DECK)), "Tema", "")
        self.assertNotIn("background", out)
        self.assertNotRegex(out, r"color:\s*#(?!000)")

    def test_opcional_ganha_losango_no_lugar(self):
        deck = DECK.replace("- Pitanguy atendeu", "Se houver tempo, Pitanguy")
        out = render_html(agrupa(parse_deck(deck)), "Tema", "")
        self.assertIn('<span class="op">◇</span> Se houver tempo, Pitanguy', out)

    def test_cola_so_tem_as_partes(self):
        # Alertas e opcionais já estão destacados no roteiro; repeti-los na
        # cola alongava o papel (decisão do palestrante, dez/2026).
        out = render_html(agrupa(parse_deck(DECK)), "Tema", "")
        cola = out.split('<section class="pag1">')[1].split("</section>")[0]
        self.assertIn("Parte 1 — O corpo se desfaz", cola)
        self.assertNotIn("ATENÇÃO", cola)
        self.assertNotIn("break-after: page", out)


LE = """---
marp: true
---

# Capa

---

<!-- _class: section -->

## Parte 1

### Título

---

## O Livro dos Espíritos, q. 728

Pergunta?

---

<!-- _class: quote -->

> "Resposta."

**O Livro dos Espíritos, q. 728**

<!-- nota da resposta -->

---

## O Livro dos Espíritos, q. 729

Pergunta?

---

<!-- _class: quote -->

> "Resposta."

**O Livro dos Espíritos, q. 729**

---

## Imagem sem nota
"""


class TestAgrupa(unittest.TestCase):
    def test_par_le_vira_uma_linha_com_a_nota_da_resposta(self):
        itens = agrupa(parse_deck(LE))
        par = next(i for i in itens if i.inicio == 3)
        self.assertEqual((par.rotulo, par.titulo), ("3–4", "LE q. 728"))
        self.assertEqual(par.notas, ["nota da resposta"])

    def test_sem_nota_seguidos_viram_intervalo(self):
        itens = agrupa(parse_deck(LE))
        ultimo = itens[-1]
        self.assertEqual(ultimo.rotulo, "5–7")
        self.assertEqual(ultimo.titulo, "LE q. 729 · Imagem sem nota")

    def test_secao_nunca_entra_em_intervalo(self):
        itens = agrupa(parse_deck(LE))
        self.assertEqual([i.rotulo for i in itens if i.secao], ["2"])


class TestTempo(unittest.TestCase):
    def test_duracao_lida_do_comentario_de_metadados(self):
        self.assertEqual(duracao_do_deck("<!-- deck projetado; 60 min -->"), 60)
        self.assertIsNone(duracao_do_deck("<!-- fala de 5 min -->"))  # nota, não metadado

    def test_minutos_crescem_e_comecam_em_zero(self):
        m = minutos(parse_deck(LE), 30)
        self.assertEqual(m[1], 0)
        self.assertEqual(list(m.values()), sorted(m.values()))
        self.assertLess(m[7], 30)

    def test_tempo_fixo_na_secao_prevalece_e_nao_vira_nota(self):
        deck = LE.replace("<!-- _class: section -->", "<!-- _class: section -->\n\n<!-- tempo: 12 -->")
        slides = parse_deck(deck)
        self.assertEqual(minutos(slides, 30)[2], 12)
        self.assertEqual(slides[1].notas, [])

    def test_sem_duracao_sem_minutos(self):
        self.assertTrue(all(i.minuto is None for i in agrupa(parse_deck(LE))))


if __name__ == "__main__":
    unittest.main()
