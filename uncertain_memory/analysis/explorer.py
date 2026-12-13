from utils8 import *
s='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>The value of keeping a reference</title>
<style>
*{box-sizing:border-box}body{font:15px/1.45 system-ui,sans-serif;color:#173945;background:#f8f8f4;margin:5px auto;max-width:992px}section{background:white;padding:18px 21px;margin:12px 0;border:1px solid #cbdcd9;border-radius:10px}h1,h2{font:normal 28px/1.2 Georgia,serif;margin:4px 0 10px}h2{font-size:23px}p{margin:6px 0 12px}strong{font-weight:650}label,small{font-size:13px;color:#385965}select,input{font:inherit;color:#123540;background:white;accent-color:#127f74;max-width:100%}select{display:block;border:1px solid #8aa8a0;border-radius:4px;padding:8px;width:100%}input{display:block;width:100%}.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}.bar{display:grid;grid-template-columns:168px 1fr 74px;gap:10px;margin:8px 0;font-size:14px;align-items:center}.bar b{font-variant-numeric:tabular-nums;text-align:right}.rail{height:14px;background:#e6efee;border-radius:4px}.rail i{height:100%;display:block;background:#1e8076;border-radius:4px}.box{margin:14px 0;background:#e9f4ef;padding:11px 14px;color:#10453e;border-left:3px solid #227e6f}output{float:right;font-weight:bold}code{font-size:14px}em{font:11px system-ui;letter-spacing:.12em;color:#397166;text-transform:uppercase} @media (max-width:620px){.grid{grid-template-columns:1fr;gap:8px}.bar{grid-template-columns:128px 1fr 61px;font-size:12px;gap:6px}section{padding:10px}}
</style>
<h1>What is a later correction worth?</h1>
<section><em>Measured · 128 paired binary-tree histories</em><h2>Change what the later message says</h2>
<div class=grid><div><label for=v>Update channel</label><select id=v><option value=base>Badge reference · 96% reliable</option><option value=named>Person named · 96% reliable</option><option value=bad>Badge reference · 55% reliable</option></select></div><div><label for=m>Outcome</label><select id=m><option value=paths>Strict three-hop path</option><option value=exact>Correct binding</option><option value=any_support>All required facts in storage</option><option value=forced>Path with a two-child constraint</option><option value=avgbytes>Mean stored bytes</option><option value=zavg>Mean compressed bytes</option></select></div></div>
<div id=bars></div><div class=box id=msg></div><small>All proposals receive the same notifications within a condition. A retained mapping is useful only when a local label has to be resolved. These are synthetic observations.</small></section>
<section><em>Mathematical model · hypothetical inputs</em><h2>When should the system stop waiting?</h2>
<p>One notice may arrive in four rounds. Waiting costs an amount of terminal accuracy per active round. Change the assumptions to recompute the optimal deadline.</p>
<div class=grid>
<label>Initial accuracy <output id=pp></output><input type=range id=p min=50 max=100 value=62></label>
<label>Notice reliability <output id=qq></output><input type=range id=q min=50 max=100 value=96></label>
<label>Chance of receipt <output id=rr></output><input type=range id=r min=0 max=100 value=90></label>
<label>Waiting fee per round <output id=ff></output><input type=range id=f min=0 max=100 value=20></label>
</div>
<div id=opt class=box></div><small>Expected benefit for each deadline in percentage points including the waiting fee.</small><div id=gains></div></section>
<section><em>Exact representation cost · hypothetical inputs</em><h2>Can keeping less cost more?</h2>
<label>Active positions out of 1,536 <output id=nn></output><input id=n type=range min=0 max=1536 value=491></label>
<div id=bits></div><small>The selective policy stores which records accept future label-based messages. The last bar assumes that the membership list can be inferred from an existing field at no additional cost. This is a bound for that special case.</small></section>
<script>
const ds=DATASET, el=id=>document.getElementById(id);
const labels={always:'Immediate',wait2:'Wait two rounds',confidence:'Confidence gate',learn9:'Learned gain rule',packed:'All mappings',defer:'Defer with source',factor:'Share duplicates',raw:'Full frames'};
function bar(label,ratio,text,color){return '<div class="bar"><span>'+label+'</span><div class="rail"><i style="width:'+Math.max(0,Math.min(100,100*ratio))+'%;background:'+(color||'#247a73')+'"></i></div><b>'+text+'</b></div>'}
function draw(){
 const v=el('v').value,m=el('m').value,bytes=m==='avgbytes'||m==='zavg',data=Object.entries(labels).map(([k,label])=>[k,label,Number(ds.find(d=>d.policy===k&&d.regime===v)[m])]);
 const max=bytes?Math.max(...data.map(x=>x[2])):1;
 el('bars').innerHTML=data.map(([k,l,x])=>bar(l,x/max,bytes?x.toFixed(1):(x*100).toFixed(2)+'%',k==='packed'?'#bb6e35':null)).join('');
 const delta=100*(Number(ds.find(d=>d.policy==='packed'&&d.regime===v).paths)-Number(ds.find(d=>d.policy==='always'&&d.regime===v).paths));
 el('msg').textContent='Change in strict path accuracy when all mappings survive  ·  '+(delta>0?'+':'')+delta.toFixed(2)+' percentage points';
 const [p,q,r,f]=['p','q','r','f'].map(k=>Number(el(k).value)/(k==='f'?1000:100));
 for(const k of ['p','q','r'])el(k+k).textContent=el(k).value+'%';el('ff').textContent=(100*f).toFixed(1)+' pp';
 let surv=1,vals=[0];
 for(let h of [.2,.2,.25,.35]){const x=r*h;vals.push(vals[vals.length-1]+(q-p)*x-f*surv);surv-=x}
 const score=Math.max(...vals),best=vals.indexOf(score),scale=Math.max(.01,...vals.map(Math.abs));
 el('opt').textContent=(best===0?'Close immediately':'Allow up to '+best+' round'+(best===1?'':'s'))+'  ·  expected net improvement '+(score*100).toFixed(2)+' pp';
 el('gains').innerHTML=vals.map((x,i)=>bar(i?'Through round '+i:'Close now',Math.abs(x)/scale,(x*100).toFixed(2),x<0?'#af5541':null)).join('');
 const n=1536,k=+el('n').value;el('nn').textContent=k+' ('+(k/n*100).toFixed(1)+'%)';
 let c=1n;for(let i=1;i<=Math.min(k,n-k);i++)c=c*BigInt(n+1-i)/BigInt(i);
 const width=c===1n?0:(c-1n).toString(2).length;const size=Math.ceil((11+width+k)/8);
 el('bits').innerHTML=[['All labels',192],['Permissions + values',size],['Selector already held',Math.ceil(k/8)]].map(([l,x])=>bar(l,x/Math.max(192,size),x+' B')).join('')
}
for(const k of ['v','m','p','q','r','f','n'])el(k).oninput=draw;draw()
</script></html>'''
Path('EXPLORER.html').write_text(s.replace('DATASET',json.dumps(rows('results/forks.csv'))))
