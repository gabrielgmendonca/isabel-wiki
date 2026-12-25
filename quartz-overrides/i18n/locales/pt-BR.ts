// Override de quartz/i18n/locales/pt-BR.ts (Quartz v4.4.0), copiado em build-time.
// Só mudam os textos: o original traduz ao pé da letra ("Visão de gráfico",
// "193 items neste arquivo") ou deixa em inglês ("Backlinks").
import { Translation } from "./definition"

export default {
  propertyDefaults: {
    title: "Sem título",
    description: "Sem descrição",
  },
  components: {
    callout: {
      note: "Nota",
      abstract: "Abstrato",
      info: "Info",
      todo: "Pendência",
      tip: "Dica",
      success: "Sucesso",
      question: "Pergunta",
      warning: "Aviso",
      failure: "Falha",
      danger: "Perigo",
      bug: "Bug",
      example: "Exemplo",
      quote: "Citação",
    },
    backlinks: {
      title: "Páginas que citam esta",
      noBacklinksFound: "Nenhuma página cita esta ainda",
    },
    themeToggle: {
      lightMode: "Tema claro",
      darkMode: "Tema escuro",
    },
    explorer: {
      title: "Todas as páginas",
    },
    footer: {
      createdWith: "Criado com",
    },
    graph: {
      title: "Mapa de conexões",
    },
    recentNotes: {
      title: "Notas recentes",
      seeRemainingMore: ({ remaining }) => `Veja mais ${remaining} →`,
    },
    transcludes: {
      transcludeOf: ({ targetSlug }) => `Transcrever de ${targetSlug}`,
      linkToOriginal: "Link ao original",
    },
    search: {
      title: "Buscar",
      searchBarPlaceholder: "Digite um tema: prece, reencarnação, perdão…",
    },
    tableOfContents: {
      title: "Nesta página",
    },
    contentMeta: {
      readingTime: ({ minutes }) => `Leitura de ${minutes} min`,
    },
  },
  pages: {
    rss: {
      recentNotes: "Notas recentes",
      lastFewNotes: ({ count }) => `Últimas ${count} notas`,
    },
    error: {
      title: "Página não encontrada",
      notFound: "O endereço pode ter mudado ou a página ainda não existe.",
      home: "Ir para a página inicial",
    },
    folderContent: {
      folder: "Seção",
      itemsUnderFolder: ({ count }) =>
        count === 1 ? "1 página nesta seção." : `${count} páginas nesta seção.`,
    },
    tagContent: {
      tag: "Assunto",
      tagIndex: "Todos os assuntos",
      itemsUnderTag: ({ count }) =>
        count === 1 ? "1 página com este assunto." : `${count} páginas com este assunto.`,
      showingFirst: ({ count }) => `Mostrando as ${count} primeiras.`,
      totalTags: ({ count }) => `${count} assuntos.`,
    },
  },
} as const satisfies Translation
