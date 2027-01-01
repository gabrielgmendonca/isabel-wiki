"""`gerar_posts.py`: o que barra um post antes de virar imagem."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from gerar_posts import AVISO, aspa_confere, erros_do_post, paginas_usadas, texto_fonte  # noqa: E402

POST = {
    "id": "x", "pagina": "wiki/conceitos/deus", "capa": "O que é Deus?", "chamada": "c", "convite": "c",
    "quadros": [{"titulo": "t", "citacao": "Deus é a inteligência suprema", "fonte": ["LE", "q. 1"], "credito": "LE, q. 1"}],
    "legenda": f"Oi. {AVISO}.",
}


class GerarPostsTests(unittest.TestCase):
    def test_lotes_do_repositorio_passam(self):
        for arq in sorted((ROOT / "instagram").glob("*/posts.json")):
            usadas = paginas_usadas(arq.parent)
            for post in json.loads(arq.read_text(encoding="utf-8"))["posts"]:
                with self.subTest(f"{arq.parent.name}/{post['id']}"):
                    self.assertEqual(erros_do_post(post, usadas), [])

    def test_aspa_com_corte(self):
        self.assertTrue(aspa_confere("um [...] três", "“um, dois, três”"))
        self.assertTrue(aspa_confere("diz: ‘vem.’", "diz: “vem.”"))
        self.assertFalse(aspa_confere("três [...] um", "um, dois, três"))
        self.assertFalse(aspa_confere("quatro", "um, dois, três"))

    def test_livro_de_raw_por_capitulo(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "l.md").write_text("## 1\n\n1 Um dia. 2 Outro dia.\n\n## 11\n\n1 Longe.\n", encoding="utf-8")
            self.assertTrue(aspa_confere("Um dia. Outro dia.", texto_fonte("l.md", "1", Path(d))))
            self.assertFalse(aspa_confere("Longe", texto_fonte("l.md", "1", Path(d))))
            self.assertIsNone(texto_fonte("l.md", "2", Path(d)))
            self.assertIsNone(texto_fonte("nada.md", "1", Path(d)))

    def _erros(self, usadas=None, status="ativo", bio="[[wiki/conceitos/deus|Deus]]", **troca):
        with tempfile.TemporaryDirectory() as d:
            raiz = Path(d)
            (raiz / "wiki/conceitos").mkdir(parents=True)
            (raiz / "wiki/conceitos/deus.md").write_text(f"---\nstatus: {status}\n---\n# Deus\n")
            (raiz / "wiki/instagram.md").write_text(bio)
            return " | ".join(erros_do_post(copy.deepcopy(POST) | troca, usadas or {}, raiz))

    def test_barra_cada_problema(self):
        self.assertEqual(self._erros(), "")
        q = POST["quadros"][0]
        self.assertIn("não está ativa", self._erros(status="rascunho"))
        self.assertIn("não existe", self._erros(pagina="wiki/conceitos/nada"))
        self.assertIn("falta o link", self._erros(bio=""))
        self.assertIn("já usada", self._erros(usadas={"wiki/conceitos/deus": "outro"}))
        self.assertIn("aviso de IA", self._erros(legenda="Oi."))
        self.assertIn("mais de 60", self._erros(capa="a" * 61))
        self.assertIn("não confere", self._erros(quadros=[q | {"citacao": "Deus é amor infinito"}]))
        aspa = {"titulo": "t", "texto": "Kardec diz “qualquer coisa”.", "credito": "LE"}
        self.assertIn("explicação com aspa", self._erros(quadros=[aspa]))
        self.assertEqual("", self._erros(quadros=[aspa | {"texto": "Deus é a causa de tudo."}]))
        self.assertIn("sem passagem", self._erros(quadros=[{k: v for k, v in q.items() if k != "fonte"}]))


if __name__ == "__main__":
    unittest.main()
