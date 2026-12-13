const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert')
const src=fs.readFileSync('EXPLORER.html','utf8').split('<script>')[1].split('</script>')[0]
let vars={v:'base',m:'paths',p:62,q:96,r:90,f:20,n:491}
let elements=Object.fromEntries(Object.entries(vars).map(([k,v])=>[k,{value:v}]))
const document={getElementById(id){return elements[id]??={}}}
vm.runInNewContext(src,{document})
assert(elements.bits.innerHTML.includes('236 B'))
assert(elements.opt.textContent.includes('24.85'))
assert(elements.msg.textContent.includes('23.05'))
for(const v of ['named','bad','base'])for(const m of ['paths','exact','any_support','forced','avgbytes','zavg']){
 elements.v.value=v;elements.m.value=m;elements.r.value=15;elements.r.oninput()
 assert(!elements.bars.innerHTML.includes('NaN'));assert(elements.opt.textContent.includes('immediately'))
}
console.log('18 empirical views, two stopping optima and combinatorial coding passed')
