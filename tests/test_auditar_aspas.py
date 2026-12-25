"""Aspa de fora do Pentateuco × obra citada (`scripts/auditar_aspas.py`)."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from auditar_aspas import auditar, cobertura, fontes_da_citacao  # noqa: E402

FALSA = "esta frase foi inteiramente inventada e não consta de obra nenhuma"
MT5 = "Bem-aventurados os misericordiosos, porque eles alcançarão misericórdia"


class AuditarAspasTests(unittest.TestCase):
    def auditar(self, linha: str):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "pagina.md"
            p.write_text(linha, encoding="utf-8")
            return auditar([p])

    def nomes(self, cit: str) -> list[str]:
        return [p.stem for p in fontes_da_citacao(cit)]

    def test_aspa_inventada_e_acusada(self):
        for cit in ("(Emmanuel / Chico Xavier, *Pão Nosso*, cap. 1)", "(Mt 5:7)",
                    '(RE, fev/1859, "Os agêneres")', '(OPE, "Minha missão")'):
            achados, n = self.auditar(f'Diz: "{FALSA}" {cit}.')
            self.assertEqual((len(achados), n["conferidas"]), (1, 1), cit)

    def test_versiculo_real_passa_inclusive_em_blockquote_partido(self):
        self.assertEqual(self.auditar(f'"{MT5}" (Mt 5:7).')[0], [])
        self.assertEqual(self.auditar('> "Bem-aventurados os misericordiosos,\n> porque eles alcançarão misericórdia" (Mt 5:7)')[0], [])

    def test_obra_fora_de_raw_e_abstida(self):
        achados, n = self.auditar(f'"{FALSA}" (Fulano, *Obra Que Não Existe Aqui*, cap. 1).')
        self.assertEqual((achados, n["abstidas"]), ([], 1))

    def test_primeira_obra_nomeada_e_a_fonte(self):
        cit = "(Emmanuel / Chico Xavier, *Vinha de Luz*, cap. 175; cf. [[wiki/obras/caminho-verdade-e-vida|CVV]])"
        self.assertEqual(self.nomes(cit), ["vinha-de-luz"])

    def test_eco_biblico_nao_e_a_fonte(self):
        for cit in ("(cap. 5; cf. Mt 17:21)", "(3:10, citando Dt 27:26)", "(1 Pe 4:8, citado pelo texto)"):
            self.assertEqual(self.nomes(cit), [], cit)

    def test_pentateuco_fica_com_o_indice_reverso(self):
        self.assertEqual(self.nomes("(LE, q. 1)"), [])

    def test_elisao_exige_a_ordem(self):
        f = fontes_da_citacao("(Mt 5:7)")
        self.assertEqual(cobertura("Bem-aventurados os misericordiosos [...] alcançarão misericórdia", f), 1.0)
        self.assertLess(cobertura("alcançarão misericórdia [...] Bem-aventurados os pobres de espírito", f), 1.0)


if __name__ == "__main__":
    unittest.main()
