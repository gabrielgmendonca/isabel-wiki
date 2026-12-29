"""`gerar_llms.py`: nenhuma pasta nem página de estudo fica fora do `llms.txt`."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from gerar_llms import INDICES, SECOES, SITE, gerar  # noqa: E402


class GerarLlmsTests(unittest.TestCase):
    def test_toda_pasta_da_wiki_esta_no_indice(self):
        pastas = {p.relative_to(ROOT / "wiki").parts[0] for p in (ROOT / "wiki").glob("*/**/*.md")}
        fora = {p for p in pastas if p not in dict(SECOES) and f"{SITE}/wiki/{p}/)" not in INDICES}
        self.assertEqual(fora, set(), "pasta nova: incluir em SECOES ou INDICES de scripts/gerar_llms.py")

    def test_toda_pagina_de_estudo_esta_no_indice(self):
        texto = gerar(ROOT)
        for pasta, _ in SECOES:
            for p in (ROOT / "wiki" / pasta).rglob("*.md"):
                if p.stem == "index" or "\nindex: false\n" in p.read_text(encoding="utf-8"):
                    continue
                slug = p.relative_to(ROOT).with_suffix("").as_posix()
                self.assertIn(f"({SITE}/{slug})", texto)

    def test_rascunho_marcado_e_index_false_fora(self):
        with tempfile.TemporaryDirectory() as d:
            pasta = Path(d) / "wiki/conceitos/sub"
            pasta.mkdir(parents=True)
            (pasta / "a.md").write_text("---\nstatus: rascunho\n---\n# Prece\n")
            (pasta / "b.md").write_text("---\nstatus: ativo\nindex: false\n---\n# Oculta\n")
            texto = gerar(Path(d))
        self.assertIn(f"- [Prece]({SITE}/wiki/conceitos/sub/a) (rascunho)", texto)
        self.assertNotIn("Oculta", texto)


if __name__ == "__main__":
    unittest.main()
