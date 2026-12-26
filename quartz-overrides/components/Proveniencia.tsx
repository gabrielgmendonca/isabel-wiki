// Componente local (não existe no Quartz upstream), copiado em build-time.
// Diz, antes do texto, como ele foi escrito e se alguém já o revisou.
import { resolveRelative, FullSlug } from "../util/path"
import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"
import { classNames } from "../util/lang"
import { INTEGRAL, proveniencia } from "./origemTexto"

const Proveniencia: QuartzComponent = ({ fileData, displayClass }: QuartzComponentProps) => {
  const texto = proveniencia(fileData)
  if (!texto || INTEGRAL.test(fileData.slug ?? "")) return null // lá, quem fala é Capitulo.tsx
  return (
    <p class={classNames(displayClass, "proveniencia")}>
      {texto} <a href={resolveRelative(fileData.slug!, "wiki/sobre" as FullSlug)}>Como escrevemos</a>
    </p>
  )
}

export default (() => Proveniencia) satisfies QuartzComponentConstructor
