"""Compile aggregate-only tables into a standalone HTML document. Run with Python 3."""
from pathlib import Path
from collections import defaultdict
import csv,json,math
ROOT=Path(__file__).resolve().parents[1]
def read(path):
    with (ROOT/path).open() as f:return list(csv.DictReader(f))
CUTS=['full','k1','k3','k5','k10','k20','b128','b256','b512','b1000']
FILES=['tables/prefix_summary.csv','tables/boolean_summary.csv','transfer/runs/pointwise_summary.csv','tables/hotpot_summary.csv']
def build():
    groups={}
    for who,file in enumerate(FILES):
        for r in read(file):
            cut=r['cut'].replace('t','b') if who==2 else r['cut']
            if cut not in CUTS:continue
            arm=r.get('arm','messages' if who==2 else 'sentences')
            enc=r.get('encoder',r.get('model',r.get('scorer','fixed')))
            tag=r.get('stratum',r.get('scope',r.get('group')))
            key=(who,arm,enc,tag)
            n=int(r['n']);q=int(r.get('cases',r.get('questions',n)))
            g=groups.setdefault(key,dict(who=who,arm=arm,enc=enc,tag=tag,n=n,q=q,v={}))
            assert (n,q)==(g['n'],g['q']) and cut not in g['v']
            fields=['independent','shared',['mean','mean','delta','diff'][who],'lo','hi']
            if who!=1:fields+=['background','survival','forced']
            a=[float(r[k])*(100 if who==2 else 1) for k in fields]
            assert all(math.isfinite(v) for v in a)
            assert abs(a[1]-a[0]-a[2])<1e-5 and a[3]<=a[4]
            if who!=1:assert abs(sum(a[5:])-a[2])<1e-5 and a[6]>=-1e-6 and a[7]<=1e-6
            g['v'][cut]=[round(v,8) for v in a]
    assert len(groups)==53
    assert all(set(g['v'])==set(CUTS) for g in groups.values())
    names={'B1p_B':'Digest','B1_F':'Patch','JG_F':'Joint generation','event_all':'Event','atom_all':'Atomic','raw_all':'Dialogue','switch':'Dialogue · switch'}
    for a,b in [('event','Event'),('atom','Atomic')]:
        for n in [1000,1500,3000,6000]:names[f'{a}-density-{n}']=f'{b} · density {n:,}'
    costs=[]
    for r in read('tables/matched_frontiers.csv'):
        if r['rank'] not in ['bm25','e5','lexpair32'] or r['name'] not in names:continue
        r['deploy']=r['wire_plus_keys']
        assert abs(float(r['wire'])+float(r['key'])-float(r['deploy']))<1e-5
        costs.append(dict(name=names[r['name']],id=r['name'],rank=r['rank'],**{k:round(float(r[k]),6) for k in ['full','b256','tokens','deploy','key','writer','ce']}))
    assert costs and len({(x['id'],x['rank']) for x in costs})==len(costs)
    return dict(groups=list(groups.values()),files=FILES,cuts=CUTS,costs=costs)

