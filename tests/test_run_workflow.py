"""O executor do `/palestra` recusa resultado fora do schema.

Trava o bug do run de 2026-10-17: o agente inventou campos, nada casou, e o
estágio saiu zerado ("casos: 0/7 aprovados") sem erro nenhum.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXECUTOR = ROOT / ".claude/skills/palestra/scripts/run_workflow.mjs"
ARGS = {"seedPath": "wiki/conceitos/caridade.md", "seedTexto": "x", "modo": "rapido", "publico": "misto"}


@unittest.skipUnless(shutil.which("node"), "node não instalado")
class ExecutorTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        (self.dir / "args.json").write_text(json.dumps(ARGS), encoding="utf-8")
        self.estado = self.dir / "estado"

    def rodar(self, *extra):
        r = subprocess.run(
            ["node", str(EXECUTOR), "--repo", str(ROOT), "--args", str(self.dir / "args.json"), *extra],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def pendentes(self):
        return json.loads((self.estado / "pendentes.json").read_text(encoding="utf-8"))

    def gravar(self, arquivo, dado):
        texto = dado if isinstance(dado, str) else json.dumps(dado)
        (self.estado / "results" / f"{arquivo}.json").write_text(texto, encoding="utf-8")

    def test_stub_conclui(self):
        self.assertIn("CONCLUÍDO", self.rodar("--stub"))

    def test_schema_vai_dentro_do_prompt(self):
        self.rodar()
        termos = (self.estado / "prompts/termos.md").read_text(encoding="utf-8")
        self.assertIn("JSON Schema", termos)
        self.assertIn('"precisa_definir"', termos)

    def test_resultado_fora_do_schema_volta_a_pendente(self):
        self.rodar()
        self.gravar("termos", {"termos": [{"nome": "caridade", "definir": True}]})
        saida = self.rodar()
        self.assertIn("RECUSADO", saida)
        p = next(p for p in self.pendentes() if p["arquivo"] == "termos")
        self.assertTrue(any("precisa_definir" in e for e in p["erros"]))

    def test_enum_tipo_e_json_quebrado_sao_recusados(self):
        self.rodar()
        for ruim in ({"termos": "caridade"}, {"termos": [{"termo": "x", "precisa_definir": "sim", "justificativa": "y"}]}, "{nao é json"):
            self.gravar("termos", ruim)
            self.rodar()
            self.assertTrue(next(p for p in self.pendentes() if p["arquivo"] == "termos").get("erros"), ruim)

    def test_resultado_valido_avanca(self):
        self.rodar()
        self.gravar("termos", {"termos": [{"termo": "x", "precisa_definir": True, "justificativa": "y"}]})
        self.rodar()
        self.assertNotIn("termos", [p["arquivo"] for p in self.pendentes()])


if __name__ == "__main__":
    unittest.main()
