"""Build the standalone LoCoMo cost and evidence view from measured settings."""
from pathlib import Path
import csv, json, math, re
ROOT=Path(__file__).resolve().parents[1]
PAGE=r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>LoCoMo · Memory and retrieval frontier</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f5f6;color:#12283b;font:15px/1.5 system-ui,sans-serif}
main{width:min(1320px,96%);margin:auto;padding:28px 0 50px}h1,h2,p{margin:0 0 8px}h1{font-size:clamp(25px,3vw,36px);line-height:1.18;letter-spacing:-1px}h2{font-size:18px}small,.hint,footer{color:#52687a;font-size:13px}
header{margin-bottom:18px} .over{font-size:12px;font-weight:750;color:#0d7366;letter-spacing:2px;margin-bottom:6px}
section,aside{background:white;border:1px solid #d5e0e5;border-radius:14px;padding:17px;min-width:0}
.filters,.bar,.legend,.bar>div,.checks{display:flex;flex-wrap:wrap;align-items:center;gap:9px 18px}
.bar{justify-content:space-between}.filters{align-items:flex-end;gap:9px 12px}.filters label{display:grid;gap:4px;flex:1;min-width:136px}
label,summary{font-size:13px;font-weight:630}input,select,button{min-width:0;font:inherit;padding:8px;border:1px solid #b8c9d2;background:white;color:inherit;border-radius:7px}
input[type=checkbox]{accent-color:#087363}button,select,summary{cursor:pointer}button:hover{background:#e4f3f3}button:disabled{opacity:.42;cursor:default}
:focus-visible{outline:3px solid #a64208;outline-offset:2px}.checks{margin-top:13px}
.split{display:grid;grid-template-columns:minmax(0,1fr) 302px;gap:14px;margin:14px 0}
.legend{font-size:12px;gap:6px 13px;margin:5px 0}.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px}
svg{display:block;width:100%;height:342px;font:12px system-ui;color:#52687a;cursor:crosshair;touch-action:pan-y}
#hover{min-height:23px;color:#36536c;font-size:13px}aside{background:#102e41;color:#fff;padding:21px}
aside .over{color:#8bdcc7}aside h2{font-family:monospace;font-size:17px;overflow-wrap:anywhere}aside .hint{color:#c9d9e4}
#score{font-variant-numeric:tabular-nums;font-size:38px;font-weight:700;color:#a0efcf}
dl{display:grid;grid-template-columns:auto auto;gap:7px 0;font-size:14px}dd{text-align:right;margin:0;font-weight:650}
#scroll{overflow:auto}table{font-size:13px;width:100%;white-space:nowrap;border-collapse:collapse;text-align:right;font-variant-numeric:tabular-nums}
th,td{padding:7px 10px;border-bottom:1px solid #e6edef}th{background:#edf3f5}tr>*:first-child,tr>*:nth-child(2){text-align:left}tr.on{background:#def4ec}
tbody tr:hover{background:#f3f9fb}td button{font:600 13px monospace;color:#105073;padding:3px 4px;background:transparent;border:none}
.status{font-weight:700;color:#016656}.wide{margin:10px 0}.pager{font-size:13px}.hint{line-height:1.45}
details{margin-top:16px;padding:14px}details p{max-width:95ch;font-size:14px;margin:10px 0}summary{font-size:15px}
@media(max-width:840px){.split{grid-template-columns:1fr}aside{padding:15px}main{padding:14px 0}section{padding:12px}svg{height:310px}dl{gap:3px}aside h2{margin-bottom:0}}
</style></head><body><main>
<header><div class="over">LOCOMO &nbsp; / &nbsp; 07 HISTORIES &nbsp; / &nbsp; OFFLINE</div>
<h1>Memory cost and evidence recovery</h1>
<p>Explore <strong id="total"></strong> storage and retrieval settings. Each history has equal weight. Higher recall and lower cost are better.</p></header>
<section><div class="filters">
<label>Storage axis<select id="cost"><option value="tokens">Mean text tokens</option><option value="bytes">Deployment bytes</option></select></label>
<label>Macro outcome<select id="metric"><option value="full">Full memory</option>
<optgroup label="FactRecallAll · records"><option value="k1">@1 record</option><option value="k3">@3 records</option><option value="k5">@5 records</option><option value="k10">@10 records</option><option value="k20">@20 records</option></optgroup>
<optgroup label="FactRecallAll · tokens"><option value="b128">B = 128</option><option value="b256" selected>B = 256</option><option value="b512">B = 512</option><option value="b1000">B = 1,000</option></optgroup></select></label>
<label>Representation<select id="rep"><option value="">All memories</option><option>Raw</option><option>Events</option><option>Atoms</option><option>Direct</option><option>Joint</option></select></label>
<label>CE scores / query<select id="ce"><option value="">Any mean</option><option value="0">Zero</option><option value="10">At most 10</option><option value="32">At most 32</option><option value="96">At most 96</option><option value="+">Above zero</option></select></label>
<label id="limitlabel"><span id="unit">Max mean tokens</span><input type="number" step="any" min="0" placeholder="No limit" id="limit"></label>
<label>Find a setting<input id="query" type="search" placeholder="e.g. raw pair96"></label><button id="reset">Reset</button>
</div><div class="checks">
<label><input type="checkbox" id="protect" checked> Also preserve Full on frontier</label>
<label><input type="checkbox" id="only"> Show frontier only</label>
<label><input type="checkbox" id="log" checked> Log storage axis</label>
<strong id="counts" aria-live="polite"></strong></div></section>
<div class="split"><section>
<div class="bar"><h2 id="title"></h2><div id="legend" class="legend"></div></div>
<svg id="plot" role="img" aria-label="Recall versus mean storage. The table below lists every setting."></svg>
<div id="hover">Select a point to inspect it. Select again to cycle through overlapping settings.</div>
<div class="hint" id="rule"></div>
</section><aside id="detail"></aside></div>
<section><div class="bar"><h2>Settings</h2><div class="pager"><label>Order by <select id="sort"><option value="out">Highest outcome</option><option value="low">Lowest cost</option><option value="full">Highest Full</option><option value="ce">Fewest CE scores</option><option value="name">Name</option></select></label>
<button id="prev">Previous</button><span id="page"></span><button id="next">Next</button></div></div>
<p class="hint wide">Choose a memory name to locate it on the plot. Costs are means. The byte total includes the UTF-8 body and persistent vector keys. CE counts cross-encoder scores per query.</p>
<div id="scroll"><table><thead><tr><th>Memory</th><th>Retrieval</th><th>Frontier</th><th id="target">Selected %</th><th id="secondary">Full %</th><th>Tokens</th><th>Body B</th><th>Keys B</th><th>Total B</th><th>CE</th><th>Write + audit¹</th></tr></thead><tbody id="rows"></tbody></table></div>
<p class="hint wide">¹ Mean generation and verification tokens per update. Storage filters apply to mean endpoints, so a passing mean cannot certify a per-session cap.</p>
</section>
<details open><summary>Reading the frontier</summary>
<p>Full measures complete uncontested evidence anywhere in stored text. FactRecallAll requires all premises of one acceptable route within the retrieved prefix. @k counts decoded records and B limits Qwen tokens. A prefix ends before the first record that would overflow. The scores are percentages of eligible positive questions, averaged over seven exposed LoCoMo histories. They do not measure generated answer accuracy.</p>
<p>A setting dominates another if its storage cost is no greater, every active outcome is at least as high and one objective is strictly better. Comparisons use unrounded values with tolerance 10⁻⁸. The frontier retains every undominated setting within the filters. Exact ties remain separate rows and share a plotted location. Close marks may overlap. With Full protected, several frontier outcomes may appear at one cost. The optional CE filter restricts the set before comparison. CE and maintenance are excluded from the frontier objectives.</p>
<p>Raw keeps dated dialogue. Events group related details. Atoms separate assertions. Direct covers B1 and B1p. Joint covers JG. Stored text tokens exclude keys. Deployment bytes exclude model weights, transient indexes and optional file compression. Per-query CE counts do not measure latency. Differences between nearby settings may reflect the small sample or evidence labels.</p>
</details>
<footer>LoCoMo · Maharana et al., ACL 2024 &nbsp; / &nbsp; Local study · tables/report/systems.csv &nbsp; / &nbsp; All data embedded</footer>
<noscript>Enable JavaScript in a local browser to view this interactive report.</noscript>
</main>
<script>
'use strict';
const data=__DATA__;
const palette={Raw:'#2462ad',Events:'#008067',Atoms:'#9a48bd',Direct:'#b74909',Joint:'#a52d52'};
const el=id=>document.getElementById(id),eps=1e-8,per=20;
const fmt=(x,n=2)=>x.toLocaleString('en-US',{minimumFractionDigits:n,maximumFractionDigits:n});
const name=r=>r.arm+' / '+r.rank;
data.forEach((r,i)=>{r.id=i;r.group=({raw:'Raw',atom:'Atoms',event:'Events',B1:'Direct',B1p:'Direct',JG:'Joint'})[r.arm.split('_')[0]]});
function pareto(xs,x,y,protect){
 return new Set(xs.filter(r=>!xs.some(s=>s[x]<=r[x]+eps&&s[y]>=r[y]-eps&&(!protect||s.full>=r.full-eps)&&
 (s[x]<r[x]-eps||s[y]>r[y]+eps||(protect&&s.full>r.full+eps)))).map(r=>r.id));
}
const graph=el('plot'), help='Select a point to inspect it. Select again to cycle through overlapping settings.';
let x,y,front,shown=[],pos=[],pick=null,page=0;
function pointDetails(){
 const ties=pick?shown.filter(r=>Math.abs(r[x]-pick[x])<=eps && Math.abs(r[y]-pick[y])<=eps && Math.abs(r.full-pick.full)<=eps).length:0;
 el('detail').innerHTML=pick?'<div class="over">'+pick.group.toUpperCase()+' &nbsp; / &nbsp; '+(front.has(pick.id)?'FRONTIER':'DOMINATED')+'</div><h2>'+pick.arm+'<br>'+pick.rank+'</h2><div id="score">'+fmt(pick[y])+'%</div><span class="hint">'+title()+(ties>1?' · '+ties+' tied on plotted values and Full':'')+'</span><dl>'+
 [['Full memory','full'],['Mean text tokens','tokens'],['Body bytes','body'],['Key bytes','key'],['Deployment bytes','bytes'],['CE scores / query','ce'],['Write + audit / update','maintenance']].map(([s,k])=>'<dt>'+s+'</dt><dd>'+fmt(pick[k])+(k==='full'?'%':'')+'</dd>').join('')+'</dl>':'<h2>No matches</h2><p>Relax a filter or reset the view.</p>';
}
function title(){return y==='full'?'Full memory':('FactRecallAll '+(y[0]==='b'?'B = ':'@')+y.slice(1))}
function plot(){
 const w=Math.max(260,graph.clientWidth),h=graph.clientHeight||342,L=43,R=w-24,T=20,D=h-54;
 graph.setAttribute('viewBox','0 0 '+w+' '+h);pos=[];
 if(!shown.length){graph.innerHTML='';return}
 const vals=shown.map(r=>r[x]),mx=Math.max(...vals),mn=Math.min(...vals),lg=el('log').checked;
 const tr=v=>lg?Math.log(v):v;
 const a=lg?tr(mn)-.09:0,b=tr(mx)+(lg?.09:mx*.04);
 const X=v=>L+(tr(v)-a)/(b-a)*(R-L),Y=v=>D-v*(D-T)/100;
 const txt=(i,j,s,align='middle')=>'<text x="'+i+'" y="'+j+'" text-anchor="'+align+'" fill="currentColor">'+s+'</text>';
 const line=(i,j,k,l)=>'<path stroke="#dce6eb" d="M'+i+' '+j+'L'+k+' '+l+'"/>';
 let s='';
 for(let i=0;i<=100;i+=20)s+=line(L,Y(i),R,Y(i))+txt(L-7,Y(i)+4,i+'%','end');
 const last=Math.max(2,Math.floor((R-L)/90)), tick=Math.ceil(mx/last/10**Math.floor(Math.log10(mx/last)))*10**Math.floor(Math.log10(mx/last));
 let ticks=[];
 if(lg){for(let p=1;p<=mx*1.1;p*=10)for(let m of [1,2,3,4,5,7])if(X(p*m)>=L&&X(p*m)<=R)ticks.push(p*m)}
 else for(let j=0;j<=mx*1.04;j+=tick)ticks.push(j);
 if(ticks.length<2&&lg)ticks=mx/mn>1.08?[mn,mx]:[mn];
 let prev=-100;
 for(let v of ticks)if(X(v)>prev+56){prev=X(v);s+=line(prev,T,prev,D)+txt(prev,D+19,fmt(v,0))}
 s+=txt((L+R)/2,h-4,(x==='bytes'?'Mean deployment bytes':'Mean text tokens')+(lg?' · log scale':''));
 pos=shown.map(r=>({r,i:X(r[x]),j:Y(r[y]),f:front.has(r.id)}));
 const dot=(t,rad,style)=>'<circle cx="'+t.i+'" cy="'+t.j+'" r="'+rad+'" '+style+'/>';
 for(let flag of [false,true])for(let t of pos)if(t.f===flag)s+=dot(t,flag?4.8:3,'fill="'+palette[t.r.group]+'" '+(flag?'stroke="#12283b" stroke-width="1.4"':'opacity=".42"'));
 if(pick)s+=dot(pos.find(t=>t.r===pick),9,'fill="none" stroke="#112a3d" stroke-width="2.2"');
 graph.innerHTML=s;
}
function show(){
 let first=page*per,last=Math.min(shown.length,first+per);
 el('page').textContent=shown.length?(first+1)+'–'+last+' of '+fmt(shown.length,0):'0 of 0';
 el('prev').disabled=page===0;el('next').disabled=last===shown.length;
 el('rows').innerHTML=shown.slice(first,last).map(r=>'<tr class="'+(r===pick?'on':'')+'"><td><button data-id="'+r.id+'">'+r.arm+'</button></td><td>'+r.rank+'</td><td class="status">'+(front.has(r.id)?'Yes':'')+'</td>'+[y,y==='full'?'b256':'full','tokens','body','key','bytes','ce','maintenance'].map(k=>'<td>'+fmt(r[k],k===y||k==='full'||k==='b256'||k==='ce'?2:1)+'</td>').join('')+'</tr>').join('');
 pointDetails();plot();
}
function update(){
 x=el('cost').value;y=el('metric').value;
 const ce=el('ce').value,rep=el('rep').value,lim=el('limit').value,words=el('query').value.toLowerCase().trim().split(/\s+/);
 const both=el('protect').checked&&y!=='full';
 el('protect').disabled=y==='full';
 let xs=data.filter(r=>(!rep||rep===r.group)&&(!lim||r[x]<=+lim+eps)&&(!ce||(ce==='+'?r.ce>0:r.ce<=+ce+eps))&&words.every(t=>name(r).toLowerCase().includes(t)));
 front=pareto(xs,x,y,both);
 shown=xs.filter(r=>!el('only').checked||front.has(r.id));
 const sort=el('sort').value;
 shown.sort((a,b)=>({name:name(a).localeCompare(name(b)),low:a[x]-b[x],full:b.full-a.full,ce:a.ce-b.ce}[sort]||b[y]-a[y]||a[x]-b[x]||b.full-a.full||a.ce-b.ce||name(a).localeCompare(name(b))));
 el('counts').textContent=fmt(xs.length,0)+' matching · '+front.size+' on frontier';
 el('title').textContent=title()+' (%)';el('target').textContent=title()+' %';el('secondary').textContent=y==='full'?'B = 256 %':'Full %';
 el('unit').textContent='Max mean '+x;
 el('rule').textContent='Dark outlines mark settings on the frontier for '+(x==='tokens'?'text tokens':'deployment bytes')+' and '+title()+(both?' plus Full.':'.')+' The large ring marks your selection.';
 page=0;pick=shown[0]||null;el('hover').textContent=help;show();
}
function nearby(e){
 const b=graph.getBoundingClientRect();
 let t=pos.map(p=>({p,d:Math.hypot(e.clientX-b.left-p.i,e.clientY-b.top-p.j)})).sort((a,b)=>a.d-b.d);
 return t.length&&t[0].d<=12?t.filter(v=>v.d<=t[0].d+.5).map(v=>v.p.r):[];
}
graph.onpointermove=e=>{
 let g=nearby(e),r=g[0];el('hover').textContent=r?name(r)+' · '+fmt(r[y])+'% · '+fmt(r[x])+' '+x+(g.length>1?' · '+g.length+' nearby':''):help;
};
graph.onpointerleave=()=>el('hover').textContent=help;
graph.onclick=e=>{let g=nearby(e);if(g.length){pick=g[(g.indexOf(pick)+1)%g.length];page=Math.floor(shown.indexOf(pick)/per);show()}};
el('rows').onclick=e=>{if(e.target.dataset.id){pick=data[+e.target.dataset.id];show()}};
el('prev').onclick=()=>{if(page>0){page--;show()}};
el('next').onclick=()=>{if((page+1)*per<shown.length){page++;show()}};
for(let k of ['cost','metric','rep','ce','limit','query','protect','only','sort'])el(k).oninput=()=>{if(k==='cost')el('limit').value='';update()};
el('log').oninput=plot;
el('reset').onclick=()=>{for(let k of ['limit','query','rep','ce'])el(k).value='';el('cost').value='tokens';el('metric').value='b256';el('sort').value='out';el('only').checked=false;el('protect').checked=el('log').checked=true;update()};
el('total').textContent=fmt(data.length,0);
el('legend').innerHTML=Object.entries(palette).map(([k,v])=>'<span><i class="dot" style="background:'+v+'"></i>'+k+'</span>').join('');
window.addEventListener('resize',plot);update();
</script></body></html>"""
def build():
    data=[]
    with (ROOT/'tables/report/systems.csv').open() as f:
        for row in csv.DictReader(f):
            obj={k:row[k] for k in ('arm','rank')}
            assert all(re.fullmatch('[A-Za-z0-9_]+',s) for s in obj.values())
            for key in 'tokens bytes body key ce maintenance full k1 k3 k5 k10 k20 b128 b256 b512 b1000'.split():
                value=float(row[key])
                assert math.isfinite(value) and value>=0
                obj[key]=value
            assert obj['tokens']>0 and obj['bytes']>0 and abs(obj['body']+obj['key']-obj['bytes'])<1e-7
            data.append(obj)
    assert len(data)==len({(r['arm'],r['rank']) for r in data})==1120
    (ROOT/'FRONTIER.html').write_text(PAGE.replace('__DATA__',json.dumps(data,separators=(',',':'))),encoding='utf-8')
    print(len(data),'settings')
if __name__=='__main__':build()
