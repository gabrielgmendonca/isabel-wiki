// Componente local (não existe no Quartz upstream), copiado em build-time.
// Abertura dos capítulos em texto integral: tradução usada e, por script, o ponto
// da leitura e o botão de copiar com a referência (leitor.inline.ts lê os data-*).
// Também troca o rótulo das âncoras ("q. 93" → "Questão 93") na árvore da página;
// o `id` não muda, porque é para ele que as citações apontam.
import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"
import { classNames } from "../util/lang"
import { INTEGRAL } from "./origemTexto"

const Capitulo: QuartzComponent = ({ fileData, tree, displayClass }: QuartzComponentProps) => {
  const slug = fileData.slug ?? ""
  if (!INTEGRAL.test(slug)) return null
  for (const no of (tree as any).children ?? []) {
    const texto = no.tagName === "h2" && no.children?.[0]
    if (texto?.type !== "text") continue
    texto.value = texto.value.replace(/^q\. (?=\d+$)/, "Questão ").replace(/^item (?=(?:\d+|[IVX]+)$)/, "Item ")
  }
  const fm = (fileData.frontmatter ?? {}) as Record<string, any>
  const biblia = slug.startsWith("wiki/biblia/")
  const sigla = fm.sigla === "Genese" ? "Gênese" : fm.sigla
  // prefixo da referência: "LE, q. 93" · "LM, 2ª parte, cap. IV, item 74"
  const local = fm.secao ? `${sigla}, ${fm.secao}` : sigla === "LE" ? "LE" : `${sigla}, ${fm.parte ? `${fm.parte}ª parte, ` : ""}cap. ${fm.capitulo}`
  return (
    <p class={classNames(displayClass, "capitulo")} data-ref={biblia ? undefined : local}>
      Texto integral.{" "}
      <span class="credito">
        {biblia ? "Tradução Almeida Corrigida e Fiel" : `Tradução de ${fm.traducao}`}
      </span>
    </p>
  )
}

export default (() => Capitulo) satisfies QuartzComponentConstructor
