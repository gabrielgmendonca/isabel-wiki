import { PageLayout, SharedLayout } from "./quartz/cfg"
import * as Component from "./quartz/components"
import FontSize from "./quartz/components/FontSize"
import DraftNotice from "./quartz/components/DraftNotice"
import MobileToc from "./quartz/components/MobileToc"
import SiteNav from "./quartz/components/SiteNav"
import SequenceNav from "./quartz/components/SequenceNav"

// Entradas principais: na barra lateral no desktop, em faixa rolável no celular
const siteNav = SiteNav({
  links: {
    "Comece aqui": "wiki/trilhas/primeiros-passos",
    Perguntas: "wiki/questoes/",
    Temas: "wiki/conceitos/",
    "Kardec na íntegra": "wiki/pentateuco/",
    "Novo Testamento": "wiki/biblia/",
    Livros: "wiki/obras/",
    Glossário: "wiki/sinteses/glossario",
  },
})

// A pasta `wiki/` é detalhe do repositório: a árvore já abre nas seções
const explorer = Component.Explorer({
  mapFn: (node) => {
    const wiki = node.name === "" && node.children.find((c) => c.name === "wiki" && !c.file)
    if (wiki) node.children = wiki.children
  },
})

// Componentes compartilhados entre todas as páginas
export const sharedPageComponents: SharedLayout = {
  head: Component.Head(),
  header: [],
  afterBody: [SequenceNav(), Component.TagList()],
  footer: Component.Footer({
    links: {
      GitHub: "https://github.com/gabrielgmendonca/isabel-wiki",
      "Sugerir correção": "https://github.com/gabrielgmendonca/isabel-wiki/issues/new/choose",
    },
  }),
}

// Componentes para páginas de conteúdo individuais
export const defaultContentPageLayout: PageLayout = {
  beforeBody: [
    Component.Breadcrumbs({
      rootName: "Início",
      spacerSymbol: "›",
      resolveFrontmatterTitle: true,
      hideOnRoot: true,
      showCurrentPage: true,
    }),
    Component.ArticleTitle(),
    DraftNotice(),
    Component.ContentMeta(),
    MobileToc(),
  ],
  left: [
    Component.PageTitle(),
    Component.MobileOnly(Component.Spacer()),
    Component.Search(),
    Component.Darkmode(),
    FontSize(),
    siteNav,
    Component.DesktopOnly(explorer),
  ],
  right: [
    Component.DesktopOnly(Component.TableOfContents()),
    Component.Backlinks(),
    // no celular o grafo ocupa meia tela e prende o gesto de rolagem
    Component.DesktopOnly(Component.Graph()),
  ],
}

// Componentes para páginas de listagem (tags, pastas)
export const defaultListPageLayout: PageLayout = {
  beforeBody: [
    Component.Breadcrumbs({
      rootName: "Início",
      spacerSymbol: "›",
      resolveFrontmatterTitle: true,
      hideOnRoot: true,
      showCurrentPage: true,
    }),
    Component.ArticleTitle(),
    MobileToc(),
  ],
  left: [
    Component.PageTitle(),
    Component.MobileOnly(Component.Spacer()),
    Component.Search(),
    Component.Darkmode(),
    FontSize(),
    siteNav,
    Component.DesktopOnly(explorer),
  ],
  right: [Component.DesktopOnly(Component.TableOfContents())],
}
