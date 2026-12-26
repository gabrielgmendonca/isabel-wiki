import { PageLayout, SharedLayout } from "./quartz/cfg"
import * as Component from "./quartz/components"
import Capitulo from "./quartz/components/Capitulo"
import DraftNotice from "./quartz/components/DraftNotice"
import Fonte from "./quartz/components/Fonte"
import Indice from "./quartz/components/Indice"
import Letra from "./quartz/components/Letra"
import MobileToc from "./quartz/components/MobileToc"
import Proveniencia from "./quartz/components/Proveniencia"
import SequenceNav from "./quartz/components/SequenceNav"
import SiteNav from "./quartz/components/SiteNav"

// Menu do alto, na tela larga; na estreita, a barra inferior de Letra.tsx
const siteNav = SiteNav({
  links: {
    "Tudo o que há aqui": "wiki/index",
    Perguntas: "wiki/questoes/",
    Temas: "wiki/conceitos/",
    "Ler Kardec": "wiki/pentateuco/",
  },
})

const migalhas = Component.Breadcrumbs({
  rootName: "Início",
  spacerSymbol: "›",
  resolveFrontmatterTitle: true,
  hideOnRoot: true,
  showCurrentPage: true,
})

const topo = [
  Component.PageTitle(),
  siteNav,
  Component.Search({ enablePreview: true }),
  Letra(),
]

// Componentes compartilhados entre todas as páginas
export const sharedPageComponents: SharedLayout = {
  head: Component.Head(),
  // coluna do sumário: renderPage.tsx põe `header` ao lado do <main>, não dentro
  header: [Indice()],
  afterBody: [
    SequenceNav(),
    Component.Backlinks(),
    // no celular o grafo ocupa meia tela e prende o gesto de rolagem
    Component.DesktopOnly(Component.Graph()),
    Component.TagList(),
  ],
  footer: Component.Footer({
    repositorio: "https://github.com/gabrielgmendonca/isabel-wiki",
    email: "contato@isabel.wiki.br",
  }),
}

// Páginas de conteúdo
export const defaultContentPageLayout: PageLayout = {
  beforeBody: [
    migalhas,
    Component.ArticleTitle(),
    DraftNotice(),
    Component.ContentMeta(),
    Proveniencia(),
    Capitulo(),
    MobileToc(),
  ],
  left: topo,
  right: [Fonte()],
}

// Páginas de listagem (assuntos, pastas)
export const defaultListPageLayout: PageLayout = {
  beforeBody: [migalhas, Component.ArticleTitle(), MobileToc()],
  left: topo,
  right: [],
}
