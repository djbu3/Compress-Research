"""Render reader, budget and risk comparisons offline, with no network dependencies."""
from lib import *
names={'raw':'Full source','event':'Dated events','atom':'Atoms','versions':'Full versions','graph':'Temporal graph','atomv':'Versioned atoms','unified':'Source + versions','raw_bm':'Source · BM25','raw_ce':'Source · rerank','source_recent_ce':'Source · rerank + recent','route':'Version routing','event_route':'Event routing','atom_ce':'Atoms · rerank','event_ce':'Events · rerank','recent':'Latest turns'}
dataset={}
for m in ['large','small']:
    C=rows('results/'+m+'_cost.csv');B=rows('results/'+m+'_burden.csv')
    dataset[m]={}
    for x,z in zip(C,B,strict=True):
        k=x['method'];assert k==z['method']
        dataset[m][k]=dict(name=names[k],**{a:float(x[a]) for a in 'joint safe data_bytes decoded positive content wrong reader_tokens writer_tokens rerank_tokens changes asks support'.split()},amb=int(z['committed']),after=int(z['after']))
d=dataset['large']
def chart():
    keys=['raw','event','atom','versions','unified','raw_ce','event_ce','route']
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="850" height="414" viewBox="0 0 850 414" role="img" aria-label="27B reader. Evidence available versus correctly used on 76 requests"><rect width="850" height="414" rx="12" fill="#f2f6f5"/><g font-family="Arial, sans-serif" fill="#123542">']
    def txt(x,y,t,size=14,weight=400):s.append(f'<text font-size="{size}" font-weight="{weight}" x="{x}" y="{y}">{t}</text>')
    def rect(x,y,w,h,c):s.append(f'<rect x="{x}" y="{y}" rx="2" width="{w}" height="{h}" fill="{c}"/>')
    txt(21,34,'How often could the reader use available evidence?',23,700)
    txt(21,60,'27B reader   /   76 requests with a unique target',15)
    txt(21,94,'Memory',14,700);txt(616,94,'Used / available',14,700);txt(761,94,'Bytes',14,700)
    for i,k in enumerate(keys):
        v=d[k];y=121+i*31
        txt(21,y,names[k],15)
        rect(189,y-13,399,15,'#dfe8e9');rect(189,y-13,v['support']*5.25,15,'#93cbc2');rect(189,y-13,v['safe']*5.25,15,'#14615d')
        txt(637,y,f"{v['safe']:.0f} / {v['support']:.0f}",15,700)
        txt(766,y,round(v['data_bytes']),15)
    rect(21,365,11,11,'#14615d');txt(41,375,'Correct content + exact evidence with support')
    rect(381,365,11,11,'#93cbc2');txt(401,375,'Available in context');rect(602,365,11,11,'#dfe8e9');txt(622,375,'Missing in context')
    txt(21,398,'Average compressed bytes per history. The last three methods deliver at most 192 evidence tokens.',13)
    return ''.join(s)+'</g></svg>'
Path('comparison.svg').write_text(chart())
template="""<!doctype html><html lang="en"><meta charset=utf-8><meta name="viewport" content="width=device-width,initial-scale=1"><title>Study 10 · Compare memory methods</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#123542;background:#f8f8f4;font:14px/1.5 system-ui,sans-serif}header{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 18px}h2{font:600 26px/1.15 Georgia,serif;margin:12px 0}select{background:white;color:#154e4a;border:1px solid #79aca8;border-radius:6px;padding:9px;font:inherit}label{display:grid;font-weight:600;gap:5px}.row{display:grid;grid-template-columns:minmax(142px,23%) 1fr minmax(52px,9%) 72px;align-items:center;gap:8px;padding:5px 6px;border-bottom:1px solid #dae5e2;font-variant-numeric:tabular-nums}.row:hover{background:white}.bar{height:14px;background:#e2eae8}.bar div{background:#17796d;height:100%}.head{font-weight:bold;color:#244c5a}.note{font-size:13px;color:#40615e}p{max-width:90ch}strong{color:#0f6158}.box{border-left:4px solid #17796d;background:#e4efec;padding:10px 12px;margin-top:12px}@media(max-width:550px){.row{font-size:12px;grid-template-columns:112px 1fr 30px 51px;gap:5px}}
</style>
<h2>What changes when the reader or the goal changes?</h2>
<header><label>Reader<select id="model"><option value="large">27B</option><option value="small">4B</option></select></label>
<label>Outcome<select id="outcome"><option value="safe">Grounded joint / 76</option><option value="joint">Exact joint / 76</option><option value="content">Content / 76</option><option value="positive">Target / 76</option><option value="support">Delivered / 76</option><option value="changes">Strict updates / 40</option><option value="amb">Unsafe edits / 16</option><option value="asks">Extra asks / 76</option><option value="after">Repaired after ASK / 16</option></select></label>
<label>Cost column<select id="cost"><option value="data_bytes">Stored bytes</option><option value="decoded">Evidence tokens</option><option value="writer_tokens">Writer tokens</option><option value="rerank_tokens">Reranker tokens</option><option value="reader_tokens">Reader tokens</option></select></label></header>
<div class="row head"><span>Method</span><span id="direction"></span><span>Hits</span><span>Cost</span></div><div id="rows"></div>
<div class="box" id="detail"></div>
<p class="note">Count bars show the fraction of eligible requests. Costs are per history for bytes and writing, per initial request otherwise. A question can score the correct value with an incomplete or wrong citation. Grounded joint also requires assessed evidence in storage and context. All reranking, routing, BM25 and latest-turn variants cap evidence at 192 tokens. Choose either model to compare the same inputs. Small differences may reverse under resampling.</p>
<script>
const DATA=REPLACE_DATA;
const sel=id=>document.getElementById(id);
function update(){
const c=sel('cost').value, m=sel('model').value, k=sel('outcome').value;
const n=({changes:40,amb:16,after:16})[k]||76;
const risk=k==='amb'||k==='asks';
const methods=Object.values(DATA[m]).sort((a,b)=>(risk?1:-1)*(a[k]-b[k])||a[c]-b[c]);
sel('direction').textContent=risk?'Fewer is better':'More is better';
sel('rows').innerHTML=methods.map(t=>'<div class="row"><span>'+t.name+'</span><div class="bar"><div style="width:'+100*t[k]/n+'%;background:'+(risk?'#ac522d':'#17796d')+'"></div></div><b>'+t[k]+'</b><span>'+Math.round(t[c])+'</span></div>').join('');
const a=DATA[m].unified,b=DATA[m].raw;
sel('detail').textContent='Source + versions scores '+a[k]+'/'+n+' versus '+b[k]+'/'+n+' for full source. The selected cost changes from '+Math.round(b[c])+' to '+Math.round(a[c])+'. Counts are paired by history. See the tables for uncertainty.';
}
['cost','outcome','model'].forEach(id=>sel(id).addEventListener('change',update));update()
</script></html>"""
Path('EXPLORER.html').write_text(template.replace('REPLACE_DATA',enc(dataset).decode()))
