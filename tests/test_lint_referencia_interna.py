"""Testes do check `check_referencia_interna` (lint_wiki.py)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/lint/scripts"))
from lint_wiki import check_referencia_interna  # noqa: E402


def achados(corpo: str) -> list[dict]:
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "pagina.md"
        p.write_text("---\ntipo: conceito\n---\n" + corpo, encoding="utf-8")
        return check_referencia_interna([p])["items"]


class TestReferenciaInterna(unittest.TestCase):
    def test_acusa_bastidor(self):
        for t in ("Na busca feita em `raw/`, nada.", "não estão em raw/ ainda",
                  "candidata a `/ingest`", "sai de `scripts/x.py`", "ver ROADMAP"):
            self.assertEqual(len(achados(t)), 1, t)

    def test_linha_correta(self):
        self.assertEqual(achados("ok\n\nem `raw/`\n")[0]["line"], 6)

    def test_nao_acusa(self):
        for t in ("Edição: [[raw/kardec/pentateuco/genese]].", "<!-- gerado por scripts/x.py -->",
                  "[a](https://x.org/raw/y)", "https://x.org/scripts/y", "na palestra e/ou slides",
                  "[[raw/a/b|raw/a/]]"):
            self.assertEqual(achados(t), [], t)


if __name__ == "__main__":
    unittest.main()
