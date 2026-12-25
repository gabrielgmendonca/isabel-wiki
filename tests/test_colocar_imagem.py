"""Só imagem de licença livre e confirmada entra no deck."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "slides" / "scripts"))

from colocar_imagem import licenca_livre, slug  # noqa: E402


class LicencaTests(unittest.TestCase):
    def test_licencas(self):
        for lic, ok in (("Domínio público (PD-old)", True), ("CC BY-SA 4.0", True), ("CC0", True),
                        ("CC BY-NC 4.0", False), ("CC BY-ND 4.0", False), ("⚠ domínio público a confirmar", False),
                        ("© Museu", False), ("", False)):
            self.assertEqual(licenca_livre({"licenca": lic}), ok, lic)

    def test_nome_de_arquivo(self):
        self.assertEqual(slug("Doré Jesus e a mulher adúltera"), "dore-jesus-e-a-mulher-adultera")


if __name__ == "__main__":
    unittest.main()
