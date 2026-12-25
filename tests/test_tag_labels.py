"""Todo assunto com namespace tem rótulo legível no site (tagLabels.ts)."""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "lint" / "scripts"))

import lint_wiki  # noqa: E402


class TagLabelsTests(unittest.TestCase):
    def test_taxonomia_inteira_tem_rotulo(self):
        ts = (ROOT / "quartz-overrides/components/tagLabels.ts").read_text(encoding="utf-8")
        rotulos = set(re.findall(r'^\s*"([a-z]+/[a-z0-9-]+)":', ts, re.MULTILINE))
        validos = set(lint_wiki.FONTES_TO_OBRA.values())
        for nome in dir(lint_wiki):
            if re.fullmatch(r"VALID_[A-Z]+_TAGS", nome):
                validos |= set(getattr(lint_wiki, nome))
        self.assertGreater(len(validos), 40)
        self.assertEqual(validos - rotulos, set())


if __name__ == "__main__":
    unittest.main()
