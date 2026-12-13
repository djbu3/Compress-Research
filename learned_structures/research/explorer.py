"""Build a self-contained, browser-only explorer from saved predictions."""
from pathlib import Path
import json,gzip,csv
from cases import getworld
views={'newlex':'New, shared words','test':'Familiar words','renamed':'Invented, shared words','aliases':'Unrelated question names','filler':'Invented words + Foz.','newsyntax':'Unfamiliar sentence patterns'}
models={'ptrMask':'Learned key copy','ptrClosedMask':'Same weights, class only','ptrKeyRule':'Unknown-word fallback','near':'Nearest template','ptrRandom':'Random mask training','ptrCopy':'No mask training','cnn':'Pooled CNN','transformer':'Transformer','linear':'Linear','hand':'Handwritten grammar','oracle':'Oracle'}
data={v:{} for v in views}
for d in csv.DictReader(open('tables/test.csv')):
    if d['fit']=='17' and float(d['lr'])==.012 and d['method'] in models:
        data[d['case']][d['method']]={x:float(d[x]) for x in 'bind extract recall full program query_only exact pair tokens bytes'.split()}
examples={}
for v in views:
    w=getworld(v,0)[1]
    examples[v]=[]
    files={m:json.load(gzip.open(f'results/final-test/{m}_17_0.012_{v}.gz'))['rows'][0] for m in models}
    for i,q in enumerate(w[2]):
        witness=[next(x for (_,lines),g in zip(w[0],w[1]) for x,f in zip(lines,g) if f==edge) for edge in q[5]]
        examples[v].append([q[0],witness,{m:[z['expected'],z['parsed'],z['got'],z['exact'],z['full']] for m,r in files.items() for z in [r['items'][i]]}])
# Verify localization behind the fallback comparison from individual saved records.
def trial(m,c):return json.load(gzip.open(f'results/final-test/{m}_17_0.012_{c}.gz'))['rows']
from collections import Counter
counts=Counter()
for a,b in zip(trial('ptrMask','newlex'),trial('ptrKeyRule','newlex')):
    for p,q in zip(a['items'],b['items']):
        mixed=p['cat']=='family' and p['hop']>1
        counts[mixed,p['exact'],q['exact']]+=1
        assert mixed or p['exact']==q['exact']
