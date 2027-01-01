// Motor da busca, sem DOM: usado por search.inline.ts no navegador e por
// scripts/testar_busca.mjs no deploy. Dois passos: o MiniSearch escolhe as páginas; dentro
// das melhores, a seção em que as palavras aparecem juntas decide a ordem e onde abrir.
// Títulos e seções bastam para começar; o texto chega depois, por grupo (`juntarTexto`).
// `buscas` são as palavras do leitor para cada página (campo `buscas:` do frontmatter,
// reunido por scripts/gerar_buscas.py); `trechos`, as de cada questão e item de Kardec.
import MiniSearch, { type SearchResult } from "minisearch"

export interface Pagina {
  title: string
  tags: string[]
}
export type Buscas = Record<string, string[]>
/** slug → âncora → buscas que a questão ou o item responde */
export type Trechos = Record<string, Record<string, string[]>>
/** slug → definição da página, com a citação de Kardec */
export type Respostas = Record<string, string>
/** [âncora, título]. A primeira de cada página é a abertura: ["", ""] */
export type Secao = [string, string]
export interface Achado {
  slug: string
  /** posição em `secoes[slug]`; 0 = abrir no começo da página */
  secao: number
}

/** Arquivos de texto, na ordem de importância para quem busca um assunto */
export const GRUPOS = ["estudos", "kardec", "biblia-e-pessoas", "obras"] as const
export function grupoDe(slug: string): (typeof GRUPOS)[number] {
  const secao = slug.split("/")[1]
  if (secao === "pentateuco") return "kardec"
  if (secao === "obras") return "obras"
  if (secao === "biblia" || secao === "personalidades") return "biblia-e-pessoas"
  return "estudos"
}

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

// Quem busca um assunto quer primeiro a página que o explica
const PESO_SECAO: Record<string, number> = {
  conceitos: 1.6,
  questoes: 1.6,
  aprofundamentos: 1.4,
  pentateuco: 1.2,
  biblia: 0.8,
}
// A consulta inteira no título, palavras vazias incluídas: "nosso lar", "o que é Deus"
const PESO_TITULO_IGUAL = 4
const PESO_TITULO_CONTEM = 1.5

// A frase do campo `buscas:` é o trecho ideal: foi escrita para ser achada
const PESO_FRASE = 1.4
// As de cada questão são muitas e mais genéricas: valem um pouco menos que as da página
const PESO_FRASE_TRECHO = 0.9
const PESO_SECOES = 1.5
// Quanto o melhor trecho pode aumentar a nota da página, e em quantas páginas procurá-lo
const PESO_TRECHO = 2
const PAGINAS_COM_TRECHO = 30
// "medo" casa com "medos" inteira; "reencarna" com "reencarnação", um pouco menos
const PESO_COMECO = 0.7

// Listas de links no pé da página: têm as palavras, mas não respondem
const SO_LINKS = /^(fontes|(paginas|conceitos|temas) relacionad[oa]s|ver tambem|referencias)\b/

const ROMANOS: [number, string][] = [[10, "x"], [9, "ix"], [5, "v"], [4, "iv"], [1, "i"]]
function romano(n: number): string {
  let r = ""
  for (const [v, s] of ROMANOS) for (; n >= v; n -= v) r += s
  return r
}
const OBRAS: [RegExp, string][] = [
  [/^(?:o )?(?:ese|evangelho(?: segundo o espiritismo)?) /, "evangelho-segundo-o-espiritismo"],
  [/^(?:a )?(?:gen|genese) /, "genese"],
  [/^(?:c i|ci|(?:o )?ceu e (?:o )?inferno) /, "ceu-e-inferno"],
  [/^(?:lm|(?:o )?livro dos mediuns) /, "livro-dos-mediuns"],
  [/^(?:(?:le|(?:o )?livro dos espiritos) )?(?:(?:q|questao) )?(?=\d+(?: ?[a-h])?$)/, "livro-dos-espiritos"],
]

/** "LE 150", "150", "ESE XVII, 4", "LM 230", "C&I 1ª parte, cap. VI, item 3" → a página e a âncora */
export function lerReferencia(consulta: string): { slug: string; ancora: string } | undefined {
  const s = palavras(consulta).join(" ")
  const obra = OBRAS.find(([re]) => re.test(s))
  if (!obra) return
  const pasta = `wiki/pentateuco/${obra[1]}/`
  const resto = s.replace(obra[0], "")
  if (obra[1] === "livro-dos-espiritos") return { slug: pasta, ancora: `q-${parseInt(resto)}` }
  if (obra[1] === "livro-dos-mediuns") {
    const n = resto.match(/^(?:.* item |item )?(\d+)$/)?.[1]
    return n ? { slug: pasta, ancora: `item-${n}` } : undefined
  }
  const m = resto.match(/^(?:(\d|i{1,2}) ?a? parte |parte (\d|i{1,2}) )?(?:cap(?:itulo)? )?(\d+|[ivx]+)(?: (?:item )?(\d+))?$/)
  if (!m) return
  const cap = /\d/.test(m[3]) ? romano(+m[3]) : m[3]
  const parte = (m[1] ?? m[2] ?? "").replace("ii", "2").replace("i", "1")
  if ((obra[1] === "ceu-e-inferno") !== (parte !== "")) return
  return {
    slug: `${pasta}${parte && `parte-${parte}-`}cap-${cap}`,
    ancora: m[4] ? `item-${m[4]}` : "",
  }
}

