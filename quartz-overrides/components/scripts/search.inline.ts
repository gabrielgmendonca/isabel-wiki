// Override de quartz/components/scripts/search.inline.ts (Quartz v4.4.0), copiado em
// build-time. Muda: (a) o índice só é baixado quando a busca abre, e o texto das páginas só
// quando se digita: títulos e seções respondem primeiro, o texto refina a lista ao chegar;
// (b) o motor é o de busca.ts (relevância, palavras do leitor, erro de digitação, trecho);
// (c) cada resultado abre na seção que responde; "LE 150" ou "ESE XVII, 4" leva ao ponto;
// (d) cada resultado diz de que seção do site é; (e) textos em português;
// (f) qualquer [data-busca] abre a busca; (g) sem espaço para a prévia, o cartão mostra o
// trecho (antes, só abaixo de 600px); (h) o destaque ignora acento e plural; (i) buscas que
// completam o que se digita; (j) a definição da página acima da lista, quando a busca é o assunto dela.
import { ContentDetails } from "../../plugins/emitters/contentIndex"
import { registerEscapeHandler, removeAllChildren } from "./util"
import { Achado, GRUPOS, Secao, criarBusca } from "./busca"
import { FullSlug, normalizeRelativeURLs, resolveRelative } from "../../util/path"
import { escapeHTML } from "../../util/escape"

interface Item {
  slug: FullSlug
  title: string
  /** título da seção em que abre, se não for o começo da página */
  trecho: string
  ancora: string
  content: string
  tags: string[]
  /** definição da página, com a citação */
  resposta?: string
}

// Can be expanded with things like "term" in the future
type SearchType = "basic" | "tags"
let searchType: SearchType = "basic"
let currentSearchTerm: string = ""
const SECOES: Record<string, string> = {
  questoes: "Pergunta",
  conceitos: "Tema",
  pentateuco: "Kardec na íntegra",
  biblia: "Novo Testamento",
  trilhas: "Trilha de estudo",
  obras: "Livro",
  personalidades: "Pessoa",
  aprofundamentos: "Estudo longo",
  sinteses: "Panorama",
  divergencias: "Divergência",
}
let data: { [key: FullSlug]: ContentDetails } = {}
let secoes: Record<string, Secao[]> = {}
let busca: ReturnType<typeof criarBusca> | undefined
let destaca: (palavra: string) => boolean = () => false
let pronto: Promise<void> | undefined
declare const pedirIndice: () => void
const baixar = (nome: string) =>
  fetch(`/static/${nome}.json`).then((r) => {
    if (!r.ok) throw new Error(`${nome}: ${r.status}`)
    return r.json()
  })
const garantirIndice = () => {
  pedirIndice()
  return (pronto ??= Promise.all([
    fetchData,
    // sem estes arquivos a busca ainda funciona, só com menos pistas
    baixar("busca/secoes").catch(() => ({})),
    baixar("buscas").catch(() => ({})),
    baixar("busca/respostas").catch(() => ({})),
  ]).then(([d, s, b, r]) => {
    data = d
    secoes = s
    busca = criarBusca(d, b, s, r)
  }))
}

// O texto das páginas: um pedido por grupo, uma vez por visita
let gruposFaltando = new Set<string>(GRUPOS)
const gruposPedidos = new Set<string>()
let aoChegarTexto: () => void = () => {}
function pedirTexto() {
  for (const g of GRUPOS) {
    if (gruposPedidos.has(g)) continue
    gruposPedidos.add(g)
    Promise.all([
      baixar(`busca/texto-${g}`),
      g === "kardec" ? baixar("buscas-trechos").catch(() => ({})) : undefined,
    ])
      .then(([texto, trechos]) => {
        if (trechos) busca!.juntarTrechos(trechos)
        return busca!.juntarTexto(texto)
      })
      .then(() => {
        gruposFaltando.delete(g)
        aoChegarTexto()
      })
      .catch(() => gruposPedidos.delete(g)) // sem rede: tenta de novo na próxima letra
  }
}

const p = new DOMParser()
const fetchContentCache: Map<FullSlug, Element[]> = new Map()
const PALAVRAS_DO_TRECHO = 45
const numSearchResults = 10
const numTagResults = 5

