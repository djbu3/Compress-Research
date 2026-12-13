"""Export analytic envelopes from witness costs and empirical curves from saved rankings."""
from pathlib import Path
from collections import defaultdict
import csv,json
def load(f):return list(csv.DictReader(open('tables/'+f+'.csv')))
pairs=defaultdict(list)
for r in load('mirror'):pairs[r['seed']].append(tuple(int(r[k]) for k in ['c','d','u']))
def value(b,i):
    def pair(t):
        x,y,u=t
        return ((x<=b)+(y<=b) if i==0 else (min(x,y)<=b)+(u<=b))/2
    return 100*sum(sum(map(pair,a))/len(a) for a in pairs.values())/len(pairs)
left=[[round(value(b,i),5) for i in [0,1]] for b in range(151)]
captions=['Choose the question correctly','Send one common prefix']
palette=['#156d62','#bd5525','#525abb','#597386']
def draw():
    p=['<svg xmlns="http://www.w3.org/2000/svg" width="820" height="360" viewBox="0 0 820 360" role="img" aria-label="Maximum mean complete retrieval for separate and indistinguishable questions over 160 pairs"><rect width="820" height="360" rx="12" fill="#f0f5f2"/><g font-family="system-ui,sans-serif" font-size="14" fill="#1a3e4a">']
    p+=['<text x="30" y="33" font-size="20" font-weight="bold">When can two interpretations share one context?</text>']
    x=lambda b:70+(b-40)*6.3
    y=lambda v:278-v*1.78
    for i,s in enumerate(captions):
        xx=38+i*330
        p.append(f'<path d="M {xx} 62 h24" stroke="{palette[i]}" stroke-width="4"/><text x="{xx+33}" y="67">{s}</text>')
    for v in [0,25,50,75,100]:
        p.append(f'<text x="58" text-anchor="end" y="{y(v)+5}">{v}%</text><path stroke="#cbd9d6" d="M70 {y(v)} h693"/>')
    for b in [40,60,80,100,120,128,140,150]:
        p.append(f'<text x="{x(b)}" y="304" text-anchor="middle">{b}</text>')
    for i in [0,1]:
        path='M70 278 '+''.join(f'H{x(b):.1f} V{y(left[b][i]):.2f} ' for b in range(41,151))
        p.append(f'<path d="{path}" fill="none" stroke="{palette[i]}" stroke-width="4"/>')
    for b in [80,128]:
        px=x(b);py=y(left[b][1])
        p.append(f'<path d="M{px} 278 V{py}" stroke="#bd5525" stroke-dasharray="3 3"/><circle cx="{px}" cy="{py}" r="5" fill="#bd5525"/><text x="{px-10}" y="{py-9}" text-anchor="end">{left[b][1]:.2f}%</text>')
    p+=['<text x="415" y="337" text-anchor="middle">Retrieved tokens · exact limits averaged over 24 histories</text></g></svg>']
    Path('limits.svg').write_text(''.join(p))
