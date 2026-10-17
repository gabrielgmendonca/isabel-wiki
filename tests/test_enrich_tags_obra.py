"""enrich_tags_obra.py não deve tocar páginas geradas (Pentateuco/Bíblia)."""

import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import enrich_tags_obra as eto  # noqa: E402


def _page(d: Path, nome: str, tipo: str, fontes: str) -> Path:
    p = d / nome
    p.write_text(f"---\ntipo: {tipo}\nfontes: [{fontes}]\ntags: []\n---\n\n# X\n", encoding="utf-8")
    return p


class TestEnrichTagsObra(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_pagina_gerada_fica_intacta(self):
        for tipo in sorted(eto.TIPOS_GERADOS):
            p = _page(self.dir, f"{tipo}.md", tipo, "LE")
            antes = p.read_text(encoding="utf-8")
            self.assertFalse(eto.process_file(p), tipo)
            self.assertEqual(p.read_text(encoding="utf-8"), antes, tipo)

    def test_pagina_curada_recebe_tag_obra(self):
        p = _page(self.dir, "q.md", "questao", "LE, ESE")
        self.assertTrue(eto.process_file(p))
        self.assertIn("tags: [obra/le, obra/ese]", p.read_text(encoding="utf-8"))

    def test_wiki_pentateuco_real_e_toda_de_tipo_gerado(self):
        # Se publish_pentateuco.py passar a emitir outro tipo, o skip deixa de cobrir a pasta.
        paginas = sorted((RAIZ / "wiki" / "pentateuco").rglob("*.md"))
        self.assertTrue(paginas, "wiki/pentateuco/ deveria existir")
        for p in paginas:
            m = eto._frontmatter_field(p.read_text(encoding="utf-8").split("\n"), eto.TIPO_RE)
            self.assertTrue(m and m.group(1) in eto.TIPOS_GERADOS, str(p))


if __name__ == "__main__":
    unittest.main()
