"""`build_nt_index.py`: toda passagem listada existe no texto bíblico publicado."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from build_nt_index import BIBLIA, passagens  # noqa: E402


class PassagensTests(unittest.TestCase):
    refs = passagens()

    def test_versiculo_existe(self):
        for livro, itens in self.refs.items():
            for (cap, vers), (loc, _) in itens.items():
                texto = (BIBLIA / livro / f"{cap}.md").read_text(encoding="utf-8")
                self.assertIn(f"\n## {vers}\n", texto, f"{livro} {loc}")

    def test_formas_da_edicao(self):
        self.assertIn((3, 1), self.refs["joao"])          # "S. JOÃO", em maiúsculas
        self.assertIn((13, 1), self.refs["1-corintios"])  # "1ª Epístola aos Coríntios"
        self.assertIn((9, 9), self.refs["mateus"])        # errata da edição (4:9)
        self.assertEqual(self.refs["mateus"][(5, 3)][0], "5:3")


if __name__ == "__main__":
    unittest.main()
