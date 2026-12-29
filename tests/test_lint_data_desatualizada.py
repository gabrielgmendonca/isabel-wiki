"""Lint `data_desatualizada`: texto novo com a data velha."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".claude/skills/lint/scripts"))

from lint_wiki import check_data_desatualizada  # noqa: E402

NOVO = "Um parágrafo inteiramente novo, com palavras bastantes para contar como mudança real de conteúdo da página."


def pagina(data: str, corpo: str, status: str = "ativo") -> str:
    return f"---\natualizado_em: {data}\nstatus: {status}\n---\n# Prece\n\n{corpo}\n"


class DataDesatualizadaTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.raiz = Path(tmp.name)
        self.p = self.raiz / "wiki/conceitos/prece.md"
        self.p.parent.mkdir(parents=True)
        self.p.write_text(pagina("2026-01-01", "Texto antigo com [[wiki/conceitos/fe|fé]]."), encoding="utf-8")
        self.git("init", "-q")
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
                       cwd=self.raiz, check=True, capture_output=True)

    def n(self, texto: str) -> int:
        self.p.write_text(texto, encoding="utf-8")
        return check_data_desatualizada([self.p])["count"]

    def test_acusa_antes_e_depois_do_commit(self):
        self.assertEqual(self.n(pagina("2026-01-01", NOVO)), 1)
        self.git("commit", "-qam", "muda")
        self.assertEqual(check_data_desatualizada([self.p])["count"], 1)

    def test_nao_acusa(self):
        self.assertEqual(self.n(pagina("2026-02-01", NOVO)), 0, "data avançou")
        self.assertEqual(self.n(pagina(date.today().isoformat(), NOVO)), 0, "data de hoje")
        self.assertEqual(self.n(pagina("2026-01-01", "Texto antigo, com [[wiki/conceitos/leis-morais/index|fé]]!")), 0, "conserto")
        self.assertEqual(self.n(pagina("2026-01-01", "Texto antigo com [[wiki/conceitos/fe|fé]].", "rascunho")), 0, "só frontmatter")

    def test_sem_origin_main_nao_acusa(self):
        self.git("update-ref", "-d", "refs/remotes/origin/main")
        self.assertEqual(self.n(pagina("2026-01-01", NOVO)), 0)


if __name__ == "__main__":
    unittest.main()
