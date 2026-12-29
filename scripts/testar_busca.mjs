#!/usr/bin/env node
/* Confere a busca do site já construído com as consultas de data/busca-casos.json.
 *
 *   node scripts/testar_busca.mjs /tmp/quartz            # roda todos os casos
 *   node scripts/testar_busca.mjs /tmp/quartz "carma"    # mostra o que uma consulta traz
 *
 * Caso perdido só avisa (página nova pode mudar a ordem com razão); abaixo de MINIMO
 * dos casos certos, sai com código 1: aí é a busca que quebrou. `trecho` lista as âncoras
 * boas no Pentateuco: conta quando a página esperada é de Kardec e deve abrir numa delas.
 */
import { readFileSync } from "node:fs"
import { join, resolve } from "node:path"
import { pathToFileURL } from "node:url"

// os casos incluem falhas conhecidas (ROADMAP §6): folga para uma página nova não travar o deploy
const MINIMO = 0.85
const quartz = resolve(process.argv[2] ?? "/tmp/quartz")
const consultas = process.argv.slice(3)
const json = (p) => JSON.parse(readFileSync(p, "utf-8"))
const estatico = (nome) => json(join(quartz, "public/static", nome))

const { criarBusca, GRUPOS } = await import(
  pathToFileURL(join(quartz, "quartz/components/scripts/busca.ts")).href
)
const secoes = estatico("busca/secoes.json")
const busca = criarBusca(estatico("contentIndex.json"), estatico("buscas.json"), secoes)
for (const g of GRUPOS) await busca.juntarTexto(estatico(`busca/texto-${g}.json`))

const ancora = (a) => secoes[a.slug][a.secao][0]
const endereco = (a) => a.slug + (ancora(a) && `#${ancora(a)}`)

if (consultas.length > 0) {
  for (const c of consultas) {
    const r = busca.referencia(c)
    console.log(`\n${c}\n  ${[...(r ? [r] : []), ...busca.buscar(c, 8)].map(endereco).join("\n  ") || "(nada)"}`)
  }
} else {
  const casos = json(new URL("../data/busca-casos.json", import.meta.url))
  let certos = 0
  let trechos = 0
  let trechosCertos = 0
  for (const { consulta, espera, ate, trecho } of casos) {
    const achou = busca.referencia(consulta) ? [busca.referencia(consulta)] : busca.buscar(consulta, ate)
    const certo = achou.find((a) => espera.includes(a.slug))
    if (certo) certos++
    else console.log(`::warning::busca "${consulta}": esperava ${espera.join(" ou ")} até o ${ate}º; veio ${achou.map(endereco).join(", ") || "nada"}`)
    const deKardec = trecho && achou.find((a) => espera.includes(a.slug) && a.slug.startsWith("wiki/pentateuco/"))
    if (deKardec) {
      trechos++
      if (trecho.includes(ancora(deKardec))) trechosCertos++
      else console.log(`::warning::busca "${consulta}": abriu em ${endereco(deKardec)}; esperava ${trecho.join(", ")}`)
    }
  }
  console.log(`busca: ${certos} de ${casos.length} consultas trazem a página esperada; ${trechosCertos} de ${trechos} abrem no trecho esperado`)
  if (certos < MINIMO * casos.length) {
    console.log(`::error::busca abaixo de ${MINIMO * 100}% dos casos`)
    process.exit(1)
  }
}
