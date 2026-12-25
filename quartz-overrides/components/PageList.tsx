// Override de quartz/components/PageList.tsx (Quartz v4.4.0), copiado em build-time.
// A lista original (data + título + todas as tags, da mais recente para a mais
// antiga) não ajuda quem procura um tema. Aqui: ordem alfabética, resumo de uma
// linha e, em listas longas, um índice de letras. Serve às páginas de seção e de assunto.
import { resolveRelative } from "../util/path"
import { QuartzPluginData } from "../plugins/vfile"
import { QuartzComponent, QuartzComponentProps } from "./types"
import { GlobalConfiguration } from "../cfg"

export type SortFn = (f1: QuartzPluginData, f2: QuartzPluginData) => number

const LETTER_INDEX_FROM = 40

const titleOf = (f: QuartzPluginData) => f.frontmatter?.title ?? ""

// ignora aspas e pontuação iniciais; "50 Anos" e afins caem em "#"
function initial(title: string): string {
  const c = title.normalize("NFD").replace(/[^A-Za-z0-9]/g, "")[0] ?? "#"
  return /[a-z]/i.test(c) ? c.toUpperCase() : "#"
}

export function byDateAndAlphabetical(_cfg: GlobalConfiguration): SortFn {
  const strip = (f: QuartzPluginData) => titleOf(f).replace(/^[^\p{L}\p{N}]+/u, "")
  return (a, b) =>
    strip(a).localeCompare(strip(b), "pt-BR", { numeric: true, sensitivity: "base" })
}

type Props = {
  limit?: number
  sort?: SortFn
} & QuartzComponentProps

export const PageList: QuartzComponent = ({ cfg, fileData, allFiles, limit, sort }: Props) => {
  let list = [...allFiles].sort(sort ?? byDateAndAlphabetical(cfg))
  if (limit) {
    list = list.slice(0, limit)
  }

  const item = (page: QuartzPluginData) => (
    <li>
      <a href={resolveRelative(fileData.slug!, page.slug!)} class="internal">
        {titleOf(page)}
      </a>
      {page.frontmatter?.description && <p>{page.frontmatter.description}</p>}
    </li>
  )

  if (list.length < LETTER_INDEX_FROM) {
    return <ul class="page-list">{list.map(item)}</ul>
  }

  const groups = new Map<string, QuartzPluginData[]>()
  for (const page of list) {
    const letter = initial(titleOf(page))
    groups.set(letter, [...(groups.get(letter) ?? []), page])
  }
  const id = (letter: string) => `letra-${letter === "#" ? "num" : letter.toLowerCase()}`
  return (
    <div>
      <nav class="letter-index" aria-label="Índice por letra">
        {[...groups.keys()].map((letter) => (
          <a href={`#${id(letter)}`}>{letter}</a>
        ))}
      </nav>
      {[...groups].map(([letter, pages]) => (
        <section>
          <h2 id={id(letter)} class="letter">
            {letter}
          </h2>
          <ul class="page-list">{pages.map(item)}</ul>
        </section>
      ))}
    </div>
  )
}

PageList.css = `
.page-list {
  list-style: none;
  margin: 1rem 0 0;
  padding: 0;
}
.page-list > li {
  margin: 0 0 1rem;
}
.page-list > li > a.internal {
  background-color: transparent;
  font-size: 1.05rem;
}
.page-list > li > p {
  margin: 0.1rem 0 0;
  color: var(--fg-meta);
  font-size: 0.92rem;
  line-height: 1.45;
}
.letter-index {
  display: flex;
  flex-wrap: wrap;
  gap: 0.3rem;
  margin: 1rem 0;
}
.letter-index > a {
  min-width: 2.2rem;
  padding: 0.35rem 0;
  border-radius: 5px;
  background: var(--highlight);
  text-align: center;
}
h2.letter {
  margin: 1.8rem 0 0;
  scroll-margin-top: 1rem;
}
`
