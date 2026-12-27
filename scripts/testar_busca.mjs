#!/usr/bin/env node
/* Confere a busca do site já construído com as consultas de data/busca-casos.json.
 *
 *   node scripts/testar_busca.mjs /tmp/quartz            # roda todos os casos
 *   node scripts/testar_busca.mjs /tmp/quartz "carma"    # mostra o que uma consulta traz
 *
 * Caso perdido só avisa (página nova pode mudar a ordem com razão); abaixo de MINIMO
 * dos casos certos, sai com código 1: aí é a busca que quebrou.
 */
import { readFileSync } from "node:fs"
import { join, resolve } from "node:path"
import { pathToFileURL } from "node:url"

const MINIMO = 0.9
const quartz = resolve(process.argv[2] ?? "/tmp/quartz")
const consultas = process.argv.slice(3)
const json = (p) => JSON.parse(readFileSync(p, "utf-8"))
const dados = (nome) => json(new URL(`../data/${nome}`, import.meta.url))

const { criarBusca } = await import(
  pathToFileURL(join(quartz, "quartz/components/scripts/busca.ts")).href
)
const busca = criarBusca(json(join(quartz, "public/static/contentIndex.json")), json(join(quartz, "public/static/buscas.json")))
await busca.pronta

if (consultas.length > 0) {
  for (const c of consultas) console.log(`\n${c}\n  ${busca.buscar(c, 8).join("\n  ") || "(nada)"}`)
} else {
  const casos = dados("busca-casos.json")
  let certos = 0
  for (const { consulta, espera, ate } of casos) {
    const achou = busca.buscar(consulta, ate)
    if (achou.some((s) => espera.includes(s))) certos++
    else console.log(`::warning::busca "${consulta}": esperava ${espera.join(" ou ")} até o ${ate}º; veio ${achou.join(", ") || "nada"}`)
  }
  console.log(`busca: ${certos} de ${casos.length} consultas trazem a página esperada`)
  if (certos < MINIMO * casos.length) {
    console.log(`::error::busca abaixo de ${MINIMO * 100}% dos casos`)
    process.exit(1)
  }
}
