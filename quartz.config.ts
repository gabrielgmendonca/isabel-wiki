import { QuartzConfig } from "./quartz/cfg"
import * as Plugin from "./quartz/plugins"
import { IndiceBusca } from "./quartz/plugins/emitters/indiceBusca"

// O título das notas de rodapé e o rótulo do link de volta vêm em inglês do remark-rehype.
const NotasEmPortugues = {
  name: "NotasEmPortugues",
  htmlPlugins: () => [
    () => (no: any) => {
      const traduzir = (n: any) => {
        if (n.properties?.id === "footnote-label") n.children = [{ type: "text", value: "Notas" }]
        if (n.properties?.dataFootnoteBackref !== undefined) n.properties.ariaLabel = "Voltar ao texto"
        n.children?.forEach(traduzir)
      }
      traduzir(no)
    },
  ],
}

const config: QuartzConfig = {
  configuration: {
    pageTitle: "IsAbel — Wiki Espírita",
    pageTitleSuffix: "",
    enableSPA: true,
    enablePopovers: true,
    analytics: null,
    locale: "pt-BR",
    baseUrl: "isabel.wiki.br",
    ignorePatterns: ["private", "templates", ".obsidian", "raw", "reports"],
    defaultDateType: "modified",
    theme: {
      fontOrigin: "googleFonts",
      cdnCaching: true,
      typography: {
        header: "EB Garamond",
        body: "Source Sans 3",
        code: "IBM Plex Mono",
      },
      colors: {
        lightMode: {
          light: "#fcfcf9",
          lightgray: "#d5dbd0",
          gray: "#a3ada0",
          darkgray: "#2f362e",
          dark: "#20261f",
          secondary: "#28583a",
          tertiary: "#7d2f48",
          highlight: "#edf2e9",
          textHighlight: "#fff236aa",
        },
        darkMode: {
          light: "#151a16",
          lightgray: "#38433a",
          gray: "#646464",
          darkgray: "#d9ddd3",
          dark: "#eff1ea",
          secondary: "#9ccfa6",
          tertiary: "#eba5b8",
          highlight: "#202921",
          textHighlight: "#fff23633",
        },
      },
    },
  },
  plugins: {
    transformers: [
      Plugin.FrontMatter(),
      Plugin.CreatedModifiedDate({ priority: ["frontmatter", "git"] }),
      Plugin.SyntaxHighlighting(),
      Plugin.ObsidianFlavoredMarkdown({ enableInHtmlEmbed: false }),
      NotasEmPortugues,
      Plugin.GitHubFlavoredMarkdown(),
      Plugin.TableOfContents(),
      Plugin.CrawlLinks({ markdownLinkResolution: "shortest" }),
      Plugin.Description(),
      Plugin.Latex({ renderEngine: "katex" }),
    ],
    filters: [Plugin.RemoveDrafts()],
    emitters: [
      Plugin.AliasRedirects(),
      Plugin.ComponentResources(),
      Plugin.ContentPage(),
      Plugin.FolderPage(),
      Plugin.TagPage(),
      IndiceBusca({ enableSiteMap: true, enableRSSFeed: true }),
      Plugin.Assets(),
      Plugin.Static(),
      Plugin.NotFoundPage(),
    ],
  },
}

export default config
