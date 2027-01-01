import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"
import style from "./styles/footer.scss"
import glossaryStyle from "./styles/glossary.scss"
import typographyStyle from "./styles/typography.scss"
import { FullSlug, resolveRelative } from "../util/path"
import { INTEGRAL, proveniencia } from "./origemTexto"
import { REDES } from "./redes"

interface Options {
  repositorio: string
  email: string
}

const CC = "https://creativecommons.org/licenses/by-nc-sa/4.0/deed.pt-br"

export default ((opts: Options) => {
  const Footer: QuartzComponent = ({ displayClass, fileData }: QuartzComponentProps) => {
    const slug = fileData.slug ?? ("index" as FullSlug)
    const sobre = slug === "404" ? "./wiki/sobre" : resolveRelative(slug, "wiki/sobre" as FullSlug)
    const origem = INTEGRAL.test(slug) ? proveniencia(fileData) : null
    return (
      <footer class={`${displayClass ?? ""}`}>
        {origem && <p class="footer-provenance">{origem}</p>}
        <div>
          <h2>Sobre a IsAbel</h2>
          <p>Um projeto pessoal de estudo da Doutrina Espírita, aberto a quem quiser consultar.</p>
          <p>
            <a href={sobre}>Quem faz, como é escrito e quais traduções usamos</a>
          </p>
          <p>
            Acompanhe no <a rel="me" href={REDES.Instagram}>Instagram</a> e no{" "}
            <a rel="me" href={REDES.Facebook}>Facebook</a>.
          </p>
        </div>
        <div>
          <h2>Encontrou um erro?</h2>
          <p>Citação errada, trecho confuso ou link quebrado: escreva para nós.</p>
          <p>
            <a href={`mailto:${opts.email}`}>{opts.email}</a>
          </p>
          <p>
            <a href={`${opts.repositorio}/issues/new/choose`}>Sugerir correção no GitHub</a>
          </p>
        </div>
        <div>
          <h2>Uso do conteúdo</h2>
          <p>Pode copiar e adaptar, sem fins comerciais, citando a IsAbel e mantendo a mesma licença.</p>
          <a class="selo-cc" rel="license" href={CC} target="_blank">
            <img
              alt=""
              src="https://licensebuttons.net/l/by-nc-sa/4.0/88x31.png"
              width="88"
              height="31"
            />
            <span>Licença CC BY-NC-SA 4.0</span>
          </a>
        </div>
      </footer>
    )
  }

  Footer.css = style + glossaryStyle + typographyStyle
  return Footer
}) satisfies QuartzComponentConstructor<Options>
