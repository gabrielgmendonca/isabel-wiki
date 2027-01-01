// Leitura: gaveta (letra e fontes), texto original das referências ao lado do texto,
// ponto da leitura nos livros, copiar com a referência e "continue de onde parou".
import { FullSlug, normalizeRelativeURLs, resolveRelative } from "../../util/path"

type Ponto = { slug: string; ancora: string; livro: string; onde: string; em: number }
const PONTOS = "leitura"
const raiz = document.documentElement
const $ = <T extends HTMLElement>(s: string, em: ParentNode = document) => em.querySelector<T>(s)
const guardar = (k: string, v: string) => {
  try {
    localStorage.setItem(k, v)
  } catch {}
}
const pontos = (): Record<string, Ponto> => {
  try {
    return JSON.parse(localStorage.getItem(PONTOS) ?? "{}")
  } catch {
    return {}
  }
}
const cria = <K extends keyof HTMLElementTagNameMap>(tag: K, classe = "", texto = "") => {
  const el = document.createElement(tag)
  if (classe) el.className = classe
  if (texto) el.textContent = texto
  return el
}

// ── texto original ────────────────────────────────────────────────────────
const paginas = new Map<string, Promise<Document>>()
const baixar = (url: string) => {
  if (!paginas.has(url)) {
    const pedido = fetch(url).then(async (r) => {
      if (!r.ok) throw new Error(`${r.status}`)
      const doc = new DOMParser().parseFromString(await r.text(), "text/html")
      normalizeRelativeURLs(doc, url)
      return doc
    })
    pedido.catch(() => paginas.delete(url)) // falha de rede não fica guardada
    paginas.set(url, pedido)
  }
  return paginas.get(url)!
}

/** número da âncora: "#q-93", "#item-7", "#42" (versículo) */
const partes = (ancora: string) => ancora.match(/^((?:q|item)-)?(\d+)$/)

/** o trecho sob a âncora; "42–44" na referência traz também os seguintes, até onde o
 * capítulo for. `pedido` é o fim citado: maior que `fim` quando a faixa passa do capítulo */
function trecho(doc: Document, ancora: string, texto: string): { nos: HTMLElement[]; fim: number; pedido: number } {
  const [, prefixo = "", num] = partes(ancora) ?? []
  const inicio = Number(num)
  const ate = texto.match(new RegExp(`(?:^|\\D)${inicio}\\s*[–-]\\s*(\\d+)`))
  const fim = ate && Number(ate[1]) > inicio ? Number(ate[1]) : inicio
  const nos: HTMLElement[] = []
  let ultimo = inicio
  for (let n = inicio; n <= fim; n++) {
    const h = doc.getElementById(prefixo + n)
    if (!h) continue // o LE salta o nº 1011; fora do capítulo, não há o que mostrar
    ultimo = n
    if (fim > inicio) nos.push(cria("h4", "", h.textContent ?? ""))
    for (let e = h.nextElementSibling; e && e.tagName !== "H2"; e = e.nextElementSibling) {
      const c = e.cloneNode(true) as HTMLElement
      c.removeAttribute("id")
      c.querySelectorAll("[id]").forEach((x) => x.removeAttribute("id"))
      nos.push(c)
    }
  }
  return { nos, fim: ultimo, pedido: fim }
}

function copiar(botao: HTMLButtonElement, texto: () => string) {
  botao.addEventListener("click", async () => {
    const antes = botao.textContent
    try {
      await navigator.clipboard.writeText(texto())
      botao.textContent = "Copiado, com a referência"
    } catch {
      botao.textContent = "Não foi possível copiar"
    }
    setTimeout(() => (botao.textContent = antes), 2200)
  })
}

const textoDe = (nos: Element[]) =>
  nos.map((n) => (n as HTMLElement).innerText || n.textContent || "").join("\n").replace(/\n{2,}/g, "\n").trim()

