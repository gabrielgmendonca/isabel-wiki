"""`check_site.py`: links internos do HTML construído."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from check_site import links_quebrados  # noqa: E402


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


if __name__ == "__main__":
    unittest.main()
