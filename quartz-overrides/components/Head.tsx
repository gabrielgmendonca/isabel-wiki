import { tagLabel } from "./tagLabels"
import { i18n } from "../i18n"
import { FullSlug, joinSegments, pathToRoot } from "../util/path"
import { JSResourceToScriptElement } from "../util/resources"
import { googleFontHref } from "../util/theme"
import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"

// IsAbel override: Quartz só carrega as famílias do typography token, em 400 e 700.
// Aqui entram a Literata, em que o corpo do texto é lido, e os pesos intermediários da
// EB Garamond. Via <link>, não @import url(...) no SCSS: o bundler do Quartz concatena
// estilos e quebra a regra "imports must precede all rules". A outra customização desta
// cópia do Head.tsx do v4.4.0 é o <title>.
const FONTES_LEITURA_HREF =
  "https://fonts.googleapis.com/css2?family=EB+Garamond:wght@500;600&family=Literata:ital,opsz,wght@0,7..72,400;0,7..72,600;1,7..72,400&display=swap"

export default (() => {
  const Head: QuartzComponent = ({ cfg, fileData, externalResources }: QuartzComponentProps) => {
    const tag = fileData.slug?.match(/^tags\/(?!index$)(.+)$/)?.[1]
    const rawTitle = fileData.frontmatter?.title
    const pageTitle = (tag ? rawTitle?.replace(tag, tagLabel(tag)) : rawTitle) ?? i18n(cfg.locale).propertyDefaults.title
    // aba e link compartilhado dizem de que site é a página
    const title = fileData.slug === "index" ? cfg.pageTitle : `${pageTitle} · IsAbel`
    const description =
      fileData.description?.trim() ?? i18n(cfg.locale).propertyDefaults.description
    const { css, js } = externalResources

    const url = new URL(`https://${cfg.baseUrl ?? "example.com"}`)
    const path = url.pathname as FullSlug
    const baseDir = fileData.slug === "404" ? path : pathToRoot(fileData.slug!)

    const iconPath = joinSegments(baseDir, "static/icon.png")
    const ogImagePath = `https://${cfg.baseUrl}/static/og-image.png`

    return (
      <head>
        <title>{title}</title>
        <meta charSet="utf-8" />
        {cfg.theme.cdnCaching && cfg.theme.fontOrigin === "googleFonts" && (
          <>
            <link rel="preconnect" href="https://fonts.googleapis.com" />
            <link rel="preconnect" href="https://fonts.gstatic.com" />
            <link rel="stylesheet" href={googleFontHref(cfg.theme)} />
            <link rel="stylesheet" href={FONTES_LEITURA_HREF} />
          </>
        )}
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <meta property="og:title" content={title} />
        <meta property="og:description" content={description} />
        {cfg.baseUrl && <meta property="og:image" content={ogImagePath} />}
        <meta property="og:width" content="1200" />
        <meta property="og:height" content="675" />
        <link rel="icon" href={iconPath} />
        <meta name="description" content={description} />
        <meta name="generator" content="Quartz" />
        {css.map((href) => (
          <link key={href} href={href} rel="stylesheet" type="text/css" spa-preserve />
        ))}
        {js
          .filter((resource) => resource.loadTime === "beforeDOMReady")
          .map((res) => JSResourceToScriptElement(res, true))}
      </head>
    )
  }

  return Head
}) satisfies QuartzComponentConstructor