async function montar(link: HTMLAnchorElement): Promise<{ titulo: string; corpo: HTMLElement }> {
  const url = new URL(link.href)
  const ancora = decodeURIComponent(url.hash.slice(1))
  url.hash = ""
  const doc = await baixar(url.toString())
  const { nos, fim, pedido } = trecho(doc, ancora, link.textContent ?? "")
  if (nos.length === 0) throw new Error("trecho não encontrado")
  const n = Number(partes(ancora)![2])
  const unidade = ancora.startsWith("q-") ? ["Questão", "Questões"] : ancora.startsWith("item-") ? ["Item", "Itens"] : ["Versículo", "Versículos"]
  const corpo = cria("div", "original")
  const p = cria("p", "nota")
  p.append(cria("strong", "", fim > n ? `${unidade[1]} ${n} a ${fim}` : `${unidade[0]} ${n}`))
  const capitulo = doc.querySelector(".article-title")?.textContent
  const credito = doc.querySelector(".credito")?.textContent
  p.append(` · ${[capitulo, credito].filter(Boolean).join(" · ")}`)
  const acoes = cria("div", "acoes")
  const abrir = cria("a", "botao", "Abrir no livro")
  abrir.href = link.href
  const cp = cria("button", "botao copia", "Copiar trecho")
  cp.type = "button"
  const local = doc.querySelector<HTMLElement>(".capitulo")?.dataset.ref
  const livro = doc.querySelector(".article-sobretitulo")?.textContent?.split(" · ")[0]
  const u = ancora.startsWith("q-") ? "q." : "item"
  const ref = local ? `${local}, ${u} ${n}${fim > n ? `–${fim}` : ""}` : (link.textContent ?? "").replace(/[()]/g, "")
  copiar(cp, () => `${textoDe(nos)}\n(${ref})`)
  acoes.append(abrir, cp)
  corpo.append(p, ...nos)
  // a referência continua no capítulo seguinte: dizer, em vez de parar em silêncio
  if (pedido > fim) corpo.append(cria("p", "nota", `A referência vai até ${pedido}; o restante está no capítulo seguinte do livro.`))
  corpo.append(acoes)
  return { titulo: livro ?? capitulo ?? "Texto original", corpo }
}

// ── "há mais texto": o Safari esconde a barra de rolagem ──────────────────
function avisarResto(rolavel: HTMLElement) {
  const botao = rolavel.nextElementSibling as HTMLButtonElement
  const ver = () => (botao.hidden = rolavel.scrollHeight - rolavel.scrollTop - rolavel.clientHeight < 14)
  rolavel.scrollTop = 0
  rolavel.onscroll = ver
  botao.onclick = () => rolavel.scrollBy({ top: rolavel.clientHeight * 0.8, behavior: "smooth" })
  ver()
}