export function criarBusca(
  paginas: Record<string, Pagina>,
  buscas: Buscas = {},
  secoes: Record<string, Secao[]> = {},
  respostas: Respostas = {},
) {
  const slugs = Object.keys(paginas)
  const idDe = new Map(slugs.map((s, id) => [s, id]))
  const opcoes = { tokenize: palavras, processTerm: termo }
  const indice = new MiniSearch({ fields: ["title", "buscas", "tags", "secoes"], ...opcoes })
  const indiceTexto = new MiniSearch({ fields: ["content"], ...opcoes })
  const textos = new Map<string, string[]>()
  let trechos: Trechos = {}
  indice.addAll(
    slugs.map((s, id) => ({
      id,
      title: paginas[s].title ?? "",
      buscas: (buscas[s] ?? []).join(" "),
      tags: (paginas[s].tags ?? []).join(" "),
      // o assunto se repete em cada questão ("Duelo · questão 757", "Duelo · questão 758"): conta uma vez
      secoes: [...new Set((secoes[s] ?? []).map(([, t]) => t.split(" · ")[0]))].join(" "),
    })),
  )

  /** As buscas de cada questão e item; antes do texto do grupo "kardec", que as leva ao índice */
  function juntarTrechos(t: Trechos) {
    trechos = t
  }

  /** Texto de um grupo de páginas (slug → texto de cada seção) */
  function juntarTexto(grupo: Record<string, string[]>): Promise<void> {
    const novos = Object.keys(grupo).filter((s) => idDe.has(s) && !textos.has(s))
    for (const s of novos) textos.set(s, grupo[s])
    // em fatias, para não travar a tela do celular
    return indiceTexto.addAllAsync(
      novos.map((s) => ({ id: idDe.get(s), content: [...grupo[s], ...Object.values(trechos[s] ?? {}).flat()].join(" ") })),
      { chunkSize: 25 },
    )
  }

  const titulos = slugs.map((s) => ` ${palavras(paginas[s].title ?? "").join(" ")} `)

  // as frases do leitor ao pé da letra: em "pai nosso", "nosso" seria palavra vazia
  const literais = slugs.map((s) => (buscas[s] ?? []).map((f) => ` ${palavras(f).join(" ")} `).join("|"))

  const comeco = (t: string) => t.length > 3
  /** Uma palavra da consulta: em quantas páginas está e com que grafias do site ela casa */
  function conhecer(t: string) {
    const achar = (fuzzy: number | false) =>
      [indice, indiceTexto].flatMap((i) => i.search(t, { prefix: comeco(t), fuzzy }))
    let achados = achar(false)
    // tolerância só para a palavra que não existe no site: senão "medo" traria "modo"
    const errada = achados.length === 0 && t.length > 4
    if (errada) achados = achar(0.2)
    const n = new Set(achados.map((r) => r.id)).size
    const grafias = errada ? new Set(achados.flatMap((r) => r.terms)) : undefined
    return { t, errada, grafias, peso: Math.log(1 + slugs.length / (n + 1)) }
  }
  type Palavra = ReturnType<typeof conhecer>
  const casa = (p: Palavra, w: string) =>
    w === p.t ? 1 : p.grafias?.has(w) || (comeco(p.t) && w.startsWith(p.t)) ? PESO_COMECO : 0

  function pontuar(ps: Palavra[], filtro?: (slug: string) => boolean): Map<number, number> {
    const erradas = new Set(ps.filter((p) => p.errada).map((p) => p.t))
    const opcoes = {
      prefix: (t: string, i: number, todos: string[]) =>
        comeco(t) || (i === todos.length - 1 && t.length > 1),
      fuzzy: (t: string) => (erradas.has(t) ? 0.2 : false),
      boostDocument: (id: number) => PESO_SECAO[slugs[id].split("/")[1]] ?? 1,
      filter: filtro && ((r: SearchResult) => filtro(slugs[r.id])),
    }
    const consulta = ps.map((p) => p.t).join(" ")
    const boost = { title: 6, buscas: 4, tags: 2, secoes: PESO_SECOES }
    const soma = new Map<number, { nota: number; achou: Set<string> }>()
    for (const r of [
      ...indice.search(consulta, { ...opcoes, boost }),
      ...indiceTexto.search(consulta, opcoes),
    ]) {
      const x = soma.get(r.id) ?? { nota: 0, achou: new Set() }
      // o MiniSearch multiplica a nota pelo nº de palavras achadas; aqui isso é feito no total
      x.nota += r.score / (r.queryTerms.length || 1)
      r.queryTerms.forEach((q) => x.achou.add(q))
      soma.set(r.id, x)
    }
    // página com todas as palavras vale mais que a que repete uma só
    return new Map([...soma].map(([id, x]) => [id, (x.nota * x.achou.size ** 2) / ps.length]))
  }

  const cache = new Map<string, (string | null)[][]>()
  /** As palavras de cada seção, com o título na frente; null marca as vazias, que só contam distância */
  function palavrasDasSecoes(slug: string) {
    let r = cache.get(slug)
    if (!r) {
      const t = textos.get(slug)
      r = (secoes[slug] ?? []).map(([, titulo], i) => palavras(`${titulo} ${t?.[i] ?? ""}`).map(termo))
      if (t) cache.set(slug, r)
    }
    return r
  }

  const cacheTrechos = new Map<string, (string | null)[][][]>()
  /** As buscas de cada seção, na ordem de `secoes` */
  function frasesDasSecoes(slug: string) {
    let r = cacheTrechos.get(slug)
    if (!r) {
      const t = trechos[slug]
      r = t ? (secoes[slug] ?? []).map(([a]) => (t[a] ?? []).map((f) => palavras(f).map(termo))) : []
      if (t) cacheTrechos.set(slug, r)
    }
    return r
  }

  const frases = slugs.map((s) => [paginas[s].title ?? "", ...(buscas[s] ?? [])].map((f) => palavras(f).map(termo)))

  /** De 0 a 1: quanto do que foi pedido está na seção, e quão junto */
  function notaDaSecao(ws: (string | null)[], ps: Palavra[], total: number): number {
    const visto: number[] = ps.map(() => -1)
    const melhor: number[] = ps.map(() => 0)
    const lugares: [number, number][] = []
    ws.forEach((w, i) => {
      if (w === null) return
      ps.forEach((p, k) => {
        const c = casa(p, w)
        if (!c) return
        melhor[k] = Math.max(melhor[k], c)
        lugares.push([i, k])
      })
    })
    const presentes = melhor.filter(Boolean).length
    if (presentes === 0) return 0
    let janela = Infinity
    for (const [i, k] of lugares) {
      visto[k] = i
      const vistos = visto.filter((v) => v >= 0)
      if (vistos.length === presentes) janela = Math.min(janela, i - Math.min(...vistos) + 1)
    }
    const cobre = ps.reduce((s, p, k) => s + p.peso * melhor[k], 0) / total
    const junto = presentes > 1 ? Math.min(1, (presentes + 1) / janela) : 0.5
    return cobre ** 2 * (0.4 + 0.6 * junto)
  }

  function melhorSecao(slug: string, ps: Palavra[]): { secao: number; nota: number } {
    const total = ps.reduce((s, p) => s + p.peso, 0)
    const secs = secoes[slug] ?? []
    let r = { secao: 0, nota: 0 }
    const todas = palavrasDasSecoes(slug)
    const doLeitor = frasesDasSecoes(slug)
    todas.forEach((ws, i) => {
      // a abertura do capítulo é o sumário: tem todas as palavras e não responde a nada
      if (i === 0 && todas.length > 1 && slug.startsWith("wiki/pentateuco/")) return
      if (SO_LINKS.test(semAcento(secs[i][1]))) return
      const titulo = palavras(secs[i][1]).map(termo)
      const frase = Math.max(0, ...(doLeitor[i] ?? []).map((f) => notaDaSecao(f, ps, total)))
      const nota = Math.max(
        0.75 * notaDaSecao(ws, ps, total) + 0.25 * notaDaSecao(titulo, ps, total),
        PESO_FRASE_TRECHO * frase,
      )
      if (nota > r.nota) r = { secao: i, nota }
    })
    return r
  }

  /** Do mais ao menos relevante. `tag` restringe às páginas com aquele assunto. */
  function buscar(consulta: string, limite: number, tag?: string): Achado[] {
    const ps = [...new Set(termos(consulta))].map(conhecer)
    if (ps.length === 0) return []
    const filtro = tag ? (s: string) => (paginas[s].tags ?? []).includes(tag) : undefined
    const total = pontuar(ps, filtro)
    const literal = ` ${palavras(consulta).join(" ")} `
    const varias = literal.trim().includes(" ")
    for (const [id, p] of total) {
      if (titulos[id] === literal) total.set(id, p * PESO_TITULO_IGUAL)
      else if (titulos[id].includes(literal) || (varias && literais[id].includes(literal)))
        total.set(id, p * PESO_TITULO_CONTEM)
    }
    return [...total]
      .sort((a, b) => b[1] - a[1])
      .slice(0, Math.max(limite, PAGINAS_COM_TRECHO))
      .map(([id, nota]) => {
        const slug = slugs[id]
        const m = melhorSecao(slug, ps)
        const total = ps.reduce((s, p) => s + p.peso, 0)
        const frase = Math.max(...frases[id].map((f) => notaDaSecao(f, ps, total)))
        const trecho = Math.max(m.nota, PESO_FRASE * frase)
        const noTitulo = titulos[id].split(" ").map(termo)
        // a página inteira é sobre isso: começa do começo
        const inteira = ps.every((p) => noTitulo.some((w) => w !== null && casa(p, w)))
        return {
          slug,
          secao: inteira ? 0 : m.secao,
          nota: ps.length > 1 ? nota * (1 + PESO_TRECHO * trecho) : nota,
        }
      })
      .sort((a, b) => b.nota - a.nota)
      .slice(0, limite)
      .map(({ slug, secao }) => ({ slug, secao }))
  }

  function buscarTag(inicio: string, limite: number): Achado[] {
    const alvo = semAcento(inicio)
    return slugs
      .filter((s) => (paginas[s].tags ?? []).some((t) => semAcento(t).startsWith(alvo)))
      .slice(0, limite)
      .map((slug) => ({ slug, secao: 0 }))
  }

  /** A definição da página, quando a consulta é o assunto dela e não só o menciona */
  function resposta(consulta: string, slug: string): string | undefined {
    const texto = respostas[slug]
    if (!texto) return
    const ps = [...new Set(termos(consulta))].map(conhecer)
    const igual = (f: (string | null)[]) => {
      const ws = f.filter((w): w is string => w !== null)
      return ws.length > 0 && ps.every((p) => ws.some((w) => casa(p, w) === 1 || p.grafias?.has(w))) &&
        ws.every((w) => ps.some((p) => casa(p, w) === 1 || p.grafias?.has(w)))
    }
    return frases[idDe.get(slug)!].some(igual) ? texto : undefined
  }

  // título primeiro: é o nome do assunto; depois as buscas dos leitores
  const completar = [
    ...slugs.filter((s) => grupoDe(s) === "estudos").map((s) => paginas[s].title ?? ""),
    ...Object.values(buscas).flat(),
  ].map((frase) => ({ frase, alvo: palavras(frase).join(" ") }))

  /** Buscas que continuam o que foi digitado: "por que so" → "por que sofremos" */
  function sugerir(consulta: string, limite: number): string[] {
    const inicio = palavras(consulta).join(" ")
    if (inicio.length < 3) return []
    const achadas = new Map<string, { frase: string; ordem: number }>()
    for (const { frase, alvo } of completar) {
      const ordem = alvo.startsWith(inicio) ? 0 : alvo.includes(` ${inicio}`) ? 1 : 2
      if (ordem === 2 || alvo === inicio || achadas.has(alvo)) continue
      achadas.set(alvo, { frase, ordem })
    }
    return [...achadas.values()]
      .sort((a, b) => a.ordem - b.ordem || a.frase.length - b.frase.length)
      .slice(0, limite)
      .map((x) => x.frase)
  }

  /** A referência digitada, se existir no site */
  function referencia(consulta: string): Achado | undefined {
    const r = lerReferencia(consulta)
    if (!r) return
    // LE e LM numeram a obra inteira: a pasta basta, e a âncora diz o capítulo
    for (const slug of r.slug.endsWith("/") ? slugs.filter((s) => s.startsWith(r.slug)) : [r.slug]) {
      const secao = r.ancora ? (secoes[slug] ?? []).findIndex(([a]) => a === r.ancora) : 0
      if (idDe.has(slug) && secao >= 0) return { slug, secao }
    }
  }

  /** Diz se uma palavra do texto deve ser destacada para esta consulta */
  function destacador(consulta: string): (palavra: string) => boolean {
    const ps = [...new Set(termos(consulta))].map(conhecer)
    return (w) => palavras(w).some((x) => !VAZIAS.has(x) && ps.some((p) => casa(p, radical(x)) > 0))
  }

  return {
    juntarTrechos,
    juntarTexto,
    resposta,
    sugerir,
    buscar,
    buscarTag,
    referencia,
    destacador,
    /** O texto da seção; se a página abre direto num título, o primeiro que houver */
    texto(a: Achado): string {
      const t = textos.get(a.slug) ?? []
      return t[a.secao] || (a.secao === 0 && t.find(Boolean)) || ""
    },
    temTermos: (c: string) => termos(c).length > 0,
  }
}
