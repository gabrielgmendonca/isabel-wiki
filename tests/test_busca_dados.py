"""Dados da busca do site: os casos apontam para páginas que existem e os sinônimos têm forma válida."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def ler(nome: str) -> list[dict]:
    return json.loads((ROOT / "data" / nome).read_text(encoding="utf-8"))


class BuscaDadosTests(unittest.TestCase):
    def test_paginas_esperadas_existem(self):
        for caso in ler("busca-casos.json"):
            self.assertGreaterEqual(caso["ate"], 1)
            for slug in caso["espera"]:
                self.assertTrue((ROOT / f"{slug}.md").is_file(), f'{caso["consulta"]}: {slug}')

    def test_sinonimos(self):
        for regra in ler("sinonimos-busca.json"):
            self.assertEqual(set(regra), {"quando", "tambem"})
            self.assertTrue(regra["tambem"].strip())
            self.assertTrue(regra["quando"] and all(q.strip() for q in regra["quando"]))


if __name__ == "__main__":
    unittest.main()
