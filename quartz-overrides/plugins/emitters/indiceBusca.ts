// Substitui o ContentIndex do Quartz: o contentIndex.json (grafo e títulos da busca) sai sem
// o texto das páginas, e o texto sai por seção em static/busca/, para a busca abrir no trecho.
//   secoes.json      slug → [[âncora, título], …]; a 1ª é a abertura da página, sem âncora
//   texto-<grupo>.json   slug → [texto de cada seção, na mesma ordem]
import { Element, ElementContent, Root, RootContent } from "hast"
import { FullSlug, joinSegments } from "../../util/path"
import { QuartzEmitterPlugin } from "../types"
import { ContentIndex } from "./contentIndex"
import { write } from "./helpers"
import { GRUPOS, Secao, grupoDe } from "../../components/scripts/busca"

// sem espaço entre eles, "<td>fé</td><td>obras</td>" viraria "féobras"
const SEPARA = /^(p|li|td|th|br|div|blockquote|h[1-6]|dt|dd|figcaption)$/
const IGNORA = /^(svg|script|style|iframe)$/

function texto(no: RootContent | ElementContent): string {
  if (no.type === "text") return no.value
  if (no.type !== "element" || IGNORA.test(no.tagName)) return ""
  return no.children.map(texto).join("") + (SEPARA.test(no.tagName) ? " " : "")
}
const enxuto = (s: string) => s.replace(/\s+/g, " ").trim()

const NUMERADA = /^(q\. \d|item (\d|[IVX]+$))/

/** Título sem texto próprio passa ao que vem abaixo: "Pena de morte." + "q. 760" → "Pena de morte · questão 760" */
export function secoesDe(tree: Root): { secoes: Secao[]; textos: string[] } {
  const brutas: { ancora: string; titulo: string; partes: string[] }[] = [
    { ancora: "", titulo: "", partes: [] },
  ]
  for (const no of tree.children) {
    const el = no as Element
    if (no.type === "element" && /^h[1-6]$/.test(el.tagName) && el.properties.id) {
      // o h1 é o próprio título da página: não precisa ser repetido
      const titulo = el.tagName === "h1" ? "" : enxuto(texto(el))
      brutas.push({ ancora: String(el.properties.id), titulo, partes: [] })
    } else brutas[brutas.length - 1].partes.push(texto(no as RootContent))
  }
  const secoes: Secao[] = []
  const textos: string[] = []
  let assunto = ""
  let vazio = ""
  for (const { ancora, titulo, partes } of brutas) {
    const t = enxuto(partes.join(" "))
    const limpo = titulo.replace(/\.$/, "")
    if (NUMERADA.test(titulo)) {
      // o assunto vale para todas as questões até o próximo
      if (vazio) assunto = vazio
      const questao = titulo.replace(/^q\. /, "questão ")
      secoes.push([ancora, assunto ? `${assunto} · ${questao}` : questao])
    } else if (t === "" && ancora) {
      vazio = limpo
      continue
    } else {
      assunto = limpo
      secoes.push([ancora, vazio ? `${vazio} · ${limpo}` : limpo])
    }
    vazio = ""
    textos.push(t)
  }
  return { secoes, textos }
}

export const IndiceBusca: QuartzEmitterPlugin<Parameters<typeof ContentIndex>[0]> = (opts) => {
  const original = ContentIndex(opts)
  return {
    ...original,
    name: "IndiceBusca",
    async emit(ctx, content, resources) {
      const semTexto = content.map(([tree, file]) => {
        const copia = Object.assign(Object.create(Object.getPrototypeOf(file)), file)
        copia.data = { ...file.data, text: "" }
        return [tree, copia] as (typeof content)[number]
      })
      const emitidos = await original.emit(ctx, semTexto, resources)

      const secoes: Record<string, Secao[]> = {}
      const textos = Object.fromEntries(GRUPOS.map((g) => [g, {} as Record<string, string[]>]))
      for (const [tree, file] of content) {
        const slug = file.data.slug!
        const p = secoesDe(tree as Root)
        secoes[slug] = p.secoes
        textos[grupoDe(slug)][slug] = p.textos
      }
      const gravar = (nome: string, dados: unknown) =>
        write({
          ctx,
          content: JSON.stringify(dados),
          slug: joinSegments("static", "busca", nome) as FullSlug,
          ext: ".json",
        })
      emitidos.push(await gravar("secoes", secoes))
      for (const g of GRUPOS) emitidos.push(await gravar(`texto-${g}`, textos[g]))
      return emitidos
    },
  }
}
