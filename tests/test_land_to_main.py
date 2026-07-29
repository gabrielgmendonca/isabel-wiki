"""Testes do land-to-main.sh — o script que o /land usa para levar commits a main.

`unittest` puro, sem pytest: o CI (`lint-pr.yml`) roda `python3 -m unittest
discover -s tests` num runner sem dependências instaladas.

Cada teste monta um repositório de sandbox completo (origin bare + worktree de
`main` + worktree de feature), porque os invariantes aqui são todos sobre estado
de refs — não há como testá-los sem git de verdade.

Invariantes cobertos:

  1. **Push ANTES do delete.** `git branch -d` avalia a branch contra o
     *upstream* dela quando existe um, não contra HEAD. Uma branch criada com
     `git checkout -b X origin/main` (o que `claude -w` faz) tem upstream
     origin/main; com o push depois do delete, o teste rodava contra um
     origin/main velho, o -d recusava e cada land deixava branch órfã.
  2. **Falha de push preserva a branch.** O `die` sai antes do delete, então a
     branch sobrevive para a retomada.
  3. **Retomada é real.** O ff em main acontece antes do push, então a tentativa
     que morreu no push deixa AHEAD=0; sem o caminho de retomada o script caía
     no "nada a fazer" e o push nunca era refeito — o /land via exit 0 e
     reportava sucesso com origin dessincronizado.
  4. **`--dry-run` não empurra nem apaga.**
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "land-to-main.sh"


def git(*args: str, cwd: Path) -> str:
    """Roda git no sandbox e devolve stdout limpo."""
    out = subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=True,
        env=_env(),
    )
    return out.stdout.strip()


def _env() -> dict[str, str]:
    """Ambiente hermético: ignora ~/.gitconfig e a identidade da máquina."""
    env = dict(os.environ)
    env.update(
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_SYSTEM=os.devnull,
        GIT_AUTHOR_NAME="Teste",
        GIT_AUTHOR_EMAIL="teste@isabel.local",
        GIT_COMMITTER_NAME="Teste",
        GIT_COMMITTER_EMAIL="teste@isabel.local",
        # o script chama `git checkout --detach`; sem isto o advice polui stderr
        GIT_ADVICE="0",
    )
    return env


class LandToMainTest(unittest.TestCase):
    def setUp(self) -> None:
        self.sandbox = Path(tempfile.mkdtemp(prefix="land-test-"))
        self.origin = self.sandbox / "origin.git"
        self.main_wt = self.sandbox / "main-wt"
        self.feat_wt = self.sandbox / "feat"

        subprocess.run(
            ["git", "init", "-q", "--bare", "-b", "main", str(self.origin)],
            check=True, env=_env(),
        )
        subprocess.run(
            ["git", "init", "-q", "-b", "main", str(self.main_wt)],
            check=True, env=_env(),
        )
        (self.main_wt / "a.txt").write_text("base\n", encoding="utf-8")
        git("add", "a.txt", cwd=self.main_wt)
        git("commit", "-qm", "base", cwd=self.main_wt)
        git("remote", "add", "origin", str(self.origin), cwd=self.main_wt)
        git("push", "-q", "-u", "origin", "main", cwd=self.main_wt)
        # Branch a partir de origin/main: ganha upstream origin/main, como as
        # worktrees que o `claude -w` abre.
        git("worktree", "add", "-q", "-b", "feat", str(self.feat_wt), "origin/main",
            cwd=self.main_wt)

    def tearDown(self) -> None:
        shutil.rmtree(self.sandbox, ignore_errors=True)

    # helpers -----------------------------------------------------------------

    def commit_na_feature(self, nome: str = "b.txt") -> None:
        (self.feat_wt / nome).write_text("novo\n", encoding="utf-8")
        git("add", nome, cwd=self.feat_wt)
        git("commit", "-qm", f"feat: {nome}", cwd=self.feat_wt)

    def land(self, *flags: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(SCRIPT), *flags], cwd=self.feat_wt,
            capture_output=True, text=True, env=_env(),
        )

    def branches(self) -> list[str]:
        saida = git("branch", "--format=%(refname:short)", cwd=self.main_wt)
        return [b for b in saida.split("\n") if b]

    def sha(self, ref: str, *, cwd: Path | None = None) -> str:
        return git("rev-parse", ref, cwd=cwd or self.main_wt)

    def origin_ahead_de_main(self) -> None:
        """Simula alguém empurrando para origin/main pelas nossas costas."""
        outro = self.sandbox / "outro"
        subprocess.run(
            ["git", "clone", "-q", str(self.origin), str(outro)],
            check=True, env=_env(),
        )
        (outro / "c.txt").write_text("de outro\n", encoding="utf-8")
        git("add", "c.txt", cwd=outro)
        git("commit", "-qm", "outro: commit", cwd=outro)
        git("push", "-q", "origin", "main", cwd=outro)

    def bloqueia_push(self) -> None:
        """Recusa do lado do remote, como o ruleset "Protect main" faz com o CI.

        Diferente de `origin_ahead_de_main`, aqui a recusa NÃO move main nem
        origin/main — é exatamente o estado que a retomada precisa cobrir.
        """
        hook = self.origin / "hooks" / "pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        hook.chmod(0o755)

    def libera_push(self) -> None:
        (self.origin / "hooks" / "pre-receive").unlink()

    # testes ------------------------------------------------------------------

    def test_branch_com_upstream_origin_main_e_apagada(self) -> None:
        """Invariante 1: o push precisa vir antes do `git branch -d`.

        Se alguém reordenar os dois blocos, o -d recusa com "not yet merged to
        refs/remotes/origin/main" e a branch fica órfã — este teste pega.
        """
        self.assertEqual(
            "origin/main",
            git("rev-parse", "--abbrev-ref", "feat@{upstream}", cwd=self.feat_wt),
            "pré-condição do teste: a branch precisa ter upstream origin/main",
        )
        self.commit_na_feature()
        tip = self.sha("HEAD", cwd=self.feat_wt)

        r = self.land()

        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertNotIn("feat", self.branches(), "branch órfã: o -d recusou")
        self.assertEqual(tip, self.sha("refs/heads/main"))
        self.assertEqual(tip, self.sha("refs/remotes/origin/main"))
        self.assertEqual(tip, git("rev-parse", "main", cwd=self.origin))

    def test_falha_de_push_preserva_a_branch(self) -> None:
        """Invariante 2: o `die` do push sai antes do delete."""
        self.commit_na_feature()
        self.origin_ahead_de_main()

        r = self.land()

        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("push de main falhou", r.stderr)
        self.assertIn("feat", self.branches(), "a branch foi apagada apesar do push falho")

    def test_retomada_refaz_o_push_e_fecha_o_land(self) -> None:
        """Invariante 3: rodar de novo depois de um push falho não é no-op."""
        self.commit_na_feature()
        tip = self.sha("HEAD", cwd=self.feat_wt)
        self.bloqueia_push()
        self.assertEqual(1, self.land().returncode)
        # O ff já entrou em main; só o push ficou faltando.
        self.assertEqual(tip, self.sha("refs/heads/main"))
        self.assertNotEqual(tip, git("rev-parse", "main", cwd=self.origin))

        # Resolvido o motivo da recusa, rodar o script de novo: AHEAD é 0, mas
        # origin está atrás — sem a retomada, isto era "nada a fazer" + exit 0.
        self.libera_push()
        r = self.land()

        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("retomando no push", r.stdout)
        self.assertNotIn("nada a fazer", r.stdout)
        self.assertEqual(tip, git("rev-parse", "main", cwd=self.origin))
        self.assertNotIn("feat", self.branches())

    def test_nada_a_fazer_quando_origin_ja_esta_em_dia(self) -> None:
        """O contraponto do invariante 3: sem divergência, segue saindo cedo."""
        r = self.land()

        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("nada a fazer", r.stdout)
        self.assertIn("feat", self.branches())

    def test_main_atras_de_origin_nao_vira_push_recusado(self) -> None:
        """O outro contraponto: retomar é só quando main tem o que origin não tem.

        Com main local atrasado e nada a integrar, o certo é sair como antes —
        não tentar um push que o remote vai recusar.
        """
        self.origin_ahead_de_main()
        git("fetch", "-q", "origin", cwd=self.main_wt)

        r = self.land()

        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("nada a fazer", r.stdout)
        self.assertNotIn("retomando no push", r.stdout)

    def test_dry_run_nao_empurra_nem_apaga(self) -> None:
        """Invariante 4."""
        self.commit_na_feature()
        origin_antes = git("rev-parse", "main", cwd=self.origin)

        r = self.land("--dry-run")

        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("[dry-run]", r.stdout)
        self.assertEqual(origin_antes, git("rev-parse", "main", cwd=self.origin))
        self.assertIn("feat", self.branches())

    def test_keep_branch_empurra_mas_preserva_a_branch(self) -> None:
        self.commit_na_feature()
        tip = self.sha("HEAD", cwd=self.feat_wt)

        r = self.land("--keep-branch")

        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertEqual(tip, git("rev-parse", "main", cwd=self.origin))
        self.assertIn("feat", self.branches())

    def test_upstream_obsoleto_avisa_o_caminho_sem_force(self) -> None:
        """Resíduo conhecido: branch empurrada para PR (upstream origin/feat).

        O rebase deixa origin/feat obsoleto e o -d recusa mesmo com a branch
        mergeada em main. O aviso precisa apontar o `--unset-upstream`, porque o
        /land proíbe `git branch -D`.
        """
        self.commit_na_feature()
        git("push", "-q", "-u", "origin", "feat", cwd=self.feat_wt)
        # main anda, então o rebase reescreve o commit e origin/feat fica velho
        (self.main_wt / "d.txt").write_text("main andou\n", encoding="utf-8")
        git("add", "d.txt", cwd=self.main_wt)
        git("commit", "-qm", "main: andou", cwd=self.main_wt)
        git("push", "-q", "origin", "main", cwd=self.main_wt)

        r = self.land()

        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("feat", self.branches())
        self.assertIn("--unset-upstream", r.stderr)
        self.assertNotIn("branch -D", r.stderr, "o aviso não deve sugerir force")


if __name__ == "__main__":
    unittest.main()
