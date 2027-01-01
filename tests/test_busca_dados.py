"""Busca do site: casos apontam para páginas que existem; leitura e limpeza do campo `buscas:`."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / ".claude/skills/lint/scripts"))

import gerar_buscas as gb  # noqa: E402
from lint_wiki import check_buscas  # noqa: E402


class BuscaDadosTests(unittest.TestCase):
    def test_paginas_esperadas_existem(self):
        for caso in json.loads((ROOT / "data/busca-casos.json").read_text(encoding="utf-8")):
            self.assertGreaterEqual(caso["ate"], 1)
            for slug in caso["espera"]:
                self.assertTrue((ROOT / f"{slug}.md").is_file(), f'{caso["consulta"]}: {slug}')

    def test_pentateuco_aponta_para_capitulos(self):
        for slug, termos in gb.ler_pentateuco().items():
            self.assertTrue((ROOT / f"{slug}.md").is_file(), slug)
            self.assertTrue(termos, slug)

    def test_trechos_cobrem_cada_questao_e_item(self):
        feitos = gb.ler_trechos()
        paginas = {gb.slug(p): gb.trechos_de(p) for p in gb.capitulos()}
        self.assertEqual(feitos.keys() - paginas.keys(), set())
        for slug, ancoras in paginas.items():
            # âncora que sobrou ou que falta: rodar gerar_buscas.py --gerar-trechos
            self.assertEqual(set(feitos.get(slug, {})), set(ancoras), slug)

    def test_trechos_leem_numero_e_romano(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.md"
            p.write_text("# X\n\n## q. 1\n\n1. A?\n\n## Da morte.\n\ntexto\n\n## item IV\n\nB\n", encoding="utf-8")
            self.assertEqual(gb.trechos_de(p), {"q-1": "1. A?", "item-iv": "B"})

    def test_limpar_deixa_o_termo_seguro_para_o_yaml(self):
        self.assertEqual(gb.limpar(['Lei: "do" retorno, já?', "carma", "Carma", " ", "além-túmulo"]),
                         ["lei do retorno já", "carma", "além-túmulo"])

    def test_gravar_preserva_o_resto_da_pagina(self):
        with tempfile.TemporaryDirectory() as d:
            raiz, antes = gb.ROOT, gb.PENTATEUCO
            gb.ROOT, gb.PENTATEUCO = Path(d), Path(d) / "p.json"
            try:
                p = Path(d) / "wiki/conceitos/x.md"
                p.parent.mkdir(parents=True)
                p.write_text("---\ntipo: conceito\n---\n\n# X\n\n---\nfim\n", encoding="utf-8")
                self.assertEqual(check_buscas([p])["count"], 1)
                gb.gravar({p: ["carma", "lei do retorno"]})
                texto = p.read_text(encoding="utf-8")
                self.assertEqual(texto, "---\ntipo: conceito\nbuscas: [carma, lei do retorno]\n---\n\n# X\n\n---\nfim\n")
                self.assertEqual(gb.ler_buscas(texto), ["carma", "lei do retorno"])
                self.assertEqual(check_buscas([p])["count"], 0)
            finally:
                gb.ROOT, gb.PENTATEUCO = raiz, antes


if __name__ == "__main__":
    unittest.main()