draw()
ks=['posterior:linear-list','posterior:linear-exact','net:linear','route:defer']
obs=[[round(100*int(r[k])/960,4) for k in ks] for r in load('cutoffs') if int(r['budget'])<=150]
spec=dict(bounds=left,ordinary=[[0]*4]+obs,colors=palette,keys=['Linear list','Exact at 80','One prediction','Text walk'],boundkeys=captions)
html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Evidence budgets</title>
<style>
body{font:16px/1.48 system-ui;color:#203c4c;margin:0 auto;padding:12px 15px;max-width:960px;background:#f8f8f4}h1{font:600 32px/1.1 Georgia;color:#143345;margin:0 0 14px}h2{font-size:18px;margin:0}p{margin:.6em 0}button{padding:5px 12px;cursor:pointer;font:inherit;color:#13534c;border:1px solid #6e9990;background:#fff;border-radius:5px}button:hover,button:focus{background:#e6f0ea}input{width:100%;accent-color:#116357}.box{padding:12px 15px;background:#fff;border:1px solid #cbdbd7;margin:14px 0;border-radius:10px}.cards{display:flex;flex-wrap:wrap;gap:9px 25px;font-size:14px}.cards b{font-size:21px;display:block;font-variant-numeric:tabular-nums}svg{width:100%;display:block}small{color:#466567}label{display:inline-block;padding:5px 0;margin-right:1em}output{font-weight:bold}
</style>
<h1>How much evidence fits?</h1><p>Two questions differ in the order of the relationships they ask about. Each requires three records. A ranker that sees only word counts gives both questions the same list.</p>
<label for="budget">Retrieved context · <output id="value">80</output> tokens</label>
<button onclick="setBudget(64)">64</button> <button onclick="setBudget(80)">80</button> <button onclick="setBudget(128)">128</button> <button onclick="setBudget(134)">134</button>
<input type="range" id="budget" min="40" max="150" value="80" step="1">
<div class="box"><h2>Exact ceilings for 160 mirrored pairs</h2><small>Computed from verified costs of alternative routes and their unions. Both lines average histories equally.</small><div id="limits"></div><p id="note" aria-live="polite"></p></div>
<div class="box"><h2>Measured retrieval on 960 ordinary questions</h2><small>Same 24 histories with shifted language. Prefixes of four frozen rankings. Each system retained every fact.</small><div id="empirical"></div><p id="diff"></p></div>
<p>Changing this slider only changes how much of an existing order is delivered. The ordinary score uses the stored first-completion token count for each item. The upper plot uses the best possible order for each budget. The two plots address different questions.</p>
<script>
const data=SPEC,el=id=>document.getElementById(id),input=el('budget'),pct=x=>x.toFixed(2)+'%';
function figure(id,series,names,b){
 const X=x=>60+(x-40)*6,Y=y=>207-1.87*y;
 let s='<svg viewBox="0 0 754 244" aria-hidden="true" font-size="15" fill="#355667">';
 for(let v of [0,25,50,75,100])s+='<path d="M60 '+Y(v)+'h660" stroke="#d6e3df"/><text x="49" text-anchor="end" y="'+(Y(v)+5)+'">'+v+'%</text>';
 for(let t of [40,60,80,100,120,140,150])s+='<text x="'+X(t)+'" y="233" text-anchor="middle">'+t+'</text>';
 s+='<path d="M'+X(b)+' 10V207" stroke="#486061" stroke-dasharray="4 4"/>';
 names.forEach((name,i)=>{
 let d='M60 '+Y(series[40][i]);for(let t=41;t<=150;t++)d+=' H'+X(t)+' V'+Y(series[t][i]);
 s+='<path d="'+d+'" fill="none" stroke="'+data.colors[i]+'" stroke-width="3"/><circle r="5" cx="'+X(b)+'" cy="'+Y(series[b][i])+'" fill="'+data.colors[i]+'"/>';
 });
 el(id).innerHTML=s+'</svg><div class="cards">'+names.map((n,i)=>'<span>'+n+'<b style="color:'+data.colors[i]+'">'+pct(series[b][i])+'</b></span>').join('')+'</div>';
}
function setBudget(b){
 input.value=b;el('value').textContent=b;
 figure('limits',data.bounds,data.boundkeys,b);figure('empirical',data.ordinary,data.keys,b);
 const [a,c]=data.bounds[b];
 el('note').textContent=b<61?'No route fits.':b<69?'Some questions still need more tokens even with perfect ranking.':b<122?'Every question fits alone. No common prefix can cover both routes for any pair.':b<134?'Some unions now fit. The gap between the ceilings is '+(a-c).toFixed(2)+' points.':'All unions fit. Complete delivery no longer proves the ranker distinguished either order.';
 const z=data.ordinary[b];el('diff').textContent='Linear list minus exact at this budget is '+(z[0]-z[1]).toFixed(2)+' percentage points.';
}
input.addEventListener('input',()=>setBudget(+input.value));setBudget(80);
</script></html>'''
Path('EXPLORER.html').write_text(html.replace('SPEC',json.dumps(spec)))
