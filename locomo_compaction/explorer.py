#!/usr/bin/env python3
"""Read-only local report of frozen trajectory logs. No packages or network required."""
import argparse
import hashlib
import json
from pathlib import Path


def pick(row, keys):
    return {k: row[k] for k in keys.split() if k in row}


def digest(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def compact(log):
    out = pick(log, "session tokens bytes records text_tokens seconds memory memory_hash errors target_errors proposals "
                    "lossy missed_acquisition source_fallback initial provisional final continuation audit_ids judgments "
                    "signature_seconds reconstruction_pool_seconds group_seconds groups")
    out["calls"] = []
    for r in log["calls"]:
        data = pick(r, "kind in_tokens out_tokens seconds error finish shared max_tokens")
        if r["kind"] != "audit":
            data["text"] = r.get("text", "")
        out["calls"].append(data)
    if "pool" in log:
        out["pool"] = {}
        for cid,c in log["pool"].items():
            col = pick(c,"stage cost claimed text")
            if "signature" in c:
                col["screen"] = c["signature"]["details"]["status"]
            out["pool"][cid] = col
        out["facts"] = {i:pick(f,"source span") for i,f in log["facts"].items()}
    return out


def read_qa(path):
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                yield json.loads(line)


def qa_panel(qas, end, arm, track, conv):
    results = {}
    for row in qas:
        if (row["conv"],row["arm"],row["track"]) != (conv,arm,track):
            continue
        if row["session"]!=end["session"] or row["memory_sha256"]!=end["memory_hash"]:
            raise ValueError(f"QA memory mismatch in {conv}/{arm}_{track}")
        if row["qid"] in results:
            raise ValueError("Duplicate QA ID")
        results[row["qid"]]=pick(row, "qid category question prediction score error in_tokens out_tokens seconds")
    return [results[i] for i in sorted(results)]


def collect(folders, no_qa):
    groups = {}
    warnings = []
    for folder in folders:
        if folder.is_absolute() or ".." in folder.parts:
            raise ValueError("Use project-relative run folders.")
        key=folder.as_posix()
        chains = []
        qa_root=Path("qa")/folder
        early = [] if no_qa else list(read_qa(qa_root/"early_s03"/"predictions.jsonl"))
        for d in sorted(folder.glob("conv-*/*_*")):
            if not d.is_dir():
                continue
            paths=sorted((p for p in d.glob("*.json") if p.stem.isdigit()), key=lambda f:int(f.stem))
            if not paths:
                continue
            conv=d.parent.name
            arm,track=d.name.rsplit("_",1)
            previous=""
            sessions=[]
            for i,path in enumerate(paths,1):
                row=json.loads(path.read_text(encoding="utf-8"))
                if (row["conv"],row["arm"],row["track"],row["session"],int(path.stem))!=(conv,arm,track,i,i):
                    raise ValueError(f"Unexpected trace identity {path}")
                if row["previous_hash"]!=digest(previous) or row["memory_hash"]!=digest(row["memory"]):
                    raise ValueError(f"Invalid memory hash chain {path}")
                if row["bytes"]!=len(row["memory"].encode("utf-8")):
                    raise ValueError(f"Invalid memory size {path}")
                sessions.append(compact(row))
                previous=row["memory"]
            qa=[] if no_qa else qa_panel(read_qa(qa_root/conv/(d.name+".jsonl")),sessions[-1],arm,track,conv)
            qa_type="Endpoint"
            if not qa and len(sessions)==3:
                qa=qa_panel(early,sessions[-1],arm,track,conv)
                qa_type="Three-session prefix"
            chains.append(dict(conv=conv, arm=arm, track=track, rows=sessions, qa=qa, qaType=qa_type))
        if chains:
            groups[key]=chains
        else:
            warnings.append(f"No numbered trajectory files in {folder}")
    if not groups:
        raise ValueError("No trajectories found")
    for notice in warnings:
        print(notice)
    return groups


def as_json(payload):
    # Avoid HTML-tokenizer escapes, even for arbitrary embedded memory or question text.
    return (json.dumps(payload,ensure_ascii=False,separators=(",",":"),allow_nan=False)
            .replace("&",r"\u0026").replace("<",r"\u003c").replace(">",r"\u003e")
            .replace("\u2028",r"\u2028").replace("\u2029",r"\u2029"))


PAGE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; object-src 'none'; connect-src 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LoCoMo · Memory traces</title>
<style>
:root{--ink:#1b3432;--sub:#516866;--accent:#00675c;--edge:#d9e2df;--mint:#e7f4ed;--canvas:#f5f7f5;--paper:#fff;--alert:#a24221;--warm:#fff2e9;--blue:#435e9c}
*{box-sizing:border-box}body{margin:0;color:var(--ink);font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;background:var(--canvas);font-variant-numeric:tabular-nums}
header{background:#103b36;color:#fcfffa;border-top:5px solid #8bdfb2}
.wrap{width:min(1460px,95%);margin:auto}
header .wrap{display:flex;justify-content:space-between;align-items:center;padding:24px 0;gap:15px}
h1,h2,h3,p{margin:0}h1{letter-spacing:-1.1px;font-size:clamp(24px,3vw,33px);font-weight:650}h2{font-size:18px;letter-spacing:-.3px}h3{font-size:15px}
.kicker{color:#9fdfc1;font-size:11px;font-weight:700;letter-spacing:.17em;text-transform:uppercase}
#inventory{font-size:13px;color:#d4e6dd;text-align:right}
main{padding:18px 0 30px}
.controls,.box,.tile,.surface{background:var(--paper);border:1px solid var(--edge);border-radius:12px}
.controls{padding:15px;display:grid;grid-template-columns:1fr 1fr 1.15fr 1.45fr;gap:12px}
label{display:flex;flex-direction:column;gap:5px;color:var(--sub);font-size:12px;font-weight:650}
button,select,input{font:inherit}button,select{background:white;border:1px solid #c2d2cc;color:var(--ink);border-radius:7px;padding:8px 10px;cursor:pointer}
button:hover,select:hover{background:var(--mint)}button:disabled{opacity:.38;cursor:default}
select{width:100%;font-size:14px;font-weight:550;min-width:0}
:focus-visible{outline:3px solid #34a88f;outline-offset:2px}
.banner{display:flex;gap:10px;align-items:center;justify-content:space-between;margin:18px 1px 11px;flex-wrap:wrap}
#compare{font-size:13px;color:var(--sub)}
#timeline{display:flex;gap:4px;overflow-x:auto;padding:4px 3px 7px}
#timeline button{font-size:12px;font-weight:650;flex:1;min-width:30px;max-width:76px;border-radius:6px;padding:7px 4px}
#timeline button.warn{border-bottom:3px solid #d17445}
button[aria-pressed=true],#timeline button[aria-current=true]{background:var(--accent);color:white;border-color:var(--accent)}
.charts,.duo{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.box{padding:14px 16px;min-width:0}
.charthead,.titlebar,.actions{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
.charthead strong{font-size:18px}
svg{display:block;width:100%;height:auto;max-height:158px;overflow:visible}
svg text{font-size:12px;fill:var(--sub);font-family:inherit}
#metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:12px 0}
.tile{padding:13px 15px}.tile strong{display:block;font-size:25px;line-height:1.35;letter-spacing:-.6px}
.small,small,.muted{font-size:13px;color:var(--sub)}.small{font-size:12px}
.tags{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.tag{display:inline-block;padding:3px 9px;border-radius:5px;background:var(--mint);color:var(--accent);font-size:12px;font-weight:650;overflow-wrap:anywhere}
.tag.warn{color:var(--alert);background:var(--warm)}
nav{display:flex;gap:5px;flex-wrap:wrap;margin:18px 0 8px}nav button{font-weight:650;border:none;background:transparent;padding:9px 14px;font-size:14px}
.surface{padding:17px;min-height:220px}
.surface>*+*,.column>*+*{margin-top:12px}
.readout{min-width:0}.readout .titlebar{margin-bottom:8px}
pre{margin:0;white-space:pre-wrap;overflow-wrap:anywhere;background:#f7f9f8;border:1px solid #e4ebe8;border-radius:9px;padding:13px;font:13px/1.62 ui-monospace,SFMono-Regular,Consolas,monospace;max-height:530px;overflow:auto}
.readout:last-child pre{background:#f4faf7}
.scroll{overflow:auto;max-height:620px;border:1px solid var(--edge);border-radius:8px}
table{width:100%;border-collapse:separate;border-spacing:0;font-size:13px;text-align:left}
th,td{padding:10px;vertical-align:top;overflow-wrap:anywhere;min-width:63px}
th{color:var(--sub);background:#f0f5f2;position:sticky;top:0;font-size:12px;white-space:nowrap}
td{border-top:1px solid #e9efec;max-width:500px}tr.kept{background:#f0faf4}tr:hover td{background:#f4f7f6}
td.wide{min-width:240px}td.flow{min-width:140px}
summary{cursor:pointer;font-weight:600;color:var(--accent);font-size:13px}
details[open] summary{margin-bottom:8px}
.actions{justify-content:flex-start}.actions select{width:auto;max-width:100%}
.actions button{font-size:13px}
#notes{margin:10px 0}.warning{background:var(--warm);border-radius:8px;padding:10px 13px;color:#803411;font-size:13px;overflow-wrap:anywhere}
footer{border-top:1px solid var(--edge);padding:14px 0 24px;font-size:12px;color:var(--sub)}
@media(max-width:850px){.controls,#metrics{grid-template-columns:repeat(2,1fr)}.duo,.charts{grid-template-columns:1fr}.surface{padding:12px}}
@media(max-width:510px){header .wrap{display:block}#inventory{text-align:left;margin-top:7px}.wrap{width:94%}.controls{gap:9px;padding:11px}.tile{padding:10px}.tile strong{font-size:21px}.box{padding:11px}nav button{padding:7px 9px}.small{font-size:11px}}
</style></head>
<body><header><div class="wrap"><div><div class="kicker">LoCoMo &nbsp; / &nbsp; Research archive</div><h1>Memory trace explorer</h1></div><div id="inventory"></div></div></header>
<main class="wrap">
<section class="controls" aria-label="Choose a trajectory">
<label>Experiment<select id="run"></select></label><label>Conversation<select id="conv"></select></label>
<label>Storage policy<select id="track"></select></label><label>Method<select id="arm"></select></label>
</section>
<div class="banner"><h2 id="sessionTitle"></h2><span id="compare"></span></div>
<div id="timeline" aria-label="Choose a session"></div>
<div class="charts"><section class="box"><div class="charthead"><h3>Serialized memory</h3><strong id="tokens"></strong></div><div id="storage"></div><p class="small" id="storageNote"></p></section>
<section class="box"><div class="charthead"><h3>Update wall time</h3><strong id="seconds"></strong></div><div id="latency"></div><p class="small">Measured with research request sharing and concurrent workloads.</p></section></div>
<div id="metrics"></div><div id="notes" role="status"></div>
<nav id="views" aria-label="Trace section"></nav>
<section id="detail" class="surface"></section>
</main>
<footer class="wrap">Offline snapshot · Maharana et al., LoCoMo, ACL 2024 · Text-only experimental derivatives under CC BY-NC 4.0 · Historical exposure makes the comparison retrospective.</footer>
<script type="application/json" id="dataset">__PAYLOAD__</script>
<script>
"use strict";
const by=id=>document.getElementById(id), data=JSON.parse(by('dataset').textContent);
by('dataset').remove();
const all=Object.values(data).flat(), unique=a=>Array.from(new Set(a)), fmt=(x,n=0)=>x==null?'—':Number(x).toLocaleString('en-US',{maximumFractionDigits:n,minimumFractionDigits:n});
const count=(a,key)=>a.reduce((s,r)=>s+(r[key]||0),0), ids=a=>a?.length?a.join(' · '):'—';
const labels={B1:'One-pass direct',B2:'Direct + revision',B1p:'Two-paragraph digest',B1s:'Short entries',JG:'Joint + greedy',JS:'Joint + set cover',C2:'Topic duals',D2:'Individual duals',S2:'Topic similarity'};
const tracks={B:'1,000-token cap',F:'Preservation first',B15:'1,500-token cap'};
const cats={1:'Multi-hop',2:'Temporal',3:'Open-domain',4:'Single-hop',5:'Adversarial'};
const el=(name,text,cls)=>{let n=document.createElement(name);if(text!=null)n.textContent=text;if(cls)n.className=cls;return n};
const append=(p,...nodes)=>{p.append(...nodes);return p};
const button=(text,fn)=>{let n=el('button',text);n.type='button';n.onclick=fn;return n};
function options(n,values,names={},start=null){
 let old=start??n.value;n.replaceChildren();
 for(const v of values){let o=el('option',names[v]||v);o.value=v;n.append(o)}
 if(values.includes(old))n.value=old;
}
function table(head,rows,wide=[],flow=[],marked=[]){
 let t=el('table'),h=el('tr'),b=el('tbody');
 head.forEach(v=>h.append(el('th',v)));t.append(append(el('thead'),h),b);
 rows.forEach((r,k)=>{let tr=el('tr',null,marked[k]?'kept':'');
  r.forEach((v,i)=>{let cell=el('td',null,wide.includes(i)?'wide':flow.includes(i)?'flow':'');
   if(v instanceof Node)cell.append(v);else cell.textContent=v??'—';tr.append(cell)});
  b.append(tr)});
 return append(el('div',null,'scroll'),t);
}
function details(label,text){return append(el('details'),el('summary',label),el('pre',text))}
function paragraph(s){return el('p',s,'muted')}
function tag(s,warn=false){return el('span',s,warn?'tag warn':'tag')}
function title(left,right){return append(el('div',null,'titlebar'),el('h3',left),el('small',right))}
function tile(label,number,note){return append(el('div',null,'tile'),el('span',label,'small'),el('strong',number),el('span',note,'small'))}
let chain,idx=0,tab='Memory',qaPage=0,filter='All',candidateFilter='New';
const run=by('run'),conv=by('conv'),track=by('track'),arm=by('arm'),detail=by('detail');
by('inventory').textContent=fmt(all.length)+' trajectories  ·  '+fmt(all.reduce((a,c)=>a+c.rows.length,0))+' updates  ·  '+fmt(all.reduce((a,c)=>a+c.qa.length,0))+' predictions';
function choose(first=false){
 let list=data[run.value];
 options(conv,unique(list.map(c=>c.conv)));list=list.filter(c=>c.conv===conv.value);
 options(track,unique(list.map(c=>c.track)).sort(),tracks);list=list.filter(c=>c.track===track.value);
 let arms=list.map(c=>c.arm);
 options(arm,arms,Object.fromEntries(arms.map(a=>[a,a+' · '+(labels[a]||'Other')])),first&&arms.includes('C2')?'C2':null);
 let next=list.find(c=>c.arm===arm.value);
 if(chain?.conv!==next.conv||first)idx=next.rows.length-1;
 chain=next;idx=Math.min(idx,next.rows.length-1);qaPage=0;filter='All';render();
}
function svgNode(tag,attrs,text){
 let n=document.createElementNS('http://www.w3.org/2000/svg',tag);
 Object.entries(attrs).forEach(([k,v])=>n.setAttribute(k,v));
 if(text!==undefined)n.textContent=text;return n;
}
function chart(target,key,color,threshold){
 const values=chain.rows.map(r=>r[key]),high=Math.max(...values,threshold||0,.01)*1.11;
 let svg=svgNode('svg',{viewBox:'0 0 500 125',role:'img','aria-label':key==='tokens'?'Memory tokens by session':'Seconds by session'});
 let step=437/values.length,y=v=>100-87*v/high,x=i=>50+step*(i+.5);
 [0,high/2,high].forEach(v=>{
 svg.append(svgNode('line',{x1:49,x2:489,y1:y(v),y2:y(v),stroke:'#e4ebe8'}));
 svg.append(svgNode('text',{x:42,y:y(v)+4,'text-anchor':'end'},fmt(v,key==='tokens'?0:1)))});
 let area=values.map((v,i)=>x(i)+','+y(v)).join(' ');
 svg.append(svgNode('polygon',{points:x(0)+',100 '+area+' '+x(values.length-1)+',100',fill:color,opacity:.09}));
 svg.append(svgNode('polyline',{points:area,stroke:color,'stroke-width':2.2,fill:'none'}));
 if(threshold)svg.append(svgNode('line',{x1:49,x2:489,y1:y(threshold),y2:y(threshold),stroke:'#b76036','stroke-dasharray':'5 4'}));
 svg.append(svgNode('line',{x1:x(idx),x2:x(idx),y1:9,y2:100,stroke:color,opacity:.5}));
 values.forEach((v,i)=>{
  svg.append(svgNode('circle',{cx:x(i),cy:y(v),r:i===idx?5.5:3.1,fill:color,stroke:'white','stroke-width':1}));
  if(!i||i===values.length-1||(i+1)%5===0&&i<values.length-2)svg.append(svgNode('text',{x:x(i),y:118,'text-anchor':'middle'},i+1));
  let hit=svgNode('rect',{x:50+i*step,y:0,width:step,height:120,fill:'transparent',cursor:'pointer'});
  hit.append(svgNode('title',{},'Session '+(i+1)+' · '+fmt(v,key==='tokens'?0:2)));
  hit.onclick=()=>{idx=i;render()};svg.append(hit);
 });
 by(target).replaceChildren(svg);
}
function render(){
 const r=chain.rows[idx],prev=chain.rows[idx-1],end=chain.rows.length,limit={B:1000,B15:1500}[chain.track];
 by('sessionTitle').textContent='Session '+r.session+' of '+end;
 by('compare').textContent=[run.value,chain.conv,chain.arm,tracks[chain.track]].join('  /  ');
 let timeline=by('timeline');timeline.replaceChildren();
 chain.rows.forEach((v,i)=>{let b=button(i+1,()=>{idx=i;render()});
 b.setAttribute('aria-current',String(i===idx));b.setAttribute('aria-label','Session '+(i+1));
 if(v.errors.length||v.lossy||v.source_fallback)b.className='warn';timeline.append(b)});
 let active=timeline.children[idx];
 if(timeline.scrollWidth>timeline.clientWidth)timeline.scrollLeft=active.offsetLeft-timeline.offsetLeft-timeline.clientWidth/2;
 by('tokens').textContent=fmt(r.tokens)+' tokens';by('seconds').textContent=fmt(r.seconds,2)+' s';
 chart('storage','tokens','#00675c',limit||1000);chart('latency','seconds','#435e9c');
 by('storageNote').textContent=limit?'Dashed line marks the '+fmt(limit)+'-token cap.':'Dashed line marks a 1,000-token reference. This track has no cap.';
 const groups=[r.calls.filter(c=>c.kind!=='audit'),r.calls.filter(c=>c.kind==='audit')];
 const usage=(group,name)=>tile(name,fmt(count(group,'in_tokens'))+' / '+fmt(count(group,'out_tokens')),group.length+' calls · input / output tokens');
 by('metrics').replaceChildren(tile('Complete state',fmt(r.bytes)+' B',fmt(r.records)+' records · '+fmt(r.text_tokens)+' text tokens'),usage(groups[0],'Generation'),usage(groups[1],'Online audit'),tile('Solver omissions',r.final?fmt((r.continuation||r.final).omitted.length):'—',r.final?'of '+fmt(Object.keys(r.facts).length)+' operational targets':'No coverage matrix'));
 let notes=by('notes');notes.replaceChildren();let flags=[...r.errors];
 if(r.lossy)flags.push('Lossy selection');if(r.source_fallback)flags.push('Extractive fallback · '+r.source_fallback.length+' turns added');
 if(r.missed_acquisition)flags.push('No new fallback turn fit');
 if(r.target_errors?.length)flags.push('Target support flagged · '+unique(r.target_errors).join(', '));
 if(limit&&r.tokens>limit)flags.push('Over budget');
 if(flags.length)notes.append(el('div',flags.join('   /   '),'warning'));
 let views=by('views');views.replaceChildren();
 ['Memory','Candidates','Solver','Requests','QA'].forEach(v=>{let b=button(v==='QA'?'QA · '+chain.qa.length:v,()=>{tab=v;renderTab()});b.dataset.tab=v;views.append(b)});
 renderTab();
}
function renderTab(){
 for(let b of by('views').children)b.setAttribute('aria-pressed',String(b.dataset.tab===tab));
 detail.replaceChildren();
 const r=chain.rows[idx],prev=chain.rows[idx-1];
 if(tab==='Memory'){
  let read=(heading,t)=>append(el('section',null,'readout'),title(heading,t?fmt(t.tokens)+' tokens':'Empty'),el('pre',t?t.memory:'Start of conversation'));
  let delta=r.tokens-(prev?.tokens||0);
  detail.append(title('Stored text',(delta>=0?'+':'')+fmt(delta)+' tokens in this update'),append(el('div',null,'duo'),read('Previous memory',prev),read('Current memory',r)));
  if(r.source_fallback)detail.append(paragraph('Fallback source turns · '+ids(r.source_fallback)));
  detail.append(details('State digest · SHA-256',r.memory_hash));
 }else if(tab==='Candidates')candidates(r);
 else if(tab==='Solver')solver(r);
 else if(tab==='Requests')requests(r);
 else showQA();
}
function raw(r){
 r.calls.filter(c=>c.kind!=='audit').forEach(c=>detail.append(details(c.kind+' · generated response',c.text||'No response text')));
}
function candidates(r){
 if(!r.pool){
  detail.append(paragraph(r.proposals?'Direct consolidation produces complete proposals. No fact matrix is available.':'No valid candidate pool was recorded.'));
  if(r.proposals)detail.append(table(['Proposal','Tokens','Validation issues'],r.proposals.map((p,i)=>[i+1,p.tokens,ids(p.issues)])));
  raw(r);return;
 }
 const last=r.continuation||r.final,keep=new Set(last.selected);
 const actions=el('div',null,'actions');
 for(const choice of ['New','All','Chosen','Audited']){
  const b=button(choice,()=>{candidateFilter=choice;renderTab()});b.setAttribute('aria-pressed',String(choice===candidateFilter));actions.append(b)}
 detail.append(actions,paragraph('Green rows were selected by the last solver pass. G, S and R denote candidate grounding, target source support and target retention. Each S and R character follows the claimed ID order. Unchanged history keeps its existing edges.'));
 let rows=[],marked=[];
 for(const [id,c] of Object.entries(r.pool)){
  const done=Object.hasOwn(r.judgments||{},id),v=r.judgments?.[id];
  if(candidateFilter==='New'&&!c.stage||candidateFilter==='Chosen'&&!keep.has(id)||candidateFilter==='Audited'&&!done)continue;
  let text=el('div',c.text);
  const spans=c.claimed.map(k=>{const f=r.facts[k];return k+' · '+(f.source||'')+'\n'+r.pool[k].text+(f.span?'\nSource turn · '+f.span:'')});
  text.append(details('Inspect targets',spans.join('\n\n')));
  let audit=v?v.join(' / '):done?'Unknown':c.stage?'Unaudited':'Carry';
  rows.push([id,c.stage,c.cost,text,ids(c.claimed),c.screen||'—',ids(r.provisional.edges[id]),audit,ids(last.edges[id])]);marked.push(keep.has(id));
 }
 if(rows.length)detail.append(table(['ID','Stage','Tokens','Candidate text','Claimed','Screen','Estimated','G / S / R','Eligible'],rows,[3],[],marked));
 else detail.append(paragraph('No matching records for this filter.'));
 if(r.source_fallback)detail.append(paragraph('Additional extractive fallback turns · '+ids(r.source_fallback)));
}
function solver(r){
 if(!r.final){detail.append(paragraph('No solver pass on this update.'));return}
 let attempts=[],rows=[];
 for(let key of ['initial','provisional','final','continuation']){
  let run=r[key];if(!run)continue;
  rows.push([key,run.mode,fmt(run.full_tokens),fmt(run.tokens),fmt(run.seconds*1000,2),ids(run.selected),ids(run.omitted)]);
  for(let a of run.attempts)attempts.push([key,a.budget??'Full cover',a.status,fmt(a.objective,2),fmt(a.bound,2),fmt(a.gap,5),a.seconds==null?'—':fmt(a.seconds*1000,2)]);
 }
 detail.append(title('Selection passes','Costs include serialization'),table(['Pass','Method','Full-cover tokens','Selected tokens','Time ms','Chosen IDs','Omitted targets'],rows,[5],[6]));
 detail.append(paragraph('The continuation pass applies when complete audited coverage failed. Extractive fallback can add text beyond the selected columns. Solver omissions measure operational targets only.'));
 detail.append(title('Optimization attempts','Budgeted objectives combine coverage and cost'),table(['Pass','Budget','Status','Objective','Bound','Gap','Time ms'],attempts,[2]));
 let lp=r.initial;
 if(lp?.prices){
  detail.append(title('Initial LP duals','Objective '+fmt(lp.lp_objective,2)+' · '+fmt(lp.lp_seconds*1000,2)+' ms'),paragraph(lp.lp_status));
  if(r.groups?.length)detail.append(paragraph('Stage 2 groups · '+r.groups.map(g=>g.join(' + ')).join('   /   ')));
  detail.append(table(['Fact','Dual price','Operational target'],Object.entries(lp.prices).map(([k,v])=>[k,fmt(v,2),r.pool[k].text]),[2]));
 }
}
function requests(r){
 detail.append(title('Logical requests',r.calls.filter(c=>c.shared).length+' reused in research'),paragraph('Shared rows charge the underlying request for comparison. Reused or overlapping durations do not sum to update wall time.'));
 detail.append(table(['Stage','Input','Output','Limit','Seconds','Shared','Finish','Error'],r.calls.map(c=>[c.kind,fmt(c.in_tokens),fmt(c.out_tokens),fmt(c.max_tokens),fmt(c.seconds,2),c.shared?'Yes':'No',c.finish,c.error]),[],[7]));
 let sub=[['Pool construction',r.reconstruction_pool_seconds],['Signatures',r.signature_seconds],['Grouping',r.group_seconds]].filter(v=>v[1]!=null);
 if(sub.length)detail.append(append(el('div',null,'tags'),...sub.map(([k,v])=>tag(k+' · '+fmt(v*1000,2)+' ms'))));
 raw(r);
}
function showQA(){
 const qa=chain.qa;
 if(!qa.length){detail.append(paragraph('No QA predictions were embedded for this trajectory.'));return}
 const mean=xs=>xs.length?fmt(100*count(xs,'score')/xs.length,1)+'% · '+xs.length+' items':'—';
 const ref=qa.filter(q=>q.category!==5),adv=qa.filter(q=>q.category===5);
 detail.append(title(chain.qaType+' QA · session '+chain.rows.length,'Independent of the selected timeline position'),paragraph('Categories 1–4 · '+mean(ref)+'     /     Adversarial abstention · '+mean(adv)));
 const subsets=['All','Categories 1–4',...unique(qa.map(q=>q.category)).sort().map(c=>cats[c]),'Zero score','Failed requests'];
 const select=el('select');select.setAttribute('aria-label','Filter predictions');options(select,subsets,{},filter);
 select.onchange=()=>{filter=select.value;qaPage=0;renderTab()};
 const rows=qa.filter(q=>filter==='All'||filter===cats[q.category]||filter==='Categories 1–4'&&q.category!==5||filter==='Zero score'&&q.score===0||filter==='Failed requests'&&q.error);
 const pages=Math.max(1,Math.ceil(rows.length/10));qaPage=Math.min(qaPage,pages-1);
 const a=button('Previous',()=>{qaPage--;renderTab()}),b=button('Next',()=>{qaPage++;renderTab()});
 a.disabled=!qaPage;b.disabled=qaPage+1>=pages;
 detail.append(append(el('div',null,'actions'),select,a,el('span',(qaPage+1)+' / '+pages+' · '+rows.length+' questions','small'),b));
 if(rows.length)detail.append(table(['ID','Category','Question','Prediction','Score','In / out','Seconds'],rows.slice(qaPage*10,qaPage*10+10).map(q=>[q.qid,cats[q.category],q.question,q.error||q.prediction,fmt(q.score,3),q.in_tokens+' / '+q.out_tokens,fmt(q.seconds,2)]),[2],[3]));
 else detail.append(paragraph('No predictions match this filter.'));
}
options(run,Object.keys(data));
if(data.eval)run.value="eval";
[run,conv,track,arm].forEach(s=>s.onchange=()=>choose());
choose(true);
</script></body></html>'''


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folders",nargs="+",type=Path)
    p.add_argument("--out",type=Path,default=Path("EXPLORER.html"))
    p.add_argument("--no-qa",action="store_true",help="Omit QA inputs and predictions, including prefix predictions.")
    args=p.parse_args()
    if args.out.suffix.lower()!=".html":
        p.error("Output must be an HTML file")
    groups=collect(args.folders,args.no_qa)
    report=PAGE.replace("__PAYLOAD__",as_json(groups))
    args.out.write_text(report,encoding="utf-8")
    print(json.dumps({"out":str(args.out),"bytes":args.out.stat().st_size,
        "trajectories":sum(map(len,groups.values())),"sessions":sum(len(c["rows"]) for cs in groups.values() for c in cs),
        "predictions":sum(len(c["qa"]) for cs in groups.values() for c in cs)}))


if __name__=="__main__":
    main()
