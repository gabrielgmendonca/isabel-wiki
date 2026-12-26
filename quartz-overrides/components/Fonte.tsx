// Componente local (não existe no Quartz upstream), copiado em build-time.
// Tela larga: lugar em que o texto original da referência aparece, ao lado da leitura.
// Preenchido por scripts/leitor.inline.ts; fica oculto em página sem referência.
import { QuartzComponent, QuartzComponentConstructor } from "./types"

const Fonte: QuartzComponent = () => (
  <section id="fonte" aria-label="Texto original da referência" aria-live="polite" hidden>
    <p class="fonte-rotulo">Texto original da referência</p>
    <div class="rolavel" id="fonte-corpo" tabIndex={0}></div>
    <button type="button" class="ha-mais" hidden>
      Há mais texto
    </button>
  </section>
)

export default (() => Fonte) satisfies QuartzComponentConstructor
