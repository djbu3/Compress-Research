// Offline rendering smoke with a tiny substitute DOM. No packages required.
const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert');
const src=fs.readFileSync('EXPLORER.html','utf8').split('<script>')[1].split('</script>')[0]
const entries={v:{value:'newlex'},m:{value:'ptrMask'},q:{value:'0'}};
const document={getElementById(id){return entries[id]??={style:{},append(){}}},createElement(){return {}}}
const ctx=vm.createContext({document,console})
vm.runInContext(src,ctx)
assert(entries.memory.textContent.includes('330 of 336'))
vm.runInContext("for(const v in views)for(const m in models)for(const q of [0,1,20,41]){elem('v').value=v;elem('m').value=m;elem('q').value=q;draw()}",ctx)
entries.v.value='aliases';entries.m.value='ptrMask';entries.q.value='1';entries.q.onchange()
assert(entries.memory.textContent.includes('14 of 336'));assert(entries.status.textContent.includes('Wrong'))
console.log('Explorer passed across 6 views x 11 systems x 4 traces')
