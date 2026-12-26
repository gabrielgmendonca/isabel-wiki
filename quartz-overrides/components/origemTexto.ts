// De onde vem o texto da página. Kardec e a Bíblia são transcrição da edição
// citada; o resto é síntese escrita com IA, e só leva a marca de revisada quando
// uma pessoa a leu e preencheu `revisao_humana:` no frontmatter.
import { QuartzPluginData } from "../plugins/vfile"

/** página de texto integral (capítulo de Kardec ou do Novo Testamento) */
export const INTEGRAL = /^wiki\/(pentateuco|biblia)\/[^/]+\/(?!index$)/

export function proveniencia(fileData: QuartzPluginData): string | null {
  const slug = fileData.slug ?? ""
  if (INTEGRAL.test(slug)) return "Texto transcrito da edição citada, sem intervenção de IA no conteúdo."
  // índices e páginas sobre o próprio site
  if (!slug.startsWith("wiki/") || /^wiki\/(pentateuco|biblia)\/|\/index$|^wiki\/sobre$/.test(slug)) return null
  const fm = fileData.frontmatter
  const lida = String(fm?.revisao_humana ?? "").slice(0, 10)
  // editada depois de lida, a página volta a "sem revisão" sozinha
  if (lida && lida >= String(fm?.atualizado_em ?? "").slice(0, 10)) {
    return `Escrito com ajuda de inteligência artificial e revisado por pessoa em ${lida.split("-").reverse().join("/")}.`
  }
  return "Escrito com ajuda de inteligência artificial, ainda sem revisão humana completa: confira nas fontes."
}
