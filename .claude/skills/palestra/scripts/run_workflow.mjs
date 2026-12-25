// Executor retomável do workflow `palestra-dossie` — para quando a tool Workflow
// não estiver disponível na sessão (foi o caso nos runs de 2026-09-04 e 09-12).
//
// Executa o PRÓPRIO `.claude/workflows/palestra-dossie.js` (orquestração, lotes,
// reconciliação e contagem de agentes são os de verdade); só `agent()` é
// substituído. Cada chamada procura `<estado>/results/<label>.json`; se não
// houver — ou se o que houver não validar no schema —, grava o prompt (com o
// schema anexado) em `<estado>/prompts/` e SUSPENDE o run. O
// main-session despacha os pendentes como subagentes (mesmo prompt, mesmo
// modelo), grava os JSON e roda isto de novo — que avança até o próximo estágio.
//
// O estado em disco é o que torna o run retomável: um 429 no meio de um estágio
// custa relançar os agentes que faltaram, não o run inteiro.
//
//   node .claude/skills/palestra/scripts/run_workflow.mjs --args <args.json> [--estado <dir>]
//   node .claude/skills/palestra/scripts/run_workflow.mjs --args <args.json> --stub   # smoke test sem token
import fs from 'node:fs'
import path from 'node:path'

const argv = process.argv.slice(2)
const opt = (nome, padrao) => {
  const i = argv.indexOf(nome)
  return i >= 0 && argv[i + 1] ? argv[i + 1] : padrao
}
const STUB = argv.includes('--stub')
const REPO = path.resolve(opt('--repo', process.cwd()))
const ARGS = path.resolve(opt('--args', 'args.json'))
const ESTADO = path.resolve(opt('--estado', path.join(path.dirname(ARGS), 'estado')))

for (const sub of ['prompts', 'results']) fs.mkdirSync(path.join(ESTADO, sub), { recursive: true })

const src = fs.readFileSync(path.join(REPO, '.claude/workflows/palestra-dossie.js'), 'utf8')
const corpo = src.replace(/^export const meta/m, 'const meta')

const safe = l => String(l).replace(/[^a-zA-Z0-9_-]+/g, '_')
class Pendente extends Error {}
const pendentes = []
const gasto = []

// Fixture mínima conforme o schema, para o smoke test. Alguns campos ganham
// valor realista (locus, sigla/ref) porque a orquestração os PARSEIA — é assim
// que o modo stub exercita a extração de locus e a reconciliação por eco.
const SEMENTES = { fonte: 'ESE, cap. XVII, item 3', sigla: 'LE', ref: 'q. 642', titulo: 'Caso de teste', afirmacao: 'afirmação de teste' }
function fixture(schema, nome) {
  if (!schema || !schema.type) return SEMENTES[nome] || 'x'
  if (schema.enum) return schema.enum[0]
  switch (schema.type) {
    case 'object': {
      const o = {}
      for (const [k, v] of Object.entries(schema.properties || {})) o[k] = fixture(v, k)
      return o
    }
    case 'array': return [fixture(schema.items, nome)]
    case 'boolean': return true
    case 'integer': case 'number': return 0
    default: return SEMENTES[nome] || 'x'
  }
}

// Validador do subconjunto de JSON Schema que o workflow usa (type, properties,
// required, items, enum, additionalProperties: false, minItems). A tool Workflow
// real impõe o schema; aqui, sem isto, um agente que inventa campos zera o
// estágio em silêncio — em 2026-10-17 o crítico de casos aprovou 4 e o log
// registrou "0/7 aprovados".
function validar(v, schema, onde = '$') {
  if (!schema || !Object.keys(schema).length) return []
  if (schema.enum && !schema.enum.includes(v)) return [`${onde}: ${JSON.stringify(v)} fora de ${JSON.stringify(schema.enum)}`]
  const tipos = schema.type ? [].concat(schema.type) : []
  const ehTipo = t => ({
    object: v !== null && typeof v === 'object' && !Array.isArray(v),
    array: Array.isArray(v), string: typeof v === 'string', boolean: typeof v === 'boolean',
    number: typeof v === 'number', integer: Number.isInteger(v), null: v === null,
  })[t]
  if (tipos.length && !tipos.some(ehTipo)) return [`${onde}: esperado ${tipos.join('|')}, veio ${v === null ? 'null' : Array.isArray(v) ? 'array' : typeof v}`]
  const erros = []
  if (Array.isArray(v)) {
    if (schema.minItems && v.length < schema.minItems) erros.push(`${onde}: mínimo de ${schema.minItems} itens, vieram ${v.length}`)
    v.forEach((x, i) => erros.push(...validar(x, schema.items, `${onde}[${i}]`)))
  } else if (v !== null && typeof v === 'object') {
    const props = schema.properties || {}
    for (const k of schema.required || []) if (!(k in v)) erros.push(`${onde}.${k}: campo obrigatório ausente`)
    for (const [k, x] of Object.entries(v)) {
      if (props[k]) erros.push(...validar(x, props[k], `${onde}.${k}`))
      else if (schema.additionalProperties === false) erros.push(`${onde}.${k}: campo fora do schema`)
    }
  }
  return erros
}

