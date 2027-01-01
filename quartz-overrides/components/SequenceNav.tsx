// Componente local (não existe no Quartz upstream), copiado em build-time.
// Nos passos de uma trilha e nos capítulos dos livros em texto integral, mostra
// onde o leitor está e leva ao seguinte; antes era preciso voltar ao índice a cada
// página. O campo `sequencias` é injetado por scripts/prepare_reader.py.
import { FullSlug, resolveRelative } from "../util/path"
import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"
import { classNames } from "../util/lang"

type Link = { slug: string; titulo: string }
type Step = {
  origem: Link
  unidade: "passo" | "capítulo"
  numero: number
  total: number
  anterior: Link | null
  proximo: Link | null
}

const SequenceNav: QuartzComponent = ({ fileData, displayClass }: QuartzComponentProps) => {
  const steps = (fileData.frontmatter?.sequencias ?? []) as Step[]
  if (steps.length === 0) return null
  const href = (l: Link) => resolveRelative(fileData.slug!, l.slug as FullSlug)
  return (
    <div class={classNames(displayClass, "seq-navs")}>
      {steps.map((s) => (
        <nav class="seq-nav" aria-label={`Continuar em ${s.origem.titulo}`}>
          <p>
            {s.unidade === "passo" && "Trilha "}
            <a href={href(s.origem)}>{s.origem.titulo}</a>
            {/* Introdução, Prolegômenos e Conclusão entram na sequência, mas não são capítulo */}
            {s.numero > 0 && ` · ${s.unidade} ${s.numero} de ${s.total}`}
          </p>
          <div>
            {s.anterior && (
              <a class="prev" href={href(s.anterior)}>
                <small>← Anterior</small>
                {s.anterior.titulo}
              </a>
            )}
            <a class="next" href={href(s.proximo ?? s.origem)}>
              <small>{s.proximo ? "Continuar →" : "Fim →"}</small>
              {s.proximo ? s.proximo.titulo : `Voltar a ${s.origem.titulo}`}
            </a>
          </div>
        </nav>
      ))}
    </div>
  )
}

SequenceNav.css = `
.seq-nav {
  margin: 1.5rem 0;
}
.seq-nav > p {
  margin: 0 0 0.5rem;
  color: var(--fg-meta);
}
.seq-nav > div {
  display: flex;
  gap: 0.75rem;
}
.seq-nav > div > a {
  flex: 1 1 0;
  min-width: 0;
  padding: 0.75rem 1rem;
  border: 1px solid var(--lightgray);
  border-radius: 6px;
}
.seq-nav > div > a:hover {
  border-color: var(--secondary);
}
.seq-nav > div > a.next {
  text-align: right;
}
.seq-nav small {
  display: block;
  color: var(--fg-meta);
  font-weight: 400;
}
`

export default (() => SequenceNav) satisfies QuartzComponentConstructor
