// Componente local (não existe no Quartz upstream), copiado em build-time.
// Barra inferior do celular, configuração de letra e cor, e a gaveta em que ela e o
// texto original das referências se abrem (scripts/leitor.inline.ts).
// @ts-ignore: padrão Quartz para scripts inline — não devem virar módulos
import preferencias from "./scripts/preferencias.inline"
// @ts-ignore
import leitor from "./scripts/leitor.inline"
import { FullSlug, SimpleSlug, pathToRoot, resolveRelative } from "../util/path"
import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"
import { Icone } from "./Icone"

const TAMANHOS = [["md", "Normal"], ["lg", "Grande"], ["xl", "Maior"], ["xxl", "Máxima"]]

const Letra: QuartzComponent = ({ fileData }: QuartzComponentProps) => {
  const slug = fileData.slug ?? ("index" as FullSlug)
  const tudo = slug === "404" ? "./wiki/" : resolveRelative(slug, "wiki/" as SimpleSlug)
  return (
    <>
      <div class="barra-celular">
        <a href={slug === "404" ? "./" : pathToRoot(slug)} aria-current={slug === "index" ? "page" : undefined}>
          <Icone nome="casa" />
          Início
        </a>
        <button type="button" data-busca>
          <Icone nome="lupa" />
          Buscar
        </button>
        <a href={tudo} aria-current={slug === "wiki/index" ? "page" : undefined}>
          <Icone nome="lista" />
          Tudo
        </a>
        <button type="button" data-letra>
          <Icone nome="letra" />
          Letra
        </button>
      </div>
      <div id="gaveta" role="dialog" aria-labelledby="gaveta-titulo" hidden>
        <div class="gaveta-topo">
          <h2 id="gaveta-titulo" tabIndex={-1}></h2>
          <button type="button" id="gaveta-fechar" class="botao">
            Fechar
          </button>
        </div>
        <div class="rolavel" id="gaveta-corpo"></div>
        <button type="button" class="ha-mais" hidden>
          Há mais texto
        </button>
      </div>
      <template id="letra-opcoes">
        <div class="opcoes">
          {TAMANHOS.map(([valor, nome]) => (
            <button type="button" data-escala={valor}>
              <span class={`amostra ${valor}`}>Aa</span>
              {nome}
            </button>
          ))}
        </div>
        <h3>Cor do fundo</h3>
        <div class="opcoes duas">
          <button type="button" data-tema="light">
            Claro
          </button>
          <button type="button" data-tema="dark">
            Escuro
          </button>
        </div>
        <p class="nota">A escolha fica guardada neste aparelho.</p>
      </template>
    </>
  )
}

Letra.beforeDOMLoaded = preferencias
Letra.afterDOMLoaded = leitor

export default (() => Letra) satisfies QuartzComponentConstructor
