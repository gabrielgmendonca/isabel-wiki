"""`check_site.py`: links internos e metadados do HTML construído."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from check_site import erros_descoberta, links_quebrados  # noqa: E402


class CheckSiteTests(unittest.TestCase):
    def test_resolve_relativo_absoluto_pasta_e_acento(self):
        with tempfile.TemporaryDirectory() as d:
            pub = Path(d)
            (pub / "wiki/a").mkdir(parents=True)
            (pub / "tags").mkdir()
            (pub / "wiki/a/index.html").write_text("")
            (pub / "tags/oração.html").write_text("")
            (pub / "index.html").write_text(
                '<a href="./wiki/a/">1</a><a class="x" href="/wiki/a">2</a>'
                '<a href="tags/ora%C3%A7%C3%A3o">3</a><a href="#topo">4</a><a href="https://x.org/y">5</a>'
                '<a href="./wiki/nada#q-1">6</a><a href="/isabel-wiki/wiki/a">7</a>')
            (pub / "wiki/a/b.html").write_text('<a href="../../index">1</a><a href="../nada">2</a>')
            self.assertEqual({k[0]: n for k, n in links_quebrados(pub).items()}, {"wiki/nada": 2, "isabel-wiki/wiki/a": 1})

    def _site(self, d: str, **troca: str) -> Path:
        pub, s = Path(d), "https://isabel.wiki.br"
        (pub / "wiki").mkdir()
        (pub / "tags").mkdir()
        pag = lambda u: f'<link rel="canonical" href="{u}"/><script type="application/ld+json">{{"@type":"Article","url":"{u}"}}</script>'
        arqs = {
            "index.html": pag(s + "/"),
            "wiki/prece.html": pag(s + "/wiki/prece"),
            "tags/prece.html": '<meta name="robots" content="noindex, follow"/>' + pag(s + "/tags/prece"),
            "404.html": "",
            "antiga.html": '<meta http-equiv="refresh" content="0; url=wiki/prece">',
            "robots.txt": f"Sitemap: {s}/sitemap.xml",
            "llms.txt": f"- [Prece]({s}/wiki/prece)",
        } | troca
        for nome, texto in arqs.items():
            (pub / nome).write_text(texto)
        return pub

    def test_metadados_em_ordem(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(erros_descoberta(self._site(d)), [])

    def test_noindex_so_nas_listas_por_assunto(self):
        s = "https://isabel.wiki.br"
        pag = lambda u: f'<link rel="canonical" href="{u}"/><script type="application/ld+json">{{"@type":"Article","url":"{u}"}}</script>'
        casos = {
            "tags/prece.html: noindex ausente": {"tags/prece.html": pag(s + "/tags/prece")},
            "wiki/prece.html: noindex indevido": {"wiki/prece.html": '<meta name="robots" content="noindex"/>' + pag(s + "/wiki/prece")},
        }
        for erro, troca in casos.items():
            with self.subTest(erro), tempfile.TemporaryDirectory() as d:
                self.assertEqual(erros_descoberta(self._site(d, **troca)), [erro])

    def test_metadados_errados_sao_acusados(self):
        casos = {
            "sem canônico": {"wiki/prece.html": "<p>oi</p>"},
            "canônico repetido": {"wiki/prece.html": '<link rel="canonical" href="https://isabel.wiki.br/"/>'},
            "json inválido": {"index.html": '<link rel="canonical" href="https://isabel.wiki.br/"/><script type="application/ld+json">{</script>'},
            "robots sem sitemap": {"robots.txt": "User-agent: *"},
            "llms com página inexistente": {"llms.txt": "- [X](https://isabel.wiki.br/wiki/nada)"},
        }
        for nome, troca in casos.items():
            with self.subTest(nome), tempfile.TemporaryDirectory() as d:
                self.assertTrue(erros_descoberta(self._site(d, **troca)))


if __name__ == "__main__":
    unittest.main()