document.addEventListener("nav", () => {
  const fim = new AbortController()
  const ouvir = { signal: fim.signal }
  window.addCleanup(() => fim.abort())
  const slug = document.body.dataset.slug ?? ""
  const artigo = $(".center article")

  // ── gaveta ──
  const gaveta = $("#gaveta")!
  const titulo = $("#gaveta-titulo")!
  const corpo = $("#gaveta-corpo")!
  let volta: HTMLElement | null = null
  const abrirGaveta = (t: string, conteudo: Node, de: HTMLElement) => {
    volta = de
    titulo.textContent = t
    corpo.replaceChildren(conteudo)
    gaveta.hidden = false
    avisarResto(corpo)
    titulo.focus({ preventScroll: true })
  }
  const fechar = () => {
    if (gaveta.hidden) return
    gaveta.hidden = true
    document.querySelectorAll(".cita.aberta").forEach((x) => x.classList.remove("aberta"))
    volta?.focus({ preventScroll: true })
  }
  gaveta.hidden = true
  $("#gaveta-fechar")!.addEventListener("click", fechar, ouvir)
  document.addEventListener("keydown", (e) => e.key === "Escape" && fechar(), ouvir)

  // ── letra e cor ──
  const marcar = () => {
    corpo.querySelectorAll<HTMLElement>("[data-escala]").forEach((b) =>
      b.setAttribute("aria-pressed", String(b.dataset.escala === (raiz.dataset.fontScale ?? "md"))),
    )
    corpo.querySelectorAll<HTMLElement>("[data-tema]").forEach((b) =>
      b.setAttribute("aria-pressed", String(b.dataset.tema === raiz.getAttribute("saved-theme"))),
    )
  }
  document.querySelectorAll<HTMLElement>("[data-letra]").forEach((b) =>
    b.addEventListener(
      "click",
      () => {
        const opcoes = $<HTMLTemplateElement>("#letra-opcoes")!.content.cloneNode(true)
        abrirGaveta("Tamanho da letra", opcoes, b)
        marcar()
      },
      ouvir,
    ),
  )
  corpo.addEventListener(
    "click",
    (e) => {
      const b = (e.target as Element).closest<HTMLElement>("[data-escala],[data-tema]")
      if (!b) return
      if (b.dataset.escala) {
        // a linha que estava no alto da tela continua no alto da tela
        const linha = [...document.querySelectorAll(".center :is(p,li,h2,h3)")].find((x) => x.getBoundingClientRect().bottom > 70)
        const y = linha?.getBoundingClientRect().top ?? 0
        if (b.dataset.escala === "md") delete raiz.dataset.fontScale
        else raiz.dataset.fontScale = b.dataset.escala
        guardar("font-scale", b.dataset.escala)
        document.dispatchEvent(new Event("letra"))
        if (linha && window.scrollY > 0)
          window.scrollBy({ top: linha.getBoundingClientRect().top - y, behavior: "instant" })
        avisarResto(corpo)
      } else {
        raiz.setAttribute("saved-theme", b.dataset.tema!)
        guardar("theme", b.dataset.tema!)
        document.dispatchEvent(new CustomEvent("themechange", { detail: { theme: b.dataset.tema } }))
      }
      marcar()
    },
    ouvir,
  )

  // ── referências ──
  const lado = $("#fonte")
  const integral = /^wiki\/(pentateuco|biblia)\//.test(slug)
  const citas = integral || !artigo ? [] : [...artigo.querySelectorAll<HTMLAnchorElement>("a.internal")].filter(
    (a) => /\/(pentateuco|biblia)\/[^/]+\/[^/]+$/.test(new URL(a.href).pathname) && partes(decodeURIComponent(a.hash.slice(1))),
  )
  const destacar = (a: HTMLElement) => {
    document.querySelectorAll(".cita.aberta").forEach((x) => x.classList.remove("aberta"))
    a.classList.add("aberta")
  }
  let pedido = 0
  const mostrar = async (a: HTMLAnchorElement, tocado: boolean) => {
    const vez = ++pedido
    try {
      const { titulo: t, corpo: c } = await montar(a)
      if (vez !== pedido || fim.signal.aborted) return
      destacar(a)
      if (raiz.dataset.w === "2" && lado) {
        lado.hidden = false
        const r = $("#fonte-corpo")!
        r.replaceChildren(cria("h2", "", t), c)
        olhar()
        avisarResto(r)
        if (tocado) {
          lado.classList.remove("novo")
          void lado.offsetWidth
          lado.classList.add("novo")
        }
      } else abrirGaveta(t, c, a)
    } catch {
      if (tocado) window.location.assign(a.href) // sem o trecho, abre o livro
    }
  }
  for (const a of citas) {
    a.classList.add("cita")
    a.dataset.noPopover = "true"
    a.addEventListener(
      "click",
      (e) => {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return
        e.preventDefault()
        e.stopPropagation() // não deixa o roteador SPA tratar como navegação
        mostrar(a, true)
      },
      ouvir,
    )
  }
  if (lado) lado.hidden = true
  if (citas.length > 0) {
    if (raiz.dataset.w === "2") mostrar(citas[0], false)
    else {
      const dica = cria("p", "dica-fonte", "Toque numa referência com este livrinho para ler o texto original.")
      artigo!.prepend(dica)
      window.addCleanup(() => dica.remove())
    }
  }

  // ── sumário: seção atual ──
  const indice = [...document.querySelectorAll<HTMLAnchorElement>(".indice a")]
  const secoes = indice.map((a) => document.getElementById(decodeURIComponent(a.hash.slice(1))))

  // ── livros: ponto da leitura, copiar, retomar ──
  const local = $(".capitulo")
  const itens = integral && artigo ? [...artigo.querySelectorAll<HTMLElement>("h2[id]")].filter((h) => partes(h.id)) : []
  let faixa: HTMLElement | null = null
  if (itens.length > 1) {
    faixa = cria("div", "faixa")
    const nome = cria("span", "", $(".article-title")?.textContent ?? "")
    faixa.append(nome, cria("span", "onde"), cria("i"))
    $(".center")!.prepend(faixa)
    window.addCleanup(() => faixa?.remove())
    if (local?.dataset.ref) {
      for (const h of itens) {
        const nos: Element[] = []
        let e = h.nextElementSibling
        for (; e && e.tagName !== "H2"; e = e.nextElementSibling) nos.push(e)
        const [, prefixo, n] = partes(h.id)!
        const b = cria("button", "botao copia", prefixo === "q-" ? "Copiar esta questão" : "Copiar este item")
        b.type = "button"
        copiar(b, () => `${textoDe(nos)}\n(${local.dataset.ref}, ${prefixo === "q-" ? "q." : "item"} ${n})`)
        ;(nos.at(-1) ?? h).after(b)
      }
    }
  }
  // O ponto só anda quando a pessoa lê: o trecho fica 5 s na tela e, se ela chegou por
  // uma referência direta (#q-93), é preciso seguir adiante. Consultar não é ler.
  const consulta = window.location.hash !== ""
  let atual = -1
  let lidos = 0
  let espera: ReturnType<typeof setTimeout>
  const livro = slug.split("/").slice(0, 3).join("/")
  const andou = (i: number) => {
    clearTimeout(espera)
    espera = setTimeout(() => {
      if (document.hidden || (++lidos < 2 && consulta)) return
      const todos = pontos()
      todos[livro] = {
        slug,
        ancora: itens[i].id,
        livro: $(".article-sobretitulo")?.textContent ?? "",
        onde: `${$(".article-title")?.textContent}, ${itens[i].textContent!.trim().toLowerCase().replace(/^(\d)/, "versículo $1")}`,
        em: Date.now(),
      }
      guardar(PONTOS, JSON.stringify(todos))
    }, 5000)
  }
  window.addCleanup(() => clearTimeout(espera))

  const olhar = () => {
    // o painel vai até o fim da janela, esteja o alto da página à vista ou não
    if (lado && !lado.hidden) {
      const topo = Math.max(16, lado.getBoundingClientRect().top)
      lado.style.maxHeight = `${Math.max(320, window.innerHeight - topo - 16)}px`
    }
    if (secoes.length) {
      let s = 0
      secoes.forEach((h, i) => h && h.getBoundingClientRect().top < 160 && (s = i))
      indice.forEach((a, i) => a.classList.toggle("ativa", i === s))
    }
    if (faixa) {
      let i = -1
      itens.forEach((h, k) => h.getBoundingClientRect().top < window.innerHeight * 0.4 && (i = k))
      if (i !== atual) {
        atual = i
        const rotulo = (h: HTMLElement) => h.textContent!.trim().replace(/^(\d)/, "Versículo $1")
        const ultimo = partes(itens.at(-1)!.id)![2]
        faixa.children[1].textContent = i < 0 ? "" : `${rotulo(itens[i])} · vai até ${ultimo}`
        ;(faixa.lastElementChild as HTMLElement).style.width = `${((i + 1) / itens.length) * 100}%`
        if (i >= 0) andou(i)
      }
    }
  }
  let quadro = 0
  window.addEventListener(
    "scroll",
    () => {
      if (!quadro) quadro = requestAnimationFrame(() => ((quadro = 0), olhar()))
    },
    { ...ouvir, passive: true },
  )
  olhar()
  // a faixa e os botões mudam a altura da página depois do salto do navegador
  if (integral && consulta) {
    document.getElementById(decodeURIComponent(window.location.hash.slice(1)))?.scrollIntoView({ behavior: "instant" })
    olhar()
  }

  // ── início: continue de onde parou ──
  const retomar = $("#continuar")
  if (retomar) {
    const lista = Object.values(pontos()).sort((a, b) => b.em - a.em).slice(0, 3)
    retomar.hidden = lista.length === 0
    const ul = cria("ul")
    for (const p of lista) {
      const a = cria("a")
      a.href = `${resolveRelative(slug as FullSlug, p.slug as FullSlug)}#${p.ancora}`
      a.append(cria("strong", "", p.livro || p.onde), cria("span", "", p.livro ? p.onde : ""))
      const li = cria("li")
      li.append(a)
      ul.append(li)
    }
    retomar.replaceChildren(cria("h2", "", "Continue de onde parou"), ul)
  }
})
