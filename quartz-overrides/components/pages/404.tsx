// Override de quartz/components/pages/404.tsx (Quartz v4.4.0), copiado em build-time.
// Muda: oferece caminhos de volta em vez de só "404".
import { i18n } from "../../i18n"
import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "../types"

const NotFound: QuartzComponent = ({ cfg }: QuartzComponentProps) => {
  // a 404 é servida em qualquer profundidade: links absolutos
  const base = new URL(`https://${cfg.baseUrl ?? "example.com"}`).pathname.replace(/\/$/, "")
  const text = i18n(cfg.locale).pages.error
  return (
    <article class="popover-hint">
      <h1>{text.title}</h1>
      <p>{text.notFound}</p>
      <ul>
        <li>
          <a href={`${base}/`}>{text.home}</a>
        </li>
        <li>
          <a href={`${base}/wiki/trilhas/primeiros-passos`}>Começar pelos primeiros passos</a>
        </li>
        <li>
          <a href={`${base}/wiki/conceitos/`}>Ver os temas de A a Z</a>
        </li>
      </ul>
    </article>
  )
}

export default (() => NotFound) satisfies QuartzComponentConstructor
