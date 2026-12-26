"""Testes de scripts/prepare_reader.py (etapa final do build para o leitor)."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from prepare_reader import (  # noqa: E402
    Site,
    break_dialogue,
    mark_dialogue,
    clean_markup,
    first_paragraph,
    merge_folder_notes,
    page_title,
    transform,
)

FM = "---\ntipo: conceito\natualizado_em: 2026-05-05\n---\n\n"


class PrepareReaderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.content = self.root / "content"
        self.write("wiki/conceitos/prece.md", FM + "# Prece\n\nAto de comunicação da alma com Deus e com os Espíritos.\n")
        self.write("wiki/conceitos/deus.md", FM + "# Deus\n")
        self.write("wiki/obras/nosso-lar.md", FM + "# *Nosso Lar*\n\n- **Texto integral:** [[raw/mediuns/x/nosso-lar]]\n- **Ano:** 1944\n")
        self.write("wiki/pentateuco/genese/index.md", FM + "# A Gênese\n\n## Capítulos\n\n- [[wiki/pentateuco/genese/cap-i|Cap. I]]\n- [[wiki/pentateuco/genese/cap-ii|Cap. II]]\n")
        self.write("wiki/pentateuco/genese/cap-i.md", FM + "# A Gênese — Cap. I — Caráter\n")
        self.write("wiki/pentateuco/genese/cap-ii.md", FM + "# A Gênese — Cap. II — Deus\n")
        self.write("wiki/trilhas/primeiros-passos.md", FM + "# Primeiros passos\n\n## Sequência recomendada\n\n### 1. Deus\n\n- [[wiki/conceitos/deus]]\n\n### 2. Prece\n\n- [[wiki/conceitos/prece]]\n\n## Próximos passos\n\n- [[wiki/obras/nosso-lar]]\n")
        self.write("raw/palestras/canal/fala.md", "Fonte: https://youtu.be/abc\\?t=1\n\nTranscript: ...\n", self.root)
        self.write("raw/mediuns/x/avulso.md", "# Livro Avulso\n", self.root)
        self.site = Site(self.content, self.root / "raw")

    def write(self, rel: str, text: str, base: Path | None = None):
        path = (base or self.content) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def body(self, md: str, key: str = "wiki/conceitos/deus") -> str:
        return transform(FM + md, self.site, key).split("\n---\n", 1)[1].strip()

    def test_restos_de_markup_da_digitalizacao(self):
        for antes, depois in (
            ("\\*Nota.\\*\\*", "<sup>\\*</sup>Nota.<sup>\\*\\*</sup>"),
            ("**188. Espécies****.**", "**188. Espécies.**"),
            ("*varieda**de*", "*variedade*"),
            ("*humanidade.**Quaisquer*", "*humanidade. Quaisquer*"),
            ("*a* **b** *c* e ***d***", "*a* **b** *c* e ***d***"),
        ):
            self.assertEqual(clean_markup(antes), depois)

    def test_titulo_vem_do_h1_e_respeita_o_explicito(self):
        self.assertEqual(page_title(FM + "# *Nosso Lar* e [[wiki/x/y|outros]]\n"), "Nosso Lar e outros")
        self.assertEqual(page_title("---\ntitle: Meu\n---\n# Outro\n"), "Meu")
        self.assertIn('title: "Prece"', transform(FM + "# Prece\n", self.site, "wiki/conceitos/prece"))

    def test_data_e_a_da_revisao(self):
        self.assertIn("lastmod: 2026-05-05T12:00:00Z", transform(FM + "# X\n", self.site, "wiki/conceitos/deus"))

    def test_wikilink_sem_rotulo_ganha_titulo(self):
        self.assertEqual(self.body("Ver [[wiki/conceitos/prece]]."), "Ver [[wiki/conceitos/prece|Prece]].")
        self.assertEqual(self.body("Ver [[prece]]."), "Ver [[prece|Prece]].")

    def test_rotulo_existente_codigo_embed_e_alvo_inexistente_ficam(self):
        for md in ("[[wiki/conceitos/prece|orar]]", "`[[wiki/conceitos/prece]]`",
                   "![[wiki/conceitos/prece]]", "[[wiki/conceitos/nao-existe]]"):
            self.assertEqual(self.body(md), md)

    def test_barra_escapada_em_tabela(self):
        self.assertIn("[[wiki/conceitos/prece\\|Prece]]", self.body("| a | [[wiki/conceitos/prece]] |"))

    def test_link_para_raw_vai_para_pagina_publica(self):
        self.assertEqual(self.body("- KARDEC. *A Gênese*. Edição: [[raw/kardec/pentateuco/genese]]."),
                         "- KARDEC. *A Gênese*. [[wiki/pentateuco/genese/index|Ler na íntegra]].")
        self.assertEqual(self.body("- XAVIER. FEB, 1944. Edição: [[raw/mediuns/x/nosso-lar]]."),
                         "- XAVIER. FEB, 1944. [[wiki/obras/nosso-lar|Sobre a obra]].")

    def test_link_para_raw_sem_pagina_vira_texto_ou_video(self):
        self.assertEqual(self.body("- [[raw/mediuns/x/avulso]]"), "- Livro Avulso")
        self.assertEqual(self.body("- A. Edição: [[raw/mediuns/x/avulso]]."), "- A.")
        self.assertEqual(self.body("fala — [[raw/palestras/canal/fala]]"),
                         "fala — [vídeo da palestra](https://youtu.be/abc?t=1)")

    def test_texto_integral_nao_publicado_some_da_ficha(self):
        out = self.body("- **Texto integral:** [[raw/mediuns/x/nosso-lar]]\n- **Ano:** 1944", "wiki/obras/nosso-lar")
        self.assertEqual(out, "- **Ano:** 1944")

    def test_link_para_deck_vira_texto(self):
        self.assertEqual(self.body("fora do [[slides/x/deck|deck]]."), "fora do deck.")

    def test_pagina_com_pasta_homonima_vira_index(self):
        self.write("wiki/obras/pinga-fogo.md", FM + "# Pinga-Fogo\n")
        self.write("wiki/obras/pinga-fogo/indice.md", FM + "# Índice\n")
        merge_folder_notes(self.content)
        self.assertFalse((self.content / "wiki/obras/pinga-fogo.md").exists())
        site = Site(self.content, self.root / "raw")
        self.assertEqual(site.resolve("wiki/obras/pinga-fogo"), "wiki/obras/pinga-fogo/index")

    def test_rodape(self):
        self.assertEqual(self.body("agulha[[1]](#_ftn1)."), "agulha<sup>1</sup>.")

    def test_sequencia_da_trilha_ignora_proximos_passos(self):
        step = self.site.sequences["wiki/conceitos/deus"][0]
        self.assertEqual((step["numero"], step["total"], step["anterior"]), (1, 2, None))
        self.assertEqual(step["proximo"], {"slug": "wiki/conceitos/prece", "titulo": "Prece"})
        self.assertNotIn("wiki/obras/nosso-lar", self.site.sequences)

    def test_sequencia_de_capitulos_nao_repete_o_livro(self):
        step = self.site.sequences["wiki/pentateuco/genese/cap-ii"][0]
        self.assertEqual(step["unidade"], "capítulo")
        self.assertEqual(step["anterior"]["titulo"], "Cap. I — Caráter")
        self.assertIsNone(step["proximo"])

    def test_resumo_pula_callout_titulo_e_lista(self):
        md = "> [!note] Direitos\n> texto longo o bastante para ser confundido com resumo\n\n# T\n\n- item\n\nPrimeira frase de prosa, com **tamanho** suficiente para resumo.\n"
        self.assertEqual(first_paragraph(md), "Primeira frase de prosa, com tamanho suficiente para resumo.")

    def test_pergunta_e_resposta_em_linhas_separadas(self):
        self.assertEqual(break_dialogue("1. Que é Deus?\n“Deus é”\n"), "1. Que é Deus?  \n“Deus é”\n")
        self.assertEqual(break_dialogue("linha quebrada\nno meio"), "linha quebrada\nno meio")


class TrilhasReaisTest(unittest.TestCase):
    """As trilhas do repositório continuam no formato que gera anterior/continuar."""

    def test_pergunta_resposta_e_comentario_de_kardec_marcados(self):
        fonte = "## q. 4\n\n4. Onde está a prova?  \n“Num axioma.”  \n*Para crer-se em Deus.*\n"
        novo = mark_dialogue(fonte)
        self.assertIn("## q. 4\n\n**Onde está a prova?**\n\n“Num axioma.”\n\n", novo)
        self.assertIn('<div class="comentario">\n\n*Para crer-se em Deus.*\n\n</div>', novo)
        # fala dos Espíritos toda em itálico não vira comentário; número de lista fica
        self.assertNotIn("comentario", mark_dialogue("*“Sim.”*"))
        self.assertIn("1. primeiro", mark_dialogue("## q. 4\n\n4. P?\n\n1. primeiro"))

    def test_marcar_o_dialogo_nao_muda_palavra(self):
        import re
        letras = lambda s: re.sub(r"\W+", " ", re.sub(r"<[^>]+>", " ", s)).split()
        for p in sorted((ROOT / "wiki/pentateuco/livro-dos-espiritos").glob("parte-*.md")):
            corpo = p.read_text(encoding="utf-8")
            # o número da questão sai da pergunta: conferido à parte
            sem_numero = re.sub(r"(## q\. (\d+)\n+)\2\.\s*", r"\1", corpo)
            self.assertEqual(letras(mark_dialogue(break_dialogue(corpo))), letras(sem_numero), p.name)

    def test_trilhas_sequenciais_geram_navegacao(self):
        site = Site(ROOT)
        for slug in ("primeiros-passos", "decisoes-dificeis"):
            steps = {s["numero"] for seq in site.sequences.values() for s in seq
                     if s["origem"]["slug"] == f"wiki/trilhas/{slug}"}
            total = next(s["total"] for seq in site.sequences.values() for s in seq
                         if s["origem"]["slug"] == f"wiki/trilhas/{slug}")
            self.assertEqual(steps, set(range(1, total + 1)), slug)


if __name__ == "__main__":
    unittest.main()
