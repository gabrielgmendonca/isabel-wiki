"""Testes do check `check_literal_quote_exists` (lint_wiki.py).

Detecta aspa literal atribuída a Kardec que não existe no locus citado
(padrão "citação fabricada", ROADMAP §5). As aspas reais são construídas a
partir do texto-fonte via `cite.literal_text` para não enrijecer o teste com
transcrição manual; lê `raw/` (mesmo contrato do cite.py), roda no CI.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "lint" / "scripts"))

from cite import literal_text  # noqa: E402
from lint_wiki import (  # noqa: E402
    _is_accepted_quote,
    check_literal_quote_exists,
    check_quote_fabricated,
    check_quote_misattributed,
)


def _words(sigla: str, ref: str) -> list[str]:
    """Palavras do texto literal de um locus (para montar aspas verbatim)."""
    text = literal_text(sigla, ref)
    assert text, f"locus de fixture não resolveu: ({sigla}, {ref})"
    return text.split()


class CheckLiteralQuoteExistsTests(unittest.TestCase):
    # Locus longo o bastante para fatiar fragmentos não-triviais.
    SIGLA, REF, CITE = "ESE", "cap. XVII, item 4", "(ESE, cap. XVII, item 4)"

    @classmethod
    def setUpClass(cls) -> None:
        cls.words = _words(cls.SIGLA, cls.REF)

    def run_check(self, body: str) -> list[dict]:
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "pagina.md"
            p.write_text(body, encoding="utf-8")
            return check_quote_fabricated([p])["items"] + check_literal_quote_exists([p])["items"]

    def verbatim(self, lo: int, hi: int) -> str:
        return " ".join(self.words[lo:hi])

    # ─── aspa real → sem finding ──────────────────────────────────────────────

    def test_real_quote_not_flagged(self) -> None:
        quote = self.verbatim(3, 14)  # trecho verbatim, ≥5 palavras
        out = self.run_check(f'Kardec ensina "{quote}" {self.CITE}.')
        self.assertEqual(out, [])

    def test_elision_fragments_in_order_not_flagged(self) -> None:
        # Dois trechos verbatim não-adjacentes, ligados por [...] na ordem original.
        quote = f"{self.verbatim(3, 9)} [...] {self.verbatim(15, 21)}"
        out = self.run_check(f'Conforme "{quote}" {self.CITE}.')
        self.assertEqual(out, [])

    # ─── aspa fabricada → finding ─────────────────────────────────────────────

    def test_fabricated_quote_flagged(self) -> None:
        fake = "esta frase foi inteiramente inventada e nao consta da obra em lugar nenhum"
        out = self.run_check(f'Kardec teria dito "{fake}" {self.CITE}.')
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["citation"], self.CITE)
        self.assertLess(out[0]["coverage"], 0.5)

    def test_reordered_real_words_not_flagged(self) -> None:
        # Trechos verbatim reais, mas em ordem invertida: cobertura fuzzy ainda
        # alinha cada metade → não é fabricação (o conteúdo existe na fonte).
        quote = f"{self.verbatim(15, 21)} [...] {self.verbatim(3, 9)}"
        out = self.run_check(f'Conforme "{quote}" {self.CITE}.')
        self.assertEqual(out, [])

    # ─── pisos e skips ────────────────────────────────────────────────────────

    def test_short_quote_ignored(self) -> None:
        # Abaixo do piso (≥30 chars / ≥5 palavras) — não é checada, mesmo fabricada.
        out = self.run_check(f'A "frase curta" {self.CITE}.')
        self.assertEqual(out, [])

    # ─── blockquote: o ponto cego do §12 Fase 3 ───────────────────────────────
    # Até 2026-07-13 o scan rodava `_strip_blockquotes` antes de casar, então
    # NENHUMA aspa em blockquote era verificada — justamente a forma em que a
    # transcrição literal de Kardec mais aparece na wiki (~490 casos). Estes
    # testes fixam o comportamento invertido.

    def test_fabricated_quote_in_blockquote_flagged(self) -> None:
        fake = "esta frase foi inteiramente inventada e nao consta da obra em lugar nenhum"
        out = self.run_check(f'> "{fake}" {self.CITE}')
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["classification"], "fabricated")
        self.assertEqual(out[0]["line"], 1)

    def test_real_quote_in_blockquote_not_flagged(self) -> None:
        out = self.run_check(f'> "{self.verbatim(3, 14)}" {self.CITE}')
        self.assertEqual(out, [])

    # Sigla em wikilink: `([[wiki/obras/…|ESE]], cap. …)` escondia a citação do
    # KARDEC_RE e a aspa passava sem conferência.
    CITE_WL = "([[wiki/obras/evangelho-segundo-o-espiritismo|ESE]], cap. XVII, item 4)"

    def test_fabricated_quote_with_wikilinked_sigla_flagged(self) -> None:
        fake = "esta frase foi inteiramente inventada e nao consta da obra em lugar nenhum"
        out = self.run_check(f'> "{fake}" {self.CITE_WL}')
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["classification"], "fabricated")
        self.assertEqual(out[0]["citation"], self.CITE)

    def test_real_quote_with_wikilinked_sigla_not_flagged(self) -> None:
        out = self.run_check(f'> "{self.verbatim(3, 14)}" {self.CITE_WL}')
        self.assertEqual(out, [])

    def test_quote_spanning_blockquote_lines_flagged(self) -> None:
        # Aspa que abre numa linha `>` e fecha na seguinte (transcrição
        # pergunta/resposta do LE): só casa porque `_logical_lines` junta o
        # parágrafo — o regex proíbe \n dentro da aspa. Linha = a de abertura.
        out = self.run_check(
            "Contexto.\n\n"
            '> "esta frase foi inteiramente inventada\n'
            f'> e nao consta da obra em lugar nenhum" {self.CITE}\n'
        )
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["classification"], "fabricated")
        self.assertEqual(out[0]["line"], 3)

    def test_quote_in_callout_flagged(self) -> None:
        # Callout é blockquote com marcador — aspa fabricada dentro dele conta.
        fake = "esta frase foi inteiramente inventada e nao consta da obra em lugar nenhum"
        out = self.run_check(f'> [!warning] Divergência\n> Kardec teria dito "{fake}" {self.CITE}')
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["classification"], "fabricated")

    def test_italic_quote_before_citation_flagged(self) -> None:
        # Ênfase entre a aspa e o parêntese: `*"…"* (LE, q. N)` — forma comum na
        # wiki, que o conector do regex não aceitava.
        fake = "esta frase foi inteiramente inventada e nao consta da obra em lugar nenhum"
        out = self.run_check(f'> *"{fake}"* {self.CITE}')
        self.assertEqual(len(out), 1)

    def test_blockquote_paragraphs_not_glued(self) -> None:
        # `>` vazio separa parágrafos: uma aspa aberta e não fechada num parágrafo
        # não pode "vazar" e capturar a citação do parágrafo seguinte.
        out = self.run_check(
            '> Ele disse: "abre aspas e nunca fecha\n'
            ">\n"
            f'> Outro parágrafo, com a aspa real "{self.verbatim(3, 14)}" {self.CITE}\n'
        )
        self.assertEqual(out, [])

    def test_inline_code_ignored(self) -> None:
        fake = "esta frase foi inteiramente inventada e nao consta da obra em lugar nenhum"
        out = self.run_check(f'Exemplo: `"{fake}" {self.CITE}`.')
        self.assertEqual(out, [])

    def test_invalid_locus_skipped(self) -> None:
        # Locus inexistente → literal_text=None → skip (check_citation_resolves cobre).
        fake = "esta frase foi inteiramente inventada e nao consta da obra em lugar nenhum"
        out = self.run_check(f'Kardec teria dito "{fake}" (LE, q. 99999).')
        self.assertEqual(out, [])

    def test_non_kardec_citation_ignored(self) -> None:
        # Aspa seguida de citação complementar (não-Pentateuco) → fora de escopo.
        fake = "esta frase foi inteiramente inventada e nao consta da obra em lugar nenhum"
        out = self.run_check(f'Texto "{fake}" (Léon Denis, *O Problema do Ser*, cap. IV).')
        self.assertEqual(out, [])


class CheckQuoteMisattributedTests(unittest.TestCase):
    """Classe 2 do §12 (aspa verbatim em OUTRO locus) e classe 1 (aspa que não
    existe na obra) são gate: `error` + hook desde 2026-12-25. `literal_quote_exists`
    fica com paráfrase e incerta (info)."""

    # Trecho verbatim do ESE cap. XVII, item 4, citado como item 3 — montado da
    # fonte para não enrijecer o teste. (O caso antigo, a máxima "Fora da caridade
    # não há salvação" em wikilink, deixou de ser flagrado quando o scan passou a
    # desembrulhar o alias: o FP vinha do caminho do link contado como texto.)
    LINE = (
        'Kardec ensina: "'
        + " ".join(_words("ESE", "cap. XVII, item 4")[3:24])
        + '" (ESE, cap. XVII, item 3).'
    )

    def _run(self, fn, body: str) -> dict:
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "pagina.md"
            p.write_text(body, encoding="utf-8")
            return fn([p])

    def test_misattributed_is_error_and_not_in_info(self) -> None:
        warn = self._run(check_quote_misattributed, self.LINE)
        self.assertEqual(warn["severity"], "error")
        self.assertEqual(warn["count"], 1)
        item = warn["items"][0]
        self.assertEqual(item["classification"], "misattributed")
        self.assertIn("item 4", item["suggested_locus"])
        # Não aparece no check info (a fatia misattributed saiu de lá).
        info = self._run(check_literal_quote_exists, self.LINE)
        self.assertEqual(info["count"], 0)

    def test_fabricated_is_error_and_not_in_the_others(self) -> None:
        fake = (
            '"esta frase foi inteiramente inventada e nao consta da obra em lugar '
            'nenhum" (ESE, cap. XV, item 10).'
        )
        self.assertEqual(self._run(check_quote_misattributed, fake)["count"], 0)
        self.assertEqual(self._run(check_literal_quote_exists, fake)["count"], 0)
        fab = self._run(check_quote_fabricated, fake)
        self.assertEqual((fab["severity"], fab["count"]), ("error", 1))

    def test_introducao_quote_cited_elsewhere_is_misattributed(self) -> None:
        # Sem a Introdução no índice reverso, esta aspa saía como fabricada.
        aspa = " ".join(_words("LE", "Introdução, item VI")[30:55])
        out = self._run(check_quote_misattributed, f'"{aspa}" (LE, q. 1).')
        self.assertEqual(out["count"], 1)
        self.assertIn("Introdução, item VI", out["items"][0]["suggested_locus"])
        ok = f'"{aspa}" (LE, Introdução, item VI).'
        self.assertEqual(self._run(check_quote_misattributed, ok)["count"], 0)


class AspasAceitasAllowlistTests(unittest.TestCase):
    """Allowlist data-driven de FPs (data/citacao-aspas-aceitas.json) — suprime
    mal-atribuição verificada à mão como correta no locus citado."""

    def test_known_fp_suppressed(self) -> None:
        item = {
            "path": "wiki/conceitos/parabola-do-bom-samaritano.md",
            "citation": "(ESE, cap. XV, item 10)",
            "quote": "[[...|Fora da caridade não há salvação]]",
        }
        self.assertTrue(_is_accepted_quote(item))

    def test_same_quote_other_page_not_suppressed(self) -> None:
        item = {
            "path": "wiki/conceitos/outra-pagina.md",
            "citation": "(ESE, cap. XV, item 10)",
            "quote": "Fora da caridade não há salvação",
        }
        self.assertFalse(_is_accepted_quote(item))

    def test_same_page_other_citation_not_suppressed(self) -> None:
        item = {
            "path": "wiki/conceitos/parabola-do-bom-samaritano.md",
            "citation": "(ESE, cap. XV, item 99)",
            "quote": "Fora da caridade não há salvação",
        }
        self.assertFalse(_is_accepted_quote(item))


if __name__ == "__main__":
    unittest.main()
