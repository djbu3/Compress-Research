const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const h=fs.readFileSync('EXPLORER.html','utf8'),els={rank:{value:'pair'},x:{value:'tokens'},y:{value:'b256'}}
const document={getElementById:k=>els[k]??={}}
const src=h.split('<script>')[1].split('</script>')[0]
vm.runInNewContext(src+`
for(const rank of ['pair','dense'])for(const x of ['tokens','deployed','maint'])for(const y of ['full','k1','k3','k5','k10','k20','b128','b256','b512','b1000']){
 el('rank').value=rank;el('x').value=x;el('y').value=y;choose('Atomic')
 assert.equal((el('chart').innerHTML.match(/<circle/g)||[]).length,45)
 assert(!/undefined|NaN/.test(el('chart').innerHTML+el('rows').innerHTML))
 assert(el('stat').textContent.includes('Atomic'))
}
`,{document,assert})
console.log('60 chart configurations passed in a simulated DOM')
