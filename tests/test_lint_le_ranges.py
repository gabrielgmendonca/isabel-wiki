"""`check_le_ranges`: intervalo de questões × limites reais dos capítulos do LE."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "lint" / "scripts"))

from lint_wiki import check_le_ranges  # noqa: E402


class LeRangesTests(unittest.TestCase):
    def n(self, linha: str) -> int:
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.md"
            p.write_text(linha, encoding="utf-8")
            return check_le_ranges([p])["count"]

    def test_fim_errado_e_invasao_do_capitulo_seguinte(self):
        self.assertEqual(self.n("Lei do Progresso (LE, q. 776–800)."), 1)
        self.assertEqual(self.n("Lei de justiça, amor e caridade (LE, q. 873-919)."), 1)

    def test_intervalos_corretos(self):
        for ok in ("Lei do Progresso (LE, q. 776–802).", "Da perfeição moral (LE, q. 893–919).",
                   "Reencarnação (LE, q. 166–222).",  # caps. IV e V inteiros
                   "Recorte (LE, q. 776–785).", "Mt 5:149–164, sem relação"):
            self.assertEqual(self.n(ok), 0, ok)


if __name__ == "__main__":
    unittest.main()