assert counts[True,1,0]==12 and counts[True,0,0]==4
print('mixed,copy,fallback',dict(counts))
page='''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>Inspect the evidence</title>
<style>
*{box-sizing:border-box}body{color:#193746;background:#f8f8f4;font:15px/1.45 system-ui,sans-serif;margin:4px auto 5px;max-width:1040px}h1,h2{font:normal 30px/1.13 Georgia,serif;margin:6px 0 13px}h2{font-size:23px}p{margin:6px 0 13px}section{background:white;border:1px solid #cbdedb;padding:18px;border-radius:12px;margin:12px 0}.line{display:grid;grid-template-columns:1fr 1fr;gap:14px}label,small{display:block;font-size:12px;color:#496565}select{font:inherit;color:#103d46;background:#fff;border:1px solid #90aaa8;padding:8px;border-radius:5px;width:100%;max-width:100%}label{font-weight:650;margin-bottom:4px}.bar{display:grid;grid-template-columns:150px minmax(40px,1fr) 75px;gap:10px;align-items:center;font-size:14px;margin:6px 0}.bar b{text-align:right;font-variant-numeric:tabular-nums}.rail{height:12px;background:#e5ecee;border-radius:4px}.rail i{display:block;height:100%;border-radius:4px;background:#167b70}.legend{background:#e8f2ef;padding:11px;border-radius:6px;margin:10px 0;color:#174c48}article{border-left:2px solid #c0814f;padding-left:12px;margin:14px 0}article div{font:14px/1.55 ui-monospace,monospace;white-space:pre-wrap;overflow-wrap:anywhere}article b{display:block;font-size:13px;color:#31585d;margin-top:8px}@media(max-width:590px){.line{grid-template-columns:1fr}.bar{grid-template-columns:119px 1fr 61px;font-size:12px;gap:6px}section{padding:10px}}
</style><h1>Where does a path break?</h1>
<p>Change the language while holding the underlying facts fixed. Each view covers the same eight histories and 336 requests.</p>
<div class=line><div><label for=v>Language intervention</label><select id=v></select></div><div><label for=m>Writer and reader</label><select id=m></select></div></div>
<section><div id=bars></div><div class=legend id=memory></div><small>Different denominators apply. Reports count occurrences. Facts count unique tuples. Questions count paths. Pairs require both orders correct. The perfect reader supplies only the program.</small></section>
<section><h2>Trace one request</h2><label for=q>First held-out graph · history 9000</label><select id=q></select><p id=question style="font:20px/1.4 Georgia;margin:13px 0"></p><div id=status class=legend></div><article id=trace></article>
<small>All examples come from the frozen traces. One utterance is shown per required edge. The stored month on an edge can precede the question month. The output preview shows up to three edges. The final verdict checks the entire route.</small></section>
<script>
const [views,models,data,examples]=PAYLOAD;
const elem=id=>document.getElementById(id);
const select=(id,d)=>{elem(id).innerHTML=Object.entries(d).map(([k,v])=>'<option value="'+k+'">'+v+'</option>').join('')};
select('v',views);select('m',models);
const statuses=['confirmed','possible','denied'], months=['January','April'], rel=x=>typeof x==='number'?['mentor','partner','parent'][x]:x;
const path=fs=>fs.map(([a,r,b,t,s])=>a+' → '+rel(r)+' → '+b+'  ·  '+months[t]+' / '+statuses[s]).join('\\n')||'No complete route';
function draw(){
 const v=elem('v').value,m=elem('m').value,r=data[v][m],n=Number(elem('q').value||0);
 const labels={bind:'Actors bound',extract:'Reports exact',recall:'Facts retained',full:'Evidence in store',program:'Program correct',query_only:'Perfect reader',exact:'Exact path',pair:'Both orders'};
 elem('bars').innerHTML=Object.entries(labels).map(([k,name])=>'<div class="bar"><span>'+name+'</span><div class="rail"><i style="width:'+(100*r[k])+'%;background:'+(k==='exact'?'#c2793e':'#167b70')+'"></i></div><b>'+(100*r[k]).toFixed(2)+'%</b></div>').join('');
 elem('memory').textContent='Mean state  ·  '+r.tokens.toFixed(1)+' tokens  ·  '+r.bytes.toFixed(1)+' packed bytes  ·  '+Math.round(336*r.exact)+' of 336 paths correct';
 select('q',examples[v].map(([q],i)=>String(i+1)+'  ·  '+q));elem('q').value=String(n);
 const [q,lines,out]=examples[v][n],[gold,p,got,ok,full]=out[m];
 elem('question').textContent=q;elem('status').textContent=(full?'All required records present':'At least one required record missing')+'  /  '+(ok?'Exact route':'Wrong or incomplete route');
 elem('status').style.background=ok?'#e8f2ef':'#fff1df';elem('trace').innerHTML='';
 const stages={'Visible source reports':lines.join('\\n'),'Required route':path(gold),'Reader program':[p[0],...p[1].map(rel),months[p[2]],statuses[p[3]]].join('  ·  '),'Returned route':path(got)};
 for(const [k,value] of Object.entries(stages)){for(const [tag,t] of [['b',k],['div',value]]){const a=document.createElement(tag);a.textContent=t;elem('trace').append(a)}}
}
for (const id of ['v','m','q']) elem(id).onchange=draw;draw()
</script></html>'''
Path('EXPLORER.html').write_text(page.replace('PAYLOAD',json.dumps([views,models,data,examples],separators=(',',':')).replace('<',r'\u003c')))
