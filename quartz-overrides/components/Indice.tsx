// Componente local (não existe no Quartz upstream), copiado em build-time.
// O sumário da página, em dois lugares com as mesmas entradas: coluna à esquerda na
// tela larga (Indice) e <details> recolhido antes do texto nas demais (MobileToc.tsx).
// Substitui o TableOfContents do Quartz, que listava cada questão de Kardec ("q. 1",
// "q. 2"…) e escondia as seções do capítulo no meio delas.
import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"
import { classNames } from "../util/lang"

export function entradas(fileData: QuartzComponentProps["fileData"]) {
  const toc = fileData.toc ?? []
  // O `# H1` da página vira o título (ArticleTitle.tsx o remove do corpo), então a
  // âncora dele não existe: fora do sumário quando é a única entrada do nível 0.
  const topo = toc.filter((e) => e.depth === 0)
  const itens = topo.length === 1 && toc[0].depth === 0 ? toc.slice(1) : toc
  const secoes = itens.filter((e) => !/^(q\.|item) \d+$/.test(e.text))
  const lista = secoes.length >= 2 ? secoes : itens
  if (lista.length < 3 && lista === itens) return []
  const base = Math.min(...lista.map((e) => e.depth))
  return lista.map((e) => ({ ...e, depth: e.depth - base }))
}

const Indice: QuartzComponent = ({ fileData, displayClass }: QuartzComponentProps) => {
  if (fileData.slug === "index") return null
  const lista = entradas(fileData).filter((e) => e.depth < 2)
  if (lista.length === 0) return null
  return (
    <nav class={classNames(displayClass, "indice")} aria-label="Nesta página">
      <strong>Nesta página</strong>
      <ul>
        {lista.map((e) => (
          <li class={`depth-${e.depth}`}>
            <a href={`#${e.slug}`}>{e.text.replace(/\.$/, "")}</a>
          </li>
        ))}
      </ul>
    </nav>
  )
}

export default (() => Indice) satisfies QuartzComponentConstructor
