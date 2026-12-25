---
paths:
  - ".claude/skills/dreno/**"
---

# Invariantes do /dreno

- **Promover não bumpa `atualizado_em`.** Bumpar devolve a página à fila do Opus como `atualizado-apos-critica` → diferida de novo → rascunho de novo: moto-perpétuo. Travado em `tests/test_dreno.py`.
- **Slug ambíguo nunca promove** (bucket F), vale para `[ ]` **e** `[x]` do §11. Contar só `abertos`/`fechados` não basta: um `[x]` ambíguo somaria `fechados` em todas as homônimas e promoveria todas. Travado em `tests/test_dreno.py`.
- **Nada automescla.** Promover apaga do site o aviso `DraftNotice`, então espera revisão humana. O loop diário por launchd (`loop-diario.sh`) foi aposentado em 2026-12-25 sem nunca ter sido instalado: o `/dreno` manual dá conta. Quem for religar algo assim lê antes o histórico do git — o auto-merge do nível 0 tinha um guarda que falhava aberto.
