// Componente local (não existe no Quartz upstream), copiado em build-time.
// O layout do Quartz só mostra o sumário na coluna direita do desktop (> 1200px);
// no celular as páginas da wiki — mediana de ~10 telas, algumas com mais de 35 —
// ficavam sem navegação interna. Aqui: um <details> recolhido antes do texto e um
// botão flutuante que volta a ele de qualquer ponto da página.
//
// Não reaproveita o TableOfContents "legacy" do Quartz porque ele usa id="toc" e
// data-for, os mesmos seletores do sumário do desktop: os dois na mesma página
// quebrariam o script de destaque da seção atual.
// @ts-ignore: padrão Quartz para scripts inline — não devem virar módulos
import script from "./scripts/mobile.inline"
import style from "./styles/mobiletoc.scss"
import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"
import { classNames } from "../util/lang"

const MobileToc: QuartzComponent = ({ fileData, displayClass }: QuartzComponentProps) => {
  if (fileData.slug === "index") return null // a home já é um índice
  const toc = fileData.toc ?? []
  // O `# H1` da página vira o título (ArticleTitle.tsx o remove do corpo), então a
  // âncora dele não existe: fora do sumário quando é a única entrada do nível 0.
  const top = toc.filter((e) => e.depth === 0)
  const hasTitle = top.length === 1 && toc[0].depth === 0
  const entries = hasTitle ? toc.slice(1) : toc
  if (entries.length < 3) return null
  const base = Math.min(...entries.map((e) => e.depth))

  return (
    <div class={classNames(displayClass, "mobile-toc")}>
      <details id="sumario">
        <summary>Nesta página</summary>
        <ul>
          {entries.map((e) => (
            <li key={e.slug} class={`depth-${e.depth - base}`}>
              <a href={`#${e.slug}`}>{e.text}</a>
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
