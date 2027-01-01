import { REDES } from "./redes"
import { tagLabel } from "./tagLabels"
import { i18n } from "../i18n"
import { FullSlug, joinSegments, pathToRoot, simplifySlug } from "../util/path"
import { JSResourceToScriptElement } from "../util/resources"
import { googleFontHref } from "../util/theme"
import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"

// IsAbel override: Quartz só carrega as famílias do typography token, em 400 e 700.
// Aqui entram a Literata, em que o corpo do texto é lido, e os pesos intermediários da
// EB Garamond. Via <link>, não @import url(...) no SCSS: o bundler do Quartz concatena
// estilos e quebra a regra "imports must precede all rules". A outra customização desta
// cópia do Head.tsx do v4.4.0 é o <title>; a terceira, o que buscadores e assistentes de IA
// leem: endereço canônico e dados estruturados (conferidos por scripts/check_site.py).
const FONTES_LEITURA_HREF =
  "https://fonts.googleapis.com/css2?family=EB+Garamond:wght@500;600&family=Literata:ital,opsz,wght@0,7..72,400;0,7..72,600;1,7..72,400&display=swap"

const LICENCA = "https://creativecommons.org/licenses/by-nc-sa/4.0/deed.pt-br"

/** schema.org da página. Kardec e o Novo Testamento na íntegra são transcrições: não levam a
 * autoria nem a licença do que a wiki escreve. */
function dadosEstruturados(site: string, url: string, titulo: string, descricao: string, fileData: QuartzComponentProps["fileData"]) {
  const slug = fileData.slug!
  const comum = { "@context": "https://schema.org", url, name: titulo, description: descricao, inLanguage: "pt-BR", isAccessibleForFree: true }
  const projeto = { "@type": "Organization", name: "IsAbel — Wiki Espírita", url: `${site}/`, logo: `${site}/static/icon.png`, sameAs: Object.values(REDES) }
  if (slug === "index") return { ...comum, "@type": "WebSite", publisher: projeto, license: LICENCA }
  const pagina = { ...comum, isPartOf: { "@type": "WebSite", name: projeto.name, url: projeto.url } }
  if (slug.startsWith("tags/") || slug.endsWith("/index")) return { ...pagina, "@type": "CollectionPage" }
  if (slug.startsWith("wiki/pentateuco/"))
    return { ...pagina, "@type": "CreativeWork", author: { "@type": "Person", name: "Allan Kardec" } }
  if (slug.startsWith("wiki/biblia/")) return { ...pagina, "@type": "CreativeWork" }
  return {
    ...pagina,
    "@type": "Article",
    headline: titulo,
    author: { ...projeto, url: `${site}/wiki/sobre` },
    publisher: projeto,
    // explica que o texto é redigido com ajuda de IA e o que foi revisto por pessoa
    publishingPrinciples: `${site}/wiki/sobre`,
    license: LICENCA,
    ...(fileData.dates?.modified && { dateModified: fileData.dates.modified.toISOString().slice(0, 10) }),
    ...(fileData.frontmatter?.status === "rascunho" && { creativeWorkStatus: "Rascunho" }),
  }
}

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

    const site = `https://${cfg.baseUrl}`
    const slugLimpo = simplifySlug(fileData.slug!)
    const canonico = fileData.slug === "404" ? null : slugLimpo === "/" ? `${site}/` : encodeURI(`${site}/${slugLimpo}`)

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
        <meta property="og:height" content="630" />
        <meta property="og:site_name" content="IsAbel — Wiki Espírita" />
        <meta property="og:locale" content="pt_BR" />
        {canonico ? (
          <>
            <link rel="canonical" href={canonico} />
            <meta property="og:url" content={canonico} />
            <script
              type="application/ld+json"
              dangerouslySetInnerHTML={{
                __html: JSON.stringify(dadosEstruturados(site, canonico, String(pageTitle), description, fileData)).replace(/</g, "\\u003c"),
              }}
            />
          </>
        ) : (
          <meta name="robots" content="noindex" />
        )}
        {/* listas por assunto: a maioria tem uma página só. O leitor as usa, mas não competem
            com o conteúdo na indexação; "follow" mantém os links valendo */}
        {fileData.slug?.startsWith("tags/") && <meta name="robots" content="noindex, follow" />}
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