const comSchema = (prompt, schema) => !schema ? prompt : `${prompt}

---

## Formato de saída (OBRIGATÓRIO)

Grave **um único JSON** que valide neste JSON Schema: mesmos nomes de campo, sem
campo inventado, sem renomear nem traduzir chave. O executor valida o arquivo e
recusa avançar se ele não bater.

\`\`\`json
${JSON.stringify(schema, null, 1)}
\`\`\`
`

async function agent(prompt, opts = {}) {
  const label = opts.label || `anon${gasto.length}`
  gasto.push({ label, model: opts.model || 'sessao', phase: opts.phase, chars: prompt.length })
  if (STUB) return fixture(opts.schema)
  const res = path.join(ESTADO, 'results', `${safe(label)}.json`)
  let erros = []
  if (fs.existsSync(res)) {
    let dado
    try { dado = JSON.parse(fs.readFileSync(res, 'utf8')) } catch (e) { erros = [`JSON inválido: ${e.message}`] }
    if (!erros.length) erros = validar(dado, opts.schema)
    if (!erros.length) return dado
  }
  fs.writeFileSync(path.join(ESTADO, 'prompts', `${safe(label)}.md`), comSchema(prompt, opts.schema))
  fs.writeFileSync(path.join(ESTADO, 'prompts', `${safe(label)}.schema.json`), JSON.stringify(opts.schema || {}, null, 1))
  pendentes.push({ label, arquivo: safe(label), model: opts.model || 'sessao', chars: prompt.length, ...(erros.length ? { erros } : {}) })
  throw new Pendente(label)
}

async function parallel(thunks) {
  const rs = await Promise.allSettled(thunks.map(t => t()))
  const outro = rs.find(r => r.status === 'rejected' && !(r.reason instanceof Pendente))
  if (outro) throw outro.reason
  if (rs.some(r => r.status === 'rejected')) throw new Pendente('parallel')
  return rs.map(r => r.value)
}

const logs = []
const log = m => { logs.push(m); console.log(`[log] ${m}`) }
const phase = p => console.log(`[fase] ${p}`)

const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor
const executar = new AsyncFunction('args', 'budget', 'log', 'phase', 'agent', 'parallel', corpo)

// O runtime real entrega `args` como string JSON — exercitar esse caminho.
const args = fs.readFileSync(ARGS, 'utf8')

try {
  const out = await executar(args, null, log, phase, agent, parallel)
  const saida = path.join(ESTADO, 'output.json')
  fs.writeFileSync(saida, JSON.stringify(out, null, 1))
  fs.writeFileSync(path.join(ESTADO, 'pendentes.json'), '[]')
  console.log(`\nCONCLUÍDO — ${saida} (meta.agentes=${out && out.meta && out.meta.agentes}${STUB ? '; modo STUB, sem token gasto' : ''})`)
} catch (e) {
  if (!(e instanceof Pendente)) { console.error(e); process.exit(1) }
  fs.writeFileSync(path.join(ESTADO, 'pendentes.json'), JSON.stringify(pendentes, null, 1))
  console.log(`\nPENDENTES (${pendentes.length}) — despachar como subagentes e rodar de novo:`)
  for (const p of pendentes) {
    console.log(`  ${p.label}  model=${p.model}  prompt=${p.chars} chars`)
    console.log(`    prompt: ${path.join(ESTADO, 'prompts', p.arquivo)}.md`)
    console.log(`    grave:  ${path.join(ESTADO, 'results', p.arquivo)}.json`)
    if (p.erros) {
      console.log(`    RECUSADO — o resultado gravado não bate com o schema (${p.erros.length}):`)
      for (const e of p.erros.slice(0, 8)) console.log(`      - ${e}`)
    }
  }
}
fs.appendFileSync(path.join(ESTADO, 'log.txt'), logs.join('\n') + '\n---\n')
