// Run every combination in the generated offline explorer with a minimal DOM.
const html = require("node:fs").readFileSync("EXPLORER.html","utf8")
const js = html.match(/<script>([\s\S]*?)<\/script>/)[1]
const fields = {}
const document = {
  getElementById: id => fields[id] ??= {
    value: ({ model: "large", outcome: "safe", cost: "data_bytes" })[id],
    addEventListener() {}
  }
}
const ctx = { document }
require("node:vm").runInNewContext(js,ctx,{ timeout: 1000 })
let n = 0
for (const m of ["small","large"]) {
  for (const k of ["safe","joint","support","positive","content","amb","changes","asks","after"]) {
    for (const c of ["writer_tokens","rerank_tokens","reader_tokens","data_bytes","decoded"]) {
      fields.model.value = m
      fields.outcome.value = k
      fields.cost.value = c
      ctx.update()
      const out = fields.rows.innerHTML
      if (/NaN|undefined/.test(out) || out.match(/class="row"/g).length !== 15) throw Error(k)
      n++
    }
  }
}
console.log(n, "display combinations passed")
