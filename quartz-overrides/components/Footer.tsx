import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"
import style from "./styles/footer.scss"
import glossaryStyle from "./styles/glossary.scss"
import typographyStyle from "./styles/typography.scss"
import { version } from "../../package.json"

interface Options {
  links: Record<string, string>
}

// De onde vem o texto da página. Kardec e a Bíblia são transcrição da edição
// citada; o resto é síntese escrita com IA — e só leva a marca de revisada quando
// uma pessoa a leu e preencheu `revisao_humana:` no frontmatter.
function provenance(fileData: QuartzComponentProps["fileData"]): string | null {
  const slug = fileData.slug ?? ""
  if (/^wiki\/(pentateuco|biblia)\/.+\/(?!index$)/.test(slug)) {
    return "Texto transcrito da edição citada, sem intervenção de IA no conteúdo."
  }
  // índices do Pentateuco e da Bíblia são só listas de capítulos
  if (!slug.startsWith("wiki/") || /^wiki\/(pentateuco|biblia)\//.test(slug)) return null
  const lida = fileData.frontmatter?.revisao_humana
  // Editada depois de lida, a página volta a "sem revisão" sozinha.
  const editada = String(fileData.frontmatter?.atualizado_em ?? "").slice(0, 10)
  const data = lida && String(lida).slice(0, 10) >= editada ? String(lida).slice(0, 10).split("-").reverse().join("/") : null
  return data
    ? `Texto escrito com ajuda de inteligência artificial e revisado por pessoa em ${data}.`
    : "Texto escrito com ajuda de inteligência artificial, ainda sem revisão humana completa. Confira as citações na fonte."
}

export default ((opts?: Options) => {
  const Footer: QuartzComponent = ({ displayClass, fileData }: QuartzComponentProps) => {
    const origem = provenance(fileData)
    const year = new Date().getFullYear()
    const links = opts?.links ?? []
    return (
      <footer class={`${displayClass ?? ""}`}>
        {origem && <p class="footer-provenance">{origem}</p>}
        <div class="footer-cc">
          <a
            rel="license"
            href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.pt-br"
            target="_blank"
          >
            <img
              alt="Licença Creative Commons"
              src="https://licensebuttons.net/l/by-nc-sa/4.0/88x31.png"
              width="88"
              height="31"
            />
          </a>
          <span>
            Conteúdo licenciado sob{" "}
            <a
              rel="license"
              href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.pt-br"
              target="_blank"
            >
              CC BY-NC-SA 4.0
            </a>
          </span>
        </div>
        <p>
          Feito com{" "}
          <a href="https://quartz.jzhao.xyz/">Quartz v{version}</a> © {year}
        </p>
        <ul>
          {Object.entries(links).map(([text, link]) => (
            <li>
              <a href={link}>{text}</a>
            </li>
          ))}
        </ul>
      </footer>
    )
  }

  Footer.css = style + glossaryStyle + typographyStyle
  return Footer
}) satisfies QuartzComponentConstructor
