"""Decks em `slides/_arquivo/` ficam fora dos checks de slide.

`_arquivo/` guarda versões já apresentadas, congeladas como foram projetadas
(ex.: `slides/_arquivo/lei-de-destruicao-2026-11-05/`). Corrigir um deck
arquivado falsificaria o registro, então acusar algo nele é ruído: o mesmo
achado já aparece, quando ainda vale, no deck vivo.
"""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "lint" / "scripts"))

from lint_wiki import check_slide_overflow, check_slide_titulos  # noqa: E402

# Capa sem nome de parte e síntese longa: dispara os dois checks.
DECK = (
    "---\nmarp: true\ntheme: isabel\n---\n\n# Título\n\n---\n\n"
    "<!-- _class: section -->\n\n## Parte 1\n\n---\n\n"
    + "\n".join(f"- item longo número {i} " + "palavra " * 20 for i in range(12))
    + "\n"
)


class TestArquivoIgnorado(unittest.TestCase):
    def setUp(self):
        self._cwd = os.getcwd()
        self._tmp = tempfile.TemporaryDirectory()
        os.chdir(self._tmp.name)

    def tearDown(self):
        os.chdir(self._cwd)
        self._tmp.cleanup()

    def _escreve(self, rel: str) -> None:
        p = Path(rel)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(DECK, encoding="utf-8")

    def _paths(self, resultado: dict) -> set[str]:
        return {i.get("path", "") for i in resultado["items"]}

    def test_deck_vivo_e_checado(self):
        self._escreve("slides/tema/deck.md")
        for check in (check_slide_overflow, check_slide_titulos):
            with self.subTest(check=check.__name__):
                self.assertIn("slides/tema/deck.md", self._paths(check([])))

    def test_deck_arquivado_e_ignorado(self):
        self._escreve("slides/_arquivo/tema-2026-11-05/deck.md")
        for check in (check_slide_overflow, check_slide_titulos):
            with self.subTest(check=check.__name__):
                self.assertEqual(check([])["count"], 0)


if __name__ == "__main__":
    unittest.main()
