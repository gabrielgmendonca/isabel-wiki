// Override de quartz/components/ArticleTitle.tsx (Quartz v4.4.0), copiado em build-time.
// Motivo: as páginas da wiki não usam `title:` no frontmatter (a convenção é abrir
// com `# Título`). O transformer do Quartz, sem `title:`, usa o NOME DO ARQUIVO (slug)
// como título — então ~98% das páginas exibiam "reencarnacao" (minúsculo, sem acento)
// como <h1>, seguido do `# Reencarnação` do markdown: dois <h1> por página, o primeiro
// um identificador de máquina (ROADMAP §2 / achado 2026-06-17).
//
// Este override:
//  (a) quando não há `title:` explícito, usa o texto do primeiro `# H1` do conteúdo;
//  (b) remove esse H1 líder do corpo quando ele só repete o título exibido — eliminando
//      a duplicata. A árvore (`tree`) é compartilhada por referência e o beforeBody
//      renderiza antes do Content, então o splice se reflete no corpo renderizado.
//
// No build, scripts/prepare_reader.py já preenche `title:` com o texto do H1 (é o que
// corrige aba, busca, breadcrumb e listas); aqui o papel principal passa a ser (b).
import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"
import { classNames } from "../util/lang"
import { tagLabel } from "./tagLabels"

// concatena o texto de um nó hast (texto de todos os descendentes)
function textOf(node: any): string {
  if (!node) return ""
  if (node.type === "text") return node.value ?? ""
  if (Array.isArray(node.children)) return node.children.map(textOf).join("")
  return ""
}

// compara só letras e números: o corpo já passou pelas aspas tipográficas, o `title:` não
function sameText(a: string, b: string): boolean {
  const norm = (s: string) => s.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "")
  return norm(a) === norm(b)
}

const ArticleTitle: QuartzComponent = ({ fileData, tree, displayClass }: QuartzComponentProps) => {
  const fmTitle = fileData.frontmatter?.title
  const stem = fileData.slug?.split("/").pop()
  // o transformer do Quartz só usa o stem (slug) quando NÃO há `title:` explícito;
  // logo, title !== stem ⇒ o autor definiu um título de verdade.
  const explicit = !!fmTitle && fmTitle !== stem

  // primeiro `# H1` do conteúdo
  const root = tree as any
  let h1idx = -1
  let h1text = ""
  if (root && Array.isArray(root.children)) {
    h1idx = root.children.findIndex(
      (n: any) => n.type === "element" && n.tagName === "h1",
    )
    if (h1idx >= 0) {
      h1text = textOf(root.children[h1idx]).trim()
    }
  }

  // página de assunto: "Assunto: autor/leon-denis" → "Assunto: Léon Denis"
  const tag = fileData.slug?.match(/^tags\/(?!index$)(.+)$/)?.[1]
  const title = tag
    ? String(fmTitle).replace(tag, tagLabel(tag))
    : explicit
      ? fmTitle
      : h1text || fmTitle

  // remove o H1 líder se ele apenas repete o título exibido (evita <h1> duplicado)
  if (h1idx >= 0 && h1text && title && sameText(h1text, String(title))) {
    root.children.splice(h1idx, 1)
  }

  // Kardec na íntegra: "O Livro dos Espíritos — 1ª parte — Cap. I — De Deus" vira o
  // capítulo em destaque, com o livro em cima. A aba e a busca seguem com o nome inteiro.
  if (fileData.frontmatter?.tipo === "capitulo-pentateuco" && title) {
    const pedacos = String(title).split(" — ")
    const i = pedacos.findIndex((p) => p.startsWith("Cap. "))
    if (i > 0 && i < pedacos.length - 1) {
      return (
        <>
          <p class="article-sobretitulo">
            {pedacos[0]} · {pedacos.slice(1, i + 1).join(", ").replace("Cap.", "capítulo")}
          </p>
          <h1 class={classNames(displayClass, "article-title")}>{pedacos.slice(i + 1).join(" — ")}</h1>
        </>
      )
    }
    // "O Livro dos Espíritos — Introdução"
    if (fileData.frontmatter.secao && pedacos.length === 2) {
      return (
        <>
          <p class="article-sobretitulo">{pedacos[0]}</p>
          <h1 class={classNames(displayClass, "article-title")}>{pedacos[1]}</h1>
        </>
      )
    }
  }

  if (title) {
    return <h1 class={classNames(displayClass, "article-title")}>{title}</h1>
  }
  return null
}

ArticleTitle.css = `
.article-title {
  margin: 0.3rem 0 0;
}
`

export default (() => ArticleTitle) satisfies QuartzComponentConstructor
