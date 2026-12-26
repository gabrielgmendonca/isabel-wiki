// Componente local (não existe no Quartz upstream), copiado em build-time.
// Menu fixo das entradas principais. Sem ele, quem chega por um link de busca só
// tinha a árvore de arquivos (1.000+ páginas) no desktop, e nada no celular. Na tela
// estreita, quem faz este papel é a barra inferior (Letra.tsx).
import { FullSlug, SimpleSlug, resolveRelative } from "../util/path"
import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"
import { classNames } from "../util/lang"
import { Icone } from "./Icone"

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
          <li>
            <button type="button" data-busca>
              <Icone nome="lupa" />
              Buscar
            </button>
          </li>
          <li>
            <button type="button" data-letra>
              <Icone nome="letra" />
              Tamanho da letra
            </button>
          </li>
        </ul>
      </div>
    )
  }

  return SiteNav
}) satisfies QuartzComponentConstructor<Options>
