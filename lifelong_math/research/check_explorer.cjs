// Dependency-free control flow test. Uses a small DOM shim, no layout testing.
const fs=require('node:fs'), path=require('node:path'), vm=require('node:vm'), assert=require('node:assert/strict')
const html=fs.readFileSync(path.join(__dirname,'..','EXPLORER.html'),'utf8')
assert(!/https?:\/\/|<script[^>]*src=|\bfetch\(/i.test(html))
const code=html.split('<script>')[1].split('</script>')[0], elements={}
const document={getElementById(id){
  if (!elements[id]) elements[id]={value:'', innerHTML:'',setAttribute(name,v){this[name]=v}}
  return elements[id]
}}
vm.runInNewContext(code+`
let total=0
for(const g of data.groups) {
 el('study').value=String(g.who)
 for(const k of ['arm','enc','tag']) el(k).value=g[k]
 el('study').onchange()
 assert.equal(current,g)
 for(const mode of ['both','diff']){
   el(mode).onclick()
   assert.equal((el('chart').innerHTML.match(/aria-pressed=/g)||[]).length,10)
   for(const key of data.cuts){
     el('row-'+key).onclick()
     assert.equal(cut,key)
     const h=el('detail').innerHTML
     assert(h.includes(signed(g.v[key][2])))
     assert.equal(h.includes('Forced competition'),g.who!==1)
     assert(!/undefined|NaN|Infinity/.test(h+el('chart').innerHTML))
     total++
   }
 }
 if(g.who===1){el('goto').onclick();assert.equal(current.who,0);assert.equal(current.tag,'all')}
}
for(const rank of ['bm25','e5','lexpair32']) for(const metric of ['deploy','tokens','writer','full','b256']){
 el('costRank').value=rank;el('metric').value=metric;el('metric').onchange()
 const s=el('costrows').innerHTML
 assert.equal((s.match(/<tr>/g)||[]).length,15)
 assert(!/undefined|NaN|Infinity/.test(s))
}
console.log('Validated',total,'control states, 15 cost-table combinations and 18 links to the single-route subset')
`,{document,assert,console})
