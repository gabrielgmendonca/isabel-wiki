// Override de quartz/components/Backlinks.tsx (Quartz v4.4.0), copiado em build-time.
// Muda: some quando não há o que mostrar e na home; ordem alfabética; e deixa de
// fora as páginas utilitárias (catálogo, estatísticas), que citam tudo.
import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"
import style from "./styles/backlinks.scss"
import { resolveRelative, simplifySlug } from "../util/path"
import { i18n } from "../i18n"
import { classNames } from "../util/lang"

const UTILITY =
  /^(index|wiki\/index|wiki\/sinteses\/(catalogo|estatisticas-da-wiki|obras-pendentes-ingest))$/

const Backlinks: QuartzComponent = ({
  fileData,
  allFiles,
  displayClass,
  cfg,
}: QuartzComponentProps) => {
  if (fileData.slug === "index") return null
  const slug = simplifySlug(fileData.slug!)
  const title = (f: { frontmatter?: { title?: string } }) => f.frontmatter?.title ?? ""
  const files = allFiles
    .filter((f) => f.links?.includes(slug) && !UTILITY.test(f.slug!) && f.slug !== fileData.slug)
    .sort((a, b) => title(a).localeCompare(title(b), "pt-BR", { numeric: true }))
  if (files.length === 0) return null
  return (
    <div class={classNames(displayClass, "backlinks")}>
      <h3>{i18n(cfg.locale).components.backlinks.title}</h3>
      <ul class="overflow">
        {files.map((f) => (
          <li>
            <a href={resolveRelative(fileData.slug!, f.slug!)} class="internal">
              {title(f)}
            </a>
          </li>
        ))}
      </ul>
    </div>
  )
}

Backlinks.css = style
export default (() => Backlinks) satisfies QuartzComponentConstructor
