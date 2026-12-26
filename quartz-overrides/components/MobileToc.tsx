// Componente local (não existe no Quartz upstream), copiado em build-time.
// Sumário das telas sem a coluna da esquerda (Indice.tsx): um <details> recolhido
// antes do texto e um botão flutuante que volta a ele de qualquer ponto da página —
// mediana de ~10 telas no celular, algumas com mais de 35.
// @ts-ignore: padrão Quartz para scripts inline — não devem virar módulos
import script from "./scripts/mobile.inline"
import style from "./styles/mobiletoc.scss"
import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"
import { classNames } from "../util/lang"
import { entradas } from "./Indice"

const MobileToc: QuartzComponent = ({ fileData, displayClass }: QuartzComponentProps) => {
  if (fileData.slug === "index") return null // a home já é um índice
  const entries = entradas(fileData)
  if (entries.length === 0) return null

  return (
    <div class={classNames(displayClass, "mobile-toc")}>
      <details id="sumario">
        <summary>
          Nesta página
          {/* as primeiras seções já dizem se a página serve a quem chegou */}
          <span>{entries.filter((e) => e.depth === 0).map((e) => e.text.replace(/\.$/, "")).join(" · ")}</span>
        </summary>
        <ul>
          {entries.map((e) => (
            <li key={e.slug} class={`depth-${e.depth}`}>
              <a href={`#${e.slug}`}>{e.text.replace(/\.$/, "")}</a>
            </li>
          ))}
        </ul>
      </details>
      <a href="#sumario" class="mobile-toc-fab" aria-label="Voltar ao sumário da página">
        ↑ Sumário
      </a>
    </div>
  )
}

MobileToc.css = style
MobileToc.afterDOMLoaded = script

export default (() => MobileToc) satisfies QuartzComponentConstructor