const PALAVRA = /[\p{L}\p{N}]+/gu

/** O pedaço do texto com mais palavras da consulta, com elas destacadas (HTML) */
function highlight(text: string, trim?: boolean) {
  let ws = text.split(/\s+/).filter((t) => t !== "")
  let antes = ""
  let depois = ""
  if (trim && ws.length > PALAVRAS_DO_TRECHO) {
    const marcas = ws.map((w) => (destaca(w) ? 1 : 0))
    let soma = marcas.slice(0, PALAVRAS_DO_TRECHO).reduce<number>((a, b) => a + b, 0)
    let melhor = soma
    let inicio = 0
    for (let i = 1; i + PALAVRAS_DO_TRECHO <= ws.length; i++) {
      soma += marcas[i + PALAVRAS_DO_TRECHO - 1] - marcas[i - 1]
      if (soma > melhor) [melhor, inicio] = [soma, i]
    }
    // a janela escolhida termina na última palavra achada: recua para dar contexto antes
    const primeira = marcas.indexOf(1, inicio)
    if (inicio > 0 && primeira >= 0) inicio = Math.max(0, Math.min(inicio, primeira - 8))
    const fim = inicio + PALAVRAS_DO_TRECHO
    if (inicio > 0) antes = "… "
    if (fim < ws.length) depois = " …"
    ws = ws.slice(inicio, fim)
  }
  const html = escapeHTML(ws.join(" ")).replace(/&[a-z0-9#]+;|[\p{L}\p{N}]+/gu, (w) =>
    !w.startsWith("&") && destaca(w) ? `<span class="highlight">${w}</span>` : w,
  )
  return antes + html + depois
}

function highlightHTML(el: HTMLElement) {
  const html = new DOMParser().parseFromString(el.innerHTML, "text/html")
  const nos: Text[] = []
  const passeio = html.createTreeWalker(html.body, NodeFilter.SHOW_TEXT)
  while (passeio.nextNode()) nos.push(passeio.currentNode as Text)
  for (const no of nos) {
    const texto = no.data
    const achadas = [...texto.matchAll(PALAVRA)].filter((m) => destaca(m[0]))
    if (achadas.length === 0) continue
    const novo = html.createDocumentFragment()
    let ate = 0
    for (const m of achadas) {
      novo.append(texto.slice(ate, m.index))
      const span = html.createElement("span")
      span.className = "highlight"
      span.textContent = m[0]
      novo.append(span)
      ate = m.index! + m[0].length
    }
    novo.append(texto.slice(ate))
    no.replaceWith(novo)
  }
  return html.body
}

document.addEventListener("nav", async (e: CustomEventMap["nav"]) => {
  const currentSlug = e.detail.url
  const container = document.getElementById("search-container")
  const sidebar = container?.closest(".sidebar") as HTMLElement
  const searchButton = document.getElementById("search-button")
  const searchBar = document.getElementById("search-bar") as HTMLInputElement | null
  const searchLayout = document.getElementById("search-layout")

  const appendLayout = (el: HTMLElement) => {
    if (searchLayout?.querySelector(`#${el.id}`) === null) {
      searchLayout?.appendChild(el)
    }
  }

  const enablePreview = searchLayout?.dataset?.preview === "true"
  let preview: HTMLDivElement | undefined = undefined
  let previewInner: HTMLDivElement | undefined = undefined
  const results = document.createElement("div")
  results.id = "results-container"
  appendLayout(results)
  // entre a caixa de busca e a lista
  document.getElementById("sugestoes")?.remove()
  const sugestoes = document.createElement("div")
  sugestoes.id = "sugestoes"
  sugestoes.setAttribute("role", "group")
  sugestoes.setAttribute("aria-label", "Completar a busca")
  searchLayout?.before(sugestoes)
  const mostrarSugestoes = (frases: string[]) =>
    sugestoes.replaceChildren(
      ...frases.map((frase) => {
        const b = document.createElement("button")
        b.type = "button"
        b.textContent = frase
        b.addEventListener("click", () => {
          searchBar!.value = frase
          searchBar!.focus()
          procurar()
        })
        return b
      }),
    )

  if (enablePreview) {
    preview = document.createElement("div")
    preview.id = "preview-container"
    appendLayout(preview)
  }

  function hideSearch() {
    container?.classList.remove("active")
    if (searchBar) {
      searchBar.value = "" // clear the input when we dismiss the search
    }
    if (sidebar) {
      sidebar.style.zIndex = "unset"
    }
    if (results) {
      removeAllChildren(results)
    }
    if (preview) {
      removeAllChildren(preview)
    }
    mostrarSugestoes([])
    if (searchLayout) {
      searchLayout.classList.remove("display-results")
    }

    searchType = "basic" // reset search type after closing

    searchButton?.focus()
  }

  function showSearch(searchTypeNew: SearchType) {
    searchType = searchTypeNew
    if (sidebar) {
      sidebar.style.zIndex = "1"
    }
    container?.classList.add("active")
    searchBar?.focus()
    garantirIndice()
  }

  let currentHover: HTMLInputElement | null = null

  async function shortcutHandler(e: HTMLElementEventMap["keydown"]) {
    if (e.key === "k" && (e.ctrlKey || e.metaKey) && !e.shiftKey) {
      e.preventDefault()
      const searchBarOpen = container?.classList.contains("active")
      searchBarOpen ? hideSearch() : showSearch("basic")
      return
    } else if (e.shiftKey && (e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      // Hotkey to open tag search
      e.preventDefault()
      const searchBarOpen = container?.classList.contains("active")
      searchBarOpen ? hideSearch() : showSearch("tags")

      // add "#" prefix for tag search
      if (searchBar) searchBar.value = "#"
      return
    }

    if (currentHover) {
      currentHover.classList.remove("focus")
    }

    // If search is active, then we will render the first result and display accordingly
    if (!container?.classList.contains("active")) return
    // numa sugestão, Enter e Tab são do próprio botão
    if (sugestoes.contains(document.activeElement)) return
    if (e.key === "Enter") {
      // If result has focus, navigate to that one, otherwise pick first result
      if (results?.contains(document.activeElement)) {
        const active = document.activeElement as HTMLInputElement
        if (active.classList.contains("no-match")) return
        await displayPreview(active)
        active.click()
      } else {
        const anchor = document.getElementsByClassName("result-card")[0] as HTMLInputElement | null
        if (!anchor || anchor?.classList.contains("no-match")) return
        await displayPreview(anchor)
        anchor.click()
      }
    } else if (e.key === "ArrowUp" || (e.shiftKey && e.key === "Tab")) {
      e.preventDefault()
      if (results?.contains(document.activeElement)) {
        // If an element in results-container already has focus, focus previous one
        const currentResult = currentHover
          ? currentHover
          : (document.activeElement as HTMLInputElement | null)
        const prevResult = currentResult?.previousElementSibling as HTMLInputElement | null
        currentResult?.classList.remove("focus")
        prevResult?.focus()
        if (prevResult) currentHover = prevResult
        await displayPreview(prevResult)
      }
    } else if (e.key === "ArrowDown" || e.key === "Tab") {
      e.preventDefault()
      // The results should already been focused, so we need to find the next one.
      // The activeElement is the search bar, so we need to find the first result and focus it.
      if (document.activeElement === searchBar || currentHover !== null) {
        const firstResult = currentHover
          ? currentHover
          : (document.getElementsByClassName("result-card")[0] as HTMLInputElement | null)
        const secondResult = firstResult?.nextElementSibling as HTMLInputElement | null
        firstResult?.classList.remove("focus")
        secondResult?.focus()
        if (secondResult) currentHover = secondResult
        await displayPreview(secondResult)
      }
    }
  }

  const formatForDisplay = (a: Achado): Item => {
    const slug = a.slug as FullSlug
    const [ancora, titulo] = secoes[slug]?.[a.secao] ?? ["", ""]
    return {
      slug,
      ancora,
      trecho: highlight(titulo),
      title: searchType === "tags" ? escapeHTML(data[slug].title) : highlight(data[slug].title ?? ""),
      content: highlight(busca!.texto(a), true),
      tags: highlightTags(currentSearchTerm, data[slug].tags),
    }
  }

  function highlightTags(term: string, tags: string[]) {
    if (!tags || searchType !== "tags") {
      return []
    }

    return tags
      .map((tag) => {
        if (tag.toLowerCase().includes(term.toLowerCase())) {
          return `<li><p class="match-tag">#${tag}</p></li>`
        } else {
          return `<li><p>#${tag}</p></li>`
        }
      })
      .slice(0, numTagResults)
  }

  function resolveUrl(slug: FullSlug): URL {
    return new URL(resolveRelative(currentSlug, slug), location.toString())
  }

  const resultToHTML = ({ slug, title, trecho, ancora, content, tags, resposta }: Item) => {
    const htmlTags = tags.length > 0 ? `<ul class="tags">${tags.join("")}</ul>` : ``
    const itemTile = document.createElement("a")
    itemTile.classList.add("result-card")
    itemTile.id = slug
    itemTile.href = resolveUrl(slug).toString() + (ancora && `#${ancora}`)
    itemTile.dataset.ancora = ancora
    const secao = SECOES[slug.split("/")[1]] ?? ""
    itemTile.classList.toggle("resposta", !!resposta)
    itemTile.innerHTML = `<small>${secao}</small><h3>${title}</h3>${trecho && `<p class="trecho">${trecho}</p>`}${htmlTags}${
      resposta
        ? `<p>${escapeHTML(resposta)}</p>`
        : enablePreview && preview && getComputedStyle(preview).display !== "none" ? "" : `<p>${content}</p>`
    }`
    itemTile.addEventListener("click", (event) => {
      if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return
      hideSearch()
    })

    const handler = (event: MouseEvent) => {
      if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return
      hideSearch()
    }

    async function onMouseEnter(ev: MouseEvent) {
      if (!ev.target) return
      const target = ev.target as HTMLInputElement
      await displayPreview(target)
    }

    itemTile.addEventListener("mouseenter", onMouseEnter)
    window.addCleanup(() => itemTile.removeEventListener("mouseenter", onMouseEnter))
    itemTile.addEventListener("click", handler)
    window.addCleanup(() => itemTile.removeEventListener("click", handler))

    return itemTile
  }

  async function displayResults(finalResults: Item[]) {
    if (!results) return

    removeAllChildren(results)
    if (finalResults.length === 0 && gruposFaltando.size > 0 && searchType === "basic") {
      results.innerHTML = `<p class="buscando">Procurando no texto das páginas…</p>`
    } else if (finalResults.length === 0) {
      results.innerHTML = `<a class="result-card no-match">
          <h3>Nada encontrado</h3>
          <p>Tente outras palavras, ou veja a lista em “Tudo o que há aqui”.</p>
      </a>`
    } else {
      results.append(...finalResults.map(resultToHTML))
    }

    if (finalResults.length === 0 && preview) {
      // no results, clear previous preview
      removeAllChildren(preview)
    } else {
      // focus on first result, then also dispatch preview immediately
      const firstChild = results.firstElementChild as HTMLElement
      firstChild.classList.add("focus")
      currentHover = firstChild as HTMLInputElement
      await displayPreview(firstChild)
    }
  }

  async function fetchContent(slug: FullSlug): Promise<Element[]> {
    if (fetchContentCache.has(slug)) {
      return fetchContentCache.get(slug) as Element[]
    }

    const targetUrl = resolveUrl(slug).toString()
    const contents = await fetch(targetUrl)
      .then((res) => res.text())
      .then((contents) => {
        if (contents === undefined) {
          throw new Error(`Could not fetch ${targetUrl}`)
        }
        const html = p.parseFromString(contents ?? "", "text/html")
        normalizeRelativeURLs(html, targetUrl)
        return [...html.getElementsByClassName("popover-hint")]
      })

    fetchContentCache.set(slug, contents)
    return contents
  }

  async function displayPreview(el: HTMLElement | null) {
    if (!searchLayout || !enablePreview || !el || !preview) return
    const slug = el.id as FullSlug
    const innerDiv = await fetchContent(slug).then((contents) =>
      contents.flatMap((el) => [...highlightHTML(el as HTMLElement).children]),
    )
    previewInner = document.createElement("div")
    previewInner.classList.add("preview-inner")
    previewInner.append(...innerDiv)
    preview.replaceChildren(previewInner)

    // no trecho achado; sem trecho, na primeira palavra destacada
    const alvo = el.dataset.ancora
      ? preview.querySelector(`#${CSS.escape(el.dataset.ancora)}`)
      : preview.querySelector(".highlight")
    alvo?.scrollIntoView({ block: "start" })
  }

  // A lista só se refaz sozinha enquanto a pessoa não começou a usá-la
  let mexeu = false
  const marcarUso = () => (mexeu = true)
  const usos = ["pointermove", "pointerdown", "touchstart", "wheel", "focusin"]
  usos.forEach((u) => results.addEventListener(u, marcarUso, { passive: true }))

  let espera: number | undefined
  function onType() {
    mexeu = false
    window.clearTimeout(espera)
    espera = window.setTimeout(procurar, 120)
  }

  async function procurar() {
    if (!searchLayout || !searchBar) return
    const digitado = searchBar.value
    if (!busca && digitado !== "") {
      searchLayout.classList.add("display-results")
      results.innerHTML = `<p class="buscando">Preparando a busca…</p>`
    }
    await garantirIndice()
    if (!busca) return
    if (searchBar.value !== digitado) return // já digitou mais: vale a última
    currentSearchTerm = digitado
    searchLayout.classList.toggle("display-results", digitado !== "")
    if (digitado === "") return mostrarSugestoes([])
    pedirTexto()
    mostrarSugestoes(digitado.startsWith("#") || busca.referencia(digitado) ? [] : busca.sugerir(digitado, 4))
    searchType = digitado.startsWith("#") ? "tags" : "basic"

    let achados: Achado[]
    let consulta = digitado
    if (searchType === "tags") {
      // "#assunto" lista as páginas do assunto; "#assunto palavras" busca só entre elas
      const [, tag, resto] = digitado.match(/^#\s*(\S*)\s*(.*)$/)!
      if (resto) {
        searchType = "basic"
        consulta = resto
        achados = busca.buscar(resto, numSearchResults, tag)
      } else {
        consulta = tag
        achados = tag ? busca.buscarTag(tag, numSearchResults) : []
      }
    } else {
      achados = busca.buscar(consulta, numSearchResults)
    }
    currentSearchTerm = consulta
    const referencia = searchType === "basic" ? busca.referencia(consulta) : undefined
    if (!referencia && searchType === "basic" && !busca.temTermos(consulta)) {
      removeAllChildren(results)
      if (preview) removeAllChildren(preview)
      results.innerHTML = `<p class="buscando">Continue escrevendo…</p>`
      return
    }
    // numa referência não há palavra a destacar: "LE" marcaria "le" em todo canto
    destaca = referencia ? () => false : busca.destacador(consulta)
    if (referencia) {
      achados = [referencia, ...achados.filter((a) => a.slug !== referencia.slug)]
    }
    const itens = achados.map(formatForDisplay)
    if (!referencia && searchType === "basic" && achados.length > 0) {
      const resposta = busca.resposta(consulta, achados[0].slug)
      // a definição é o começo da página: abrir lá, não na seção
      if (resposta) itens[0] = { ...itens[0], resposta, ancora: "", trecho: "" }
    }
    await displayResults(itens)
  }

  aoChegarTexto = () => {
    if (mexeu || !searchBar?.value || !container?.classList.contains("active")) return
    // seta para baixo já leva o foco para a lista
    if (results.contains(document.activeElement)) return
    procurar()
  }

  document.addEventListener("keydown", shortcutHandler)
  window.addCleanup(() => document.removeEventListener("keydown", shortcutHandler))
  window.addCleanup(() => window.clearTimeout(espera))
  const abrir = () => showSearch("basic")
  const botoes = document.querySelectorAll("#search-button, [data-busca]")
  botoes.forEach((b) => b.addEventListener("click", abrir))
  window.addCleanup(() => botoes.forEach((b) => b.removeEventListener("click", abrir)))
  searchBar?.addEventListener("input", onType)
  window.addCleanup(() => searchBar?.removeEventListener("input", onType))

  registerEscapeHandler(container, hideSearch)

  const grafo = document.getElementById("graph-container")
  if (grafo) {
    const io = new IntersectionObserver((es) => es.some((x) => x.isIntersecting) && pedirIndice())
    io.observe(grafo)
    window.addCleanup(() => io.disconnect())
  }
})
