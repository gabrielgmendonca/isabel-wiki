// Componente local (não existe no Quartz upstream), copiado em build-time.
// Menu fixo das entradas principais. Sem ele, quem chega por um link de busca só
// tinha a árvore de arquivos (1.000+ páginas) no desktop, e nada no celular.
import { FullSlug, SimpleSlug, resolveRelative } from "../util/path"
import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"
import { classNames } from "../util/lang"

interface Options {
  /** rótulo → caminho; pasta termina em "/" */
  links: Record<string, string>
}

export default ((opts: Options) => {
  const SiteNav: QuartzComponent = ({ fileData, displayClass }: QuartzComponentProps) => {
    const slug = fileData.slug ?? ("index" as FullSlug)
    return (
      <div class={classNames(displayClass, "site-nav")}>
        <ul>
          {Object.entries(opts.links).map(([text, path]) => {
            const current = path.endsWith("/") ? slug.startsWith(path) : slug === path
            const href = slug === "404" ? `./${path}` : resolveRelative(slug, path as SimpleSlug)
            return (
              <li>
                <a href={href} aria-current={current ? "true" : undefined}>
                  {text}
                </a>
              </li>
            )
          })}
        </ul>
      </div>
    )
  }

  SiteNav.css = `
.site-nav ul {
  list-style: none;
  margin: 0;
  padding: 0;
}
.site-nav a {
  display: block;
  padding: 0.3rem 0.6rem;
  border-left: 2px solid transparent;
  color: var(--darkgray);
  font-weight: 600;
}
.site-nav a:hover {
  color: var(--secondary);
}
.site-nav a[aria-current] {
  border-left-color: var(--secondary);
  color: var(--secondary);
}
@media all and (max-width: 800px) {
  .site-nav {
    flex: 0 0 100%;
    width: 100%;
    min-width: 0;
  }
  .site-nav ul {
    display: flex;
    gap: 0.4rem;
    overflow-x: auto;
    scrollbar-width: none;
  }
  .site-nav ul::-webkit-scrollbar {
    display: none;
  }
  .site-nav a {
    padding: 0.5rem 0.75rem;
    border: 1px solid var(--lightgray);
    border-radius: 999px;
    font-size: 0.88rem;
    line-height: 1.2;
    white-space: nowrap;
  }
  .site-nav a[aria-current] {
    border-color: var(--secondary);
  }
}
`
  return SiteNav
}) satisfies QuartzComponentConstructor<Options>
