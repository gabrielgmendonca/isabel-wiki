"""`--include-pipeline`: o que os transforms do build podem quebrar sem o lint ver."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "lint" / "scripts"))
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "critica" / "scripts"))

from lint_wiki import check_alt_text, check_frontmatter, lint_pipeline  # noqa: E402


class PipelineTests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.c = Path(t.name)
        self.w("wiki/pentateuco/le/cap-i.md", "# Cap. I\n\n## q. 1\n\nTexto.\n")
        self.w("wiki/conceitos/index.md", "# Temas\n")

    def w(self, rel, texto):
        p = self.c / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(texto, encoding="utf-8")
        return p

    def achados(self, corpo):
        self.w("index.md", corpo)
        return [i["detail"].split(":")[0] for i in lint_pipeline(self.c)["items"]]

    def test_links_bons(self):
        self.assertEqual(self.achados(
            "[[wiki/pentateuco/le/cap-i#q. 1|LE]] [LE](wiki/pentateuco/le/cap-i#q-1) [[wiki/conceitos/|x]] `[[wiki/nada]]`"), [])

    def test_links_quebrados(self):
        self.assertEqual(self.achados("[[wiki/conceitos/nada|x]]"), ["link quebrado pelo build"])
        self.assertEqual(self.achados("[x](../wiki/conceitos/nada)"), ["link quebrado pelo build"])
        self.assertEqual(self.achados("[[wiki/pentateuco/le/cap-i#q. 99|LE]]"), ["âncora inexistente"])

    def test_marcacao_aninhada(self):
        self.assertIn("marcação aninhada", self.achados("[[wiki/conceitos/index|a [[wiki/conceitos/index]]]]"))

    def test_alt_text(self):
        p = self.w("wiki/x.md", '![](foto.png)\n![legenda](foto.png)\n![](https://youtu.be/abc)\n<iframe src="y"></iframe>\n')
        self.assertEqual(check_alt_text([p])["count"], 2)

    def test_revisao_humana_exige_data_passada(self):
        fm = "---\ntipo: conceito\nfontes: [LE]\ntags: [x]\natualizado_em: 2026-01-01\nstatus: ativo\nrevisao_humana: {}\n---\n"
        for valor, n in (("2026-01-02", 0), ("sim", 1), ("2999-01-01", 1)):
            self.assertEqual(check_frontmatter([self.w("wiki/y.md", fm.format(valor))])["count"], n, valor)


if __name__ == "__main__":
    unittest.main()
