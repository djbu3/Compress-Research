from pathlib import Path
import json,csv
def get(k):return [{c:float(x[c]) if c!='method' else x[c] for c in 'method tokens deployed full b128 b256 b512 b1000 k1 k3 k5 k10 k20 maint'.split()} for x in csv.DictReader(open('tables/'+k+'.csv')) if x['kind']=='positive']
data={k:get(k) for k in ['pair','dense']}
Path('EXPLORER.html').write_text("""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>Storage and complete delivery</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#fafaf7;color:#123847;font:15px/1.5 system-ui,sans-serif}main{max-width:1020px;margin:auto;padding:10px 12px}label{display:flex;flex-direction:column;font-size:.84em;font-weight:650}select{color:inherit;padding:7px 10px;background:white;border:1px solid #c0d1d3;border-radius:6px;font:inherit;font-size:14px}.selects{display:flex;flex-wrap:wrap;gap:12px}svg{width:100%;background:white;border:1px solid #dce5e4;border-radius:9px;display:block}text{font:14px system-ui;fill:#355261}circle{cursor:pointer}circle:hover,circle:focus{stroke:#031e2c;stroke-width:3px}.stat{padding:10px 12px;margin:14px 0;border-left:4px solid #bc532e;background:#fff3e8;font-variant-numeric:tabular-nums}.wrap{overflow:auto}table{border-collapse:collapse;width:100%;text-align:right;font-variant-numeric:tabular-nums;font-size:.94em}th,td{padding:6px 9px;border-bottom:1px solid #dee6e4;white-space:nowrap}td:first-child,th:first-child{text-align:left}button{font:inherit;color:#00635a;text-decoration:underline;border:none;background:transparent;cursor:pointer}tr.focus{background:#ffeadb}h2{margin:0 0 5px;font-size:23px}p{margin:6px 0 12px}small{color:#47606d}
</style>
<main><h2>What does more memory buy?</h2><p>Choose a budget and compare all 45 policies. The curve connects the best observed values at increasing cost. Points below it can still preserve more evidence in storage.</p>
<div class=selects>
<label>Retriever<select id=rank><option value=pair>BM25 + pair reranking</option><option value=dense>Dense singleton keys</option></select></label>
<label>Cost<select id=x><option value=tokens>Storage tokens</option><option value=deployed>Deployment bytes</option><option value=maint>Model tokens per update</option></select></label>
<label>Measure<select id=y><option value=b256>Recall at 256 tokens</option><option value=full>Full preservation</option><option value=b128>Recall at 128 tokens</option><option value=b512>Recall at 512 tokens</option><option value=b1000>Recall at 1,000 tokens</option><option value=k1>Recall @1</option><option value=k3>Recall @3</option><option value=k5>Recall @5</option><option value=k10>Recall @10</option><option value=k20>Recall @20</option></select></label>
<label>Highlight<select id=arm></select></label></div><div class=stat aria-live=polite id=stat></div><div id=chart></div>
<p><small>Orange highlights the selection. Dark green shows the observed two-dimensional frontier. Each percentage is a mean across seven exposed histories. The chart uses the common date header for raw. Factoring speakers separately reduces its cost to 17,907 tokens. Vertical scales adjust to the selected measure.</small></p>
<div class=wrap><table><thead><tr><th>Policy</th><th>Tokens</th><th>Bytes</th><th>Model / update</th><th>Full</th><th>Selected %</th><th>Δ vs E0</th></tr></thead><tbody id=rows></tbody></table></div></main>
<script>
const data="""+json.dumps(data,separators=(',',':'))+"""
const el=id=>document.getElementById(id),fmt=x=>Math.round(x).toLocaleString('en-US'),pp=x=>(x>0?'+':'')+x.toFixed(2)
el('arm').innerHTML=data.pair.map(r=>'<option>'+r.method+'</option>').join('')
el('arm').value='E5-50'
function choose(k){el('arm').value=k;render()}
function render(){
 const x=el('x').value,y=el('y').value,a=el('arm').value
 const rows=[...data[el('rank').value]].sort((r,s)=>r[x]-s[x]||s[y]-r[y]),r=rows.find(q=>q.method===a),base=rows.find(q=>q.method==='E0')
 const xx=rows.map(d=>d[x]),yy=rows.map(d=>d[y])
 const low=Math.floor(Math.min(...yy)/5)*5,hi=Math.ceil(Math.max(...yy)/5)*5,loX=Math.max(0,Math.min(...xx)*.92),hiX=Math.max(...xx)*1.05
 const X=z=>64+710*(z-loX)/(hiX-loX),Y=z=>292-266*(z-low)/(hi-low)
 let str='<svg viewBox="0 0 815 342" role="img" aria-label="Cost against complete evidence percentage. Exact values in table below.">'
 for(let j=0;j<=4;j++){
  let v=low+j*(hi-low)/4,u=loX+j*(hiX-loX)/4
  str+='<path stroke="#dce4e3" d="M64 '+Y(v)+' H774"/><text x="55" y="'+(Y(v)+5)+'" text-anchor="end">'+v.toFixed(1)+'%</text><text x="'+X(u)+'" y="320" text-anchor="middle">'+fmt(u)+'</text>'
 }
 let best=-1;const front=rows.filter(z=>{if(z[y]<=best)return false;best=z[y];return true})
 str+='<polyline fill="none" stroke="#086d63" stroke-width="1.8" points="'+front.map(z=>X(z[x])+','+Y(z[y])).join(' ')+'"/>'
 for(const z of [...rows.filter(d=>d!==r),r]){
   const info=z.method+' · '+fmt(z[x])+' / '+z[y].toFixed(2)+'%'
   str+='<circle data-name="'+z.method+'" fill="'+(z===r?'#c44b1b':front.includes(z)?'#046859':'#809cac')+'" stroke="white" stroke-width="1" cx="'+X(z[x])+'" cy="'+Y(z[y])+'" r="'+(z===r?8:5)+'"><title>'+info+'</title></circle>'
 }
 el('chart').innerHTML=str+'</svg>'
 el('stat').textContent=a+'  ·  '+fmt(r[x])+' cost  ·  '+r[y].toFixed(2)+'%  ·  '+pp(r[y]-base[y])+' points vs E0  ·  '+(front.includes(r)?'on frontier':'off frontier')
 el('rows').innerHTML=rows.map(z=>'<tr class="'+(z===r?'focus':'')+'"><td><button data-name="'+z.method+'">'+z.method+'</button></td>'+[fmt(z.tokens),fmt(z.deployed),fmt(z.maint),z.full.toFixed(2),z[y].toFixed(2),pp(z[y]-base[y])].map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')
}
for(const k of ['rank','x','y','arm'])el(k).onchange=render
for(const k of ['chart','rows'])el(k).onclick=e=>{if(e.target.dataset.name)choose(e.target.dataset.name)}
render()
</script></html>""")
