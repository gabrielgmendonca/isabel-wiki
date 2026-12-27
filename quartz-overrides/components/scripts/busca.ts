// Motor da busca, sem DOM: usado por search.inline.ts no navegador e por
// scripts/testar_busca.mjs no deploy. Os sinônimos vêm de data/sinonimos-busca.json.
import MiniSearch from "minisearch"

export interface Pagina {
  title: string
  content: string
  tags: string[]
}
export type Sinonimos = { quando: string[]; tambem: string }[]

export const semAcento = (s: string) =>
  s
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
const palavras = (s: string) => semAcento(s).split(/[^a-z0-9]+/).filter(Boolean)

const VAZIAS = new Set(
  palavras(`a o as os um uma uns umas de do da dos das em no na nos nas ao aos à às e ou se que
    quem qual quais como quando onde por porque pra para pela pelo pelas pelos com sem sobre
    é são foi ser era está estão existe existem há tem têm ter
    eu me meu minha meus minhas nos nosso nossa seu sua seus suas ele ela eles elas isso isto esse
    essa este esta mais mas já não fez faz fazer vai vão pode podem posso devo deve acontece
    q pq vc espiritismo espírita acredita diz fala explica significa`),
)

/** Só o plural: "médiuns" = "médium", "obsessões" = "obsessão", "morais" = "moral" */
function radical(p: string): string {
  if (p.length < 4 || !p.endsWith("s")) return p
  return p
    .replace(/(?:oes|aes)$/, "ao")
    .replace(/([aeou])is$/, "$1l")
    .replace(/ns$/, "m")
    .replace(/([rz])es$/, "$1")
    .replace(/s$/, "")
}
const termo = (p: string) => (VAZIAS.has(p) ? null : radical(p))
const termos = (s: string) => palavras(s).map(termo).filter((t): t is string => t !== null)

/** As palavras da consulta que vale destacar no texto, como foram digitadas */
export const palavrasParaDestacar = (consulta: string) =>
  consulta
    .split(/[^\p{L}\p{N}]+/u)
    .filter((p) => p && palavras(p).some((x) => !VAZIAS.has(x)))
    .join(" ")

// Quem busca um assunto quer primeiro a página que o explica
const PESO_SECAO: Record<string, number> = {
  conceitos: 1.6,
  questoes: 1.6,
  aprofundamentos: 1.4,
  pentateuco: 1.2,
  biblia: 0.8,
}
const PESO_SINONIMO = 0.8
// A consulta inteira no título, palavras vazias incluídas: "nosso lar", "o que é Deus"
const PESO_TITULO_IGUAL = 4
const PESO_TITULO_CONTEM = 1.5

export function criarBusca(paginas: Record<string, Pagina>, sinonimos: Sinonimos) {
  const slugs = Object.keys(paginas)
  const indice = new MiniSearch({
    fields: ["title", "tags", "content"],
    tokenize: palavras,
    processTerm: termo,
  })
  const docs = slugs.map((s, id) => ({
    id,
    title: paginas[s].title ?? "",
    tags: (paginas[s].tags ?? []).join(" "),
    content: paginas[s].content ?? "",
  }))
  // em fatias, para não travar a tela do celular
  const pronta = indice.addAllAsync(docs, { chunkSize: 25 })

  const titulos = slugs.map((s) => ` ${palavras(paginas[s].title ?? "").join(" ")} `)
  const regras = sinonimos.flatMap(({ quando, tambem }) =>
    quando.map((q) => ({ chave: ` ${termos(q).join(" ")} `, tambem })),
  )

  function pontuar(consulta: string, filtro?: (slug: string) => boolean): Map<number, number> {
    const ts = [...new Set(termos(consulta))]
    const pontos = new Map<number, number>()
    if (ts.length === 0) return pontos
    const existe = new Map(
      ts.map((t) => [t, indice.search(t, { prefix: t.length > 3, fuzzy: false }).length > 0]),
    )
    const achados = indice.search(ts.join(" "), {
      boost: { title: 6, tags: 2 },
      prefix: (t, i, todos) => t.length > 3 || (i === todos.length - 1 && t.length > 1),
      // tolerância só para a palavra que não existe no site: senão "medo" traria "modo"
      fuzzy: (t) => (t.length > 4 && !existe.get(t) ? 0.2 : false),
      boostDocument: (id) => PESO_SECAO[slugs[id as number].split("/")[1]] ?? 1,
      filter: filtro && ((r) => filtro(slugs[r.id])),
    })
    for (const r of achados) {
      // página com todas as palavras vale mais que a que repete uma só
      pontos.set(r.id, r.score * (new Set(r.queryTerms).size / ts.length))
    }
    return pontos
  }

  /** Slugs do mais ao menos relevante. `tag` restringe às páginas com aquele assunto. */
  function buscar(consulta: string, limite: number, tag?: string): string[] {
    const filtro = tag ? (s: string) => (paginas[s].tags ?? []).includes(tag) : undefined
    const total = pontuar(consulta, filtro)
    const frase = ` ${termos(consulta).join(" ")} `
    for (const extra of new Set(regras.filter((r) => frase.includes(r.chave)).map((r) => r.tambem))) {
      for (const [id, p] of pontuar(extra, filtro)) {
        total.set(id, (total.get(id) ?? 0) + PESO_SINONIMO * p)
      }
    }
    const literal = ` ${palavras(consulta).join(" ")} `
    for (const [id, p] of total) {
      if (titulos[id] === literal) total.set(id, p * PESO_TITULO_IGUAL)
      else if (titulos[id].includes(literal)) total.set(id, p * PESO_TITULO_CONTEM)
    }
    return [...total]
      .sort((a, b) => b[1] - a[1])
      .slice(0, limite)
      .map(([id]) => slugs[id])
  }

  function buscarTag(inicio: string, limite: number): string[] {
    const alvo = semAcento(inicio)
    return slugs
      .filter((s) => (paginas[s].tags ?? []).some((t) => semAcento(t).startsWith(alvo)))
      .slice(0, limite)
  }

  return { pronta, buscar, buscarTag, temTermos: (c: string) => termos(c).length > 0 }
}