HTML=r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:">
<title>What survives retrieval? · Lifelong memory study</title>
<style>
:root{--ink:#162d39;--paper:#f4f4ef;--thin:#dce1dd;--muted:#50636b;--sea:#00675a;--fire:#a33f23;--blue:#46628a;--teal:#007a6c;--wash:#eaf5f0;--white:#fff}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;font-variant-numeric:tabular-nums}main{max-width:1280px;margin:auto;padding:24px 32px 40px}
h1,h2,h3,p{margin:0}h1{font:normal clamp(34px,4.5vw,59px)/1.08 Georgia,serif;letter-spacing:-.032em;margin:19px 0 10px}h2{font-size:21px;letter-spacing:-.03em}h3{font-size:15px}small,.small{font-size:13px;color:var(--muted)}p{max-width:80ch}
header,.flex,.controls,.tabs,.pair,.barhead{display:flex;align-items:center;gap:12px;flex-wrap:wrap}header,.flex,.barhead{justify-content:space-between}header,.eyebrow{font-size:11px;letter-spacing:.14em;text-transform:uppercase;font-weight:750}header{border-bottom:1px solid #acbbb5;padding-bottom:12px;color:var(--sea)}.intro{font-size:16px;color:#3d525c;max-width:92ch}.controls{margin:19px 0 9px;align-items:flex-end}label{display:block;font-size:12px;font-weight:650;color:var(--muted)}.controls label{flex:1 1 160px}.controls label:first-child{flex-grow:1.5}
select,button{font:inherit;color:inherit;background:white;border:1px solid #adbeb8;border-radius:6px;cursor:pointer}select{display:block;font-size:14px;color:var(--ink);font-weight:550;padding:9px 8px;width:100%;margin-top:4px}button{padding:6px 11px;font-size:13px}button[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:white}button:hover,select:hover{border-color:var(--sea)}:focus-visible{outline:3px solid #d58b22;outline-offset:2px}.tabs{gap:5px}.block{border:1px solid var(--thin);background:var(--white);border-radius:13px;padding:20px;min-width:0}.grid{display:grid;grid-template-columns:minmax(0,1.54fr) minmax(0,1fr);gap:15px;margin:14px 0}.badge{display:inline-block;border-radius:4px;color:var(--sea);background:var(--wash);padding:3px 7px;font-size:12px;font-weight:700}
#context{font-size:14px;line-height:1.55;max-width:none}.pair{gap:16px;margin:12px 0;font-size:13px}.dot{display:inline-block;width:9px;height:9px;border-radius:2px;background:var(--blue);margin-right:6px}.dot.teal{background:var(--teal)}
.row{display:grid;grid-template-columns:94px minmax(62px,1fr) 78px 78px 82px;align-items:center;gap:5px;text-align:right;width:100%;padding:8px 9px;border:1px solid transparent}.row span:first-child{text-align:left}.row:not(.legend){font-size:14px;min-height:44px}.row:not(.legend):hover{border-color:#78b5a9;background:#f2f9f6;color:var(--ink)}.row[aria-pressed=true]{background:var(--wash);color:var(--ink);border-color:#7db4a9;font-weight:700}
.legend{font-size:12px;color:var(--muted);border-bottom:1px solid var(--thin);font-weight:650}.legend span:nth-child(2){text-align:left}.track{position:relative;display:block;background:#edf0ee;border-radius:2px;height:17px;overflow:hidden}.track i{position:absolute;height:7px;left:0;top:0;background:var(--blue)}.track i+i{top:10px;background:var(--teal)}.section{margin:7px 0 2px;padding:7px 9px 2px;border-top:1px solid var(--thin);font-size:11px;letter-spacing:.10em;font-weight:700;text-transform:uppercase;color:var(--muted)}
.pos{color:var(--sea)}.neg{color:var(--fire)}.eyebrow{color:var(--muted)}.big{font-size:44px;font-weight:680;line-height:1.15;letter-spacing:-.045em;margin:6px 0}.big small{font-size:18px;font-weight:550;letter-spacing:0;color:inherit}.impact{border-block:1px solid var(--thin);padding:12px 0;margin:14px 0}.term{margin:13px 0}.term p{font-size:13px;color:var(--muted)}.barhead{font-size:14px;font-weight:660}.diverge{position:relative;height:10px;margin:5px 0;background:linear-gradient(to right,#f3f3f0 49.8%,#889994 49.8% 50.2%,#f3f3f0 50.2%);border-radius:3px}.diverge i{position:absolute;height:10px;top:0;background:var(--teal)}.diverge i.minus{background:#c55530}
details{margin-top:13px}summary{cursor:pointer;font-size:14px;font-weight:650;color:var(--sea)}details p{margin:8px 0;font-size:14px}.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px;text-align:right;white-space:nowrap}th,td{padding:8px 9px;border-bottom:1px solid var(--thin)}th{color:var(--muted);font-weight:650}th:first-child,td:first-child{text-align:left}td[data-bar]{min-width:140px}footer{color:var(--muted);font-size:12px;margin:16px 0;overflow-wrap:anywhere}.sub{margin:8px 0}.cost{margin-top:14px}.cost label{min-width:170px}.cost p{max-width:100ch}.nomargin{margin:0}
@media(max-width:990px){.grid{grid-template-columns:1fr}.controls label{flex-basis:40%}main{padding:17px}.block{padding:15px}}
@media(max-width:620px){.controls label{flex-basis:100%}.row{grid-template-columns:1fr 68px 68px 70px;padding:7px 3px;gap:2px}.row span:nth-child(2){display:none}.row:not(.legend){font-size:13px}.legend{font-size:11px}.pair{gap:10px}.block{padding:12px}main{padding:12px}.row span:first-child{min-width:56px}.big{font-size:37px}h2{font-size:19px}.cost label{width:100%}}
@media print{body{background:white}main{padding:0}select{border:none}.grid{grid-template-columns:1fr}button,.block,.term,tr{break-inside:avoid}*{print-color-adjust:exact}}
</style></head>
<body><main>
<header><span>Memory research &nbsp; / &nbsp; Evidence explorer</span><span>Private · offline</span></header>
<h1>What survives retrieval?</h1>
<p class="intro">Keep each memory unit with a 50% chance. Does sharing that decision across a group help the retriever deliver every piece of evidence within a small budget?</p>
<div class="controls">
<label>Benchmark and evidence rule<select id="study"></select></label>
<label>Stored records<select id="arm"></select></label>
<label>Fixed ranking<select id="enc"></select></label>
<label>Evidence subset<select id="tag"></select></label>
</div>
<div id="context"></div>
<div class="grid">
<section class="block">
<div class="flex"><h2>Complete evidence</h2><div class="tabs" id="tabs"><button id="both" aria-pressed="true">Levels</button><button id="diff" aria-pressed="false">Differences</button></div></div>
<div class="pair"><span><i class="dot"></i>Independent</span><span><i class="dot teal"></i>Shared</span><span class="small">Select a row for details</span></div>
<div id="chart" aria-label="Complete evidence by retrieval budget"></div>
<p class="small sub">Δ is shared minus independent, measured in percentage points (pp). The stored row evaluates the entire remaining memory. Each retrieval budget starts again from rank one.</p>
</section>
<section class="block"><div id="detail" aria-live="polite"></div>
<details><summary>What the calculation assumes</summary>
<p>The estimates depend on the supplied evidence annotations. They do not establish semantic truth. The order comes from the question and each record separately. Deleting a record leaves the relative order of survivors fixed. Context stops at the first record that does not fit.</p>
<p>For a single sufficient set, let <i>r</i> count required records and <i>d</i> their groups. All survive with probability 0.5<sup>r</sup> independently and 0.5<sup>d</sup> together. Retrieval also requires the records preceding the last required hit to fit.</p>
<p>The three contributions follow a specified sequence of changes. First correlate distractors by group, then share decisions among required records, finally tie their companions to those same decisions. Other sequences can allocate the total differently.</p>
</details></section></div>
<section class="block cost"><div class="flex"><h2>Storage and delivery on LoCoMo</h2>
<label>Retrieval method<select id="costRank"></select></label><label>Bar length<select id="metric"></select></label></div>
<p class="small sub">Separate deployment comparison across seven retrospective histories. These are selected actual memory states, with no simulated 50% thinning. Scores rely on the existing evidence judgments. Availability varies by retrieval method.</p>
<div class="scroll"><table><thead><tr><th>Memory</th><th>Text tokens</th><th>Key bytes</th><th>Deployment bytes</th><th>Stored</th><th>256 tokens</th><th>Writer tokens / update</th></tr></thead><tbody id="costrows"></tbody></table></div>
<p class="small sub">Deployment bytes include the same compressed wire format for every memory plus all counted retrieval keys. Writer tokens cover generation only. The pair reranker adds inference at retrieval. The switch encoding changes raw storage while preserving the decoded records. Density labels give storage caps. The shaded column is sorted, with bars relative to its largest value.</p></section>
<footer id="source"></footer>
</main>
<script>
'use strict';
const data=__BUNDLE__;
const el=id=>document.getElementById(id);
const titles=['LoCoMo · single route','LoCoMo · Boolean evidence','LongMemEval-S · messages','HotpotQA · sentences'];
const labels={raw:'Dialogue',event:'Event',atom:'Atomic',messages:'Messages',sentences:'Sentences',mini:'MiniLM',e5:'E5',pointwise:'Lexical · reference length 100',fixed:'Lexical · constant norm',all:'All eligible',one:'One required record',single:'One marked message',simple:'Single route only',other:'Remaining questions','shared requirement':'Repeated group','all distinct':'Multiple, distinct groups','r=d':'Distinct sessions','r>d':'Repeated session',repeated:'Repeated article',distinct:'Distinct articles'};
const descriptions=[
'One annotated support route without recorded conflicts per question. Eligible questions vary by representation. The comparison shares decisions by reported day.',
'Supports alternative evidence routes and annotated conflicts. The full set includes questions with no surviving support in the original representation. Independent units are parent records before splitting. Shared units are reported days.',
'All benchmark-marked messages must survive. Groups are sessions. These are position proxies on exposed histories with every target available by the query clock.',
'All annotated supporting sentences must survive. Groups are articles. This tests a retrieval mechanism on distractor validation data, using sentence positions as proxies.'];
const cutName=k=>k==='full'?'Stored':k[0]==='k'?'Top '+k.slice(1):Number(k.slice(1)).toLocaleString('en-US')+' tok';
const fmt=x=>x.toLocaleString('en-US',{maximumFractionDigits:0});
const pct=x=>x.toFixed(2)+'%';
const signed=x=>(Math.abs(x)<.005?'0.00':(x<0?'−':'+')+Math.abs(x).toFixed(2));
const cls=x=>Math.abs(x)<.005?'':x>0?'pos':'neg';
const diverge=(x,m)=>'<span class="diverge" style="display:block"><i class="'+(x<0?'minus':'')+'" style="width:'+Math.abs(49*x/m)+'%;left:'+(50+Math.min(0,49*x/m))+'%"></i></span>';
function options(id,values,dict,preferred){
  const node=el(id);
  node.innerHTML=values.map(k=>'<option value="'+k+'">'+dict[k]+'</option>').join('');
  node.value=values.includes(preferred)?preferred:values[0];
}
let current,cut='b256',deltaView=false;
function select(){
 let who=Number(el('study').value);
 let gs=data.groups.filter(g=>g.who===who);
 for(const key of ['arm','enc','tag']){
  const values=Array.from(new Set(gs.map(g=>g[key])));
  options(key,values,labels,el(key).value);
  gs=gs.filter(g=>g[key]===el(key).value);
 }
 current=gs[0];
 const unit=who<2?'questions across '+current.n+' histories':who===2?'histories':'examples';
 const method=who<2?'Each represented history receives equal weight.':'Each example receives equal weight.';
 el('context').innerHTML='<span class="badge">'+fmt(current.q)+' '+unit+'</span> '+descriptions[who]+' '+method;
 el('source').textContent='Aggregate data from '+data.files[who]+' and tables/matched_frontiers.csv. Admission expectations are exact for the supplied evidence and fixed scores. The intervals resample '+(who<2?'histories':who===2?'histories':'examples')+'. No generated answers enter these measures. Figures rounded to two decimals.';
 chart();detail();
}
function chart(){
 const v=current.v,m=Math.max(1,...Object.values(v).map(a=>Math.abs(a[2]))),scale=10*Math.ceil(Math.max(...Object.values(v).map(a=>Math.max(a[0],a[1])))/10);
 let h='<div class="row legend"><span>Budget</span><span>'+(deltaView?'±'+m.toFixed(2)+' pp':'0 to '+scale+'%')+'</span><span>Indep.</span><span>Shared</span><span>Δ pp</span></div>';
 for(const k of data.cuts){
  if(k==='k1'||k==='b128')h+='<div class="section">'+(k==='k1'?'Record limit':'Retrieved token limit')+'</div>';
  const [a,b,d]=v[k], bars=deltaView?diverge(d,m):'<span class="track"><i style="width:'+a*100/scale+'%"></i><i style="width:'+b*100/scale+'%"></i></span>';
  h+='<button type="button" class="row" id="row-'+k+'" aria-pressed="'+(cut===k)+'" aria-label="'+cutName(k)+', independent '+pct(a)+', shared '+pct(b)+', change '+signed(d)+' points"><span>'+cutName(k)+'</span>'+bars+'<span>'+pct(a)+'</span><span>'+pct(b)+'</span><strong class="'+cls(d)+'">'+signed(d)+'</strong></button>';
 }
 el('chart').innerHTML=h;
 for(const k of data.cuts)el('row-'+k).onclick=()=>{
   el('row-'+cut).setAttribute('aria-pressed','false');cut=k;el('row-'+k).setAttribute('aria-pressed','true');detail();
 };
}
function detail(){
 const [a,b,d,lo,hi,...terms]=current.v[cut],f=current.v.full[2];
 let html='<div class="eyebrow">Shared effect &nbsp; / &nbsp; '+cutName(cut)+'</div><div class="big '+cls(d)+'">'+signed(d)+' <small>pp</small></div><p class="small">Paired 95% interval ['+signed(lo)+', '+signed(hi)+'] pp</p>';
 let verdict=cut==='full'?'Storage before retrieval':(d*f<0&&Math.min(Math.abs(d),Math.abs(f))>.005?'The estimated effect changes sign':'From storage to retrieval');
 html+='<div class="impact"><h3>'+verdict+'</h3><p class="small sub">'+(cut==='full'?pct(a)+' independently and '+pct(b)+' with shared admission.':signed(f)+' pp in storage and '+signed(d)+' pp at '+cutName(cut).toLowerCase()+'.')+' '+(lo<=0&&hi>=0?'The interval includes zero.':'')+'</p></div>';
 if(terms.length){
 const titles=['Background correlation','Joint survival','Forced competition'];
 const text=['Other records enter in groups. This can open space or crowd the prefix.','Sharing a decision can keep required records together. This term counts the gain that fits the budget.','Keeping a required group can bring earlier competing records into the prefix.'];
 const m=Math.max(.01,...terms.map(x=>Math.abs(x)));
 html+='<h2>What adds up to the change?</h2>';
 terms.forEach((x,i)=>{html+='<div class="term"><div class="barhead"><span>'+titles[i]+'</span><span class="'+cls(x)+'">'+signed(x)+' pp</span></div>'+diverge(x,m)+'<p>'+text[i]+'</p></div>'});
 html+='<p class="small">The center marks zero. Bars share a scale of ±'+m.toFixed(2)+' pp within this panel. Components add before rounding.</p>';
 }else{
 html+='<h2>Several ways to succeed</h2><p class="sub">A question can have alternative support routes. An active contradiction may block a route. The three-term calculation needs one fixed set of required records, so this view reports the net effect.</p><button id="goto">Inspect the single-route subset</button>';
 }
 el('detail').innerHTML=html;
 if(!terms.length)el('goto').onclick=()=>{el('study').value='0';el('tag').value='all';select()};
}
function cost(){
 const rank=el('costRank').value,key=el('metric').value;
 const rows=data.costs.filter(r=>r.rank===rank).sort((a,b)=>a[key]-b[key]);
 const high=Math.max(...rows.map(r=>r[key]),1);
 function cell(r,k){
  let v=['b256','full'].includes(k)?pct(r[k]):fmt(r[k]);
  return k===key?'<td data-bar style="background:linear-gradient(to right,#cef0e5 '+r[k]*100/high+'%,transparent 0)">'+v+'</td>':'<td>'+v+'</td>';
 }
 el('costrows').innerHTML=rows.map(r=>'<tr><td title="'+r.id+'">'+r.name+'</td>'+['tokens','key','deploy','full','b256','writer'].map(k=>cell(r,k)).join('')+'</tr>').join('');
}
options('study',['0','1','2','3'],titles,'0');
options('costRank',['bm25','e5','lexpair32'],{bm25:'BM25',e5:'E5',lexpair32:'Lexical pairs + reranker'},'bm25');
options('metric',['deploy','tokens','full','b256','writer'],{deploy:'Deployment bytes',tokens:'Text tokens',full:'Stored evidence',b256:'Delivered at 256',writer:'Writer tokens'},'deploy');
for(const id of ['arm','enc','tag','study'])el(id).onchange=select;
for(const id of ['costRank','metric'])el(id).onchange=cost;
for(const [id,flag] of [['both',false],['diff',true]])el(id).onclick=()=>{deltaView=flag;el('both').setAttribute('aria-pressed',String(!flag));el('diff').setAttribute('aria-pressed',String(flag));chart()};
select();cost();
</script></body></html>"""
if __name__=='__main__':
    data=build()
    out=ROOT/'EXPLORER.html'
    out.write_text(HTML.replace('__BUNDLE__',json.dumps(data,separators=(',',':')).replace('<',r'\u003c')),encoding='utf8')
    print(out.name,out.stat().st_size,'bytes',len(data['groups']),'cohorts',len(data['costs']),'deployment rows')
