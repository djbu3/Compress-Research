const assert=require('node:assert/strict'), fs=require('node:fs'),vm=require('node:vm')
class Node{
 constructor(name){
  this.name=name;this.dataset={};this.children=[];this._textContent='';this.value='';
 }
 remove(){}
 append(...values){for(const value of values){this.children.push(value);if(this.name==='select'&&this.children.length===1)this.value=value.value}}
 replaceChildren(...nodes){this.children=[];this.value='';this.append(...nodes)}
 setAttribute(k,v){this[k]=v}
 get textContent(){return this._textContent+this.children.map(c=>c.textContent).join(' ')}
 set textContent(s){this._textContent=String(s)}
}
const html=fs.readFileSync('/tmp/explorer-check.html','utf8')
const nodes={};for(const m of html.matchAll(/<([a-z0-9]+)[^>]+id="([^"]+)"/gi))nodes[m[2]]=new Node(m[1])
const data=JSON.parse(html.split('id="dataset">')[1].split('</script>')[0])
let expectedSessions=0
for(const group of Object.values(data))for(const trajectory of group){
  expectedSessions+=trajectory.rows.length
  trajectory.qa=Array.from({length:23},(_,i)=>({qid:i,category:i%5+1,question:'<script>alert(1)</script>',prediction:'&',score:i%2,in_tokens:1,out_tokens:1,seconds:1}))
}
nodes.dataset.textContent=JSON.stringify(data)
const document={getElementById:(s)=>nodes[s],createElement:n=>new Node(n),createElementNS:(_,n)=>new Node(n)}
function test(){
 let sessions=0
 for(const group of Object.keys(data)){
  run.value=group;run.onchange()
  for(const candidate of data[group]){
   conv.value=candidate.conv;conv.onchange()
   track.value=candidate.track;track.onchange()
   arm.value=candidate.arm;arm.onchange()
   assert.equal(chain,candidate)
   for(let k=0;k<chain.rows.length;k++){
     by('timeline').children[k].onclick()
     assert.equal(idx,k)
     for(const b of by('views').children){b.onclick();assert(detail.children.length)}
     assert(detail.textContent.includes('<script>alert(1)</script>'))
     detail.children[2].children[3].onclick()
     assert.equal(qaPage,1)
     let q=detail.children[2].children[0];q.value='Zero score';q.onchange()
     assert.equal(qaPage,0)
     filter='All'
     if(chain.rows[k].pool){
      tab='Candidates';renderTab()
      for(const b of detail.children[0].children)b.onclick()
     }
     sessions++
   }
  }
 }
 console.log('Synthetic navigation passed for '+sessions+' sessions / 5 views, including QA pagination.')
 assert.equal(sessions,expectedSessions)
}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0]+'\n('+test.toString()+')()', {document,Node,assert,console,expectedSessions})
