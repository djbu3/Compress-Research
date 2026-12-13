"""Build a responsive static reader. The scatter is fully inline and works offline."""
from pathlib import Path
from markdown_it import MarkdownIt
import html,re
md=MarkdownIt('commonmark',{'html':False}).enable('table')
parts=[('FINDING','Decision'),('RESULTS','Numbers'),('FRONTIER','Explorer'),('CASES','Evidence'),('BASELINES','Controls'),('EXPERIMENTS','Methods'),('LITERATURE','Prior work'),('IDEAS','Ideas'),('SCALE-PLAN','Scale'),('LOG','Log'),('README','Replay')]
def anchor(x):return x.lower().replace('-','')
def content(name):
    if name=='FRONTIER':return '<h1>Explore the measured frontier</h1><p>The interactive plot uses the original body and vector accounting. Use Full and 256 together to distinguish storage from retrieval loss.</p><iframe title="Interactive storage and recall plot" loading="lazy" srcdoc="'+html.escape(Path('FRONTIER.html').read_text(),quote=True)+'"></iframe>'
    body=md.render(Path(name+'.md').read_text())
    for path,title in parts:body=body.replace('href="'+path+('.html' if path=='FRONTIER' else '.md')+'"','href="#'+anchor(path)+'"')
    return body.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
nav=''.join('<a href="#'+anchor(k)+'">'+v+'</a>' for k,v in parts)
body=''.join('<section id="'+anchor(k)+'">'+content(k)+'</section>' for k,_ in parts)
Path('REPORT.html').write_text('''<!doctype html><html lang="en"><meta charset=utf-8><meta name="viewport" content="width=device-width, initial-scale=1"><title>When a second turn earns its place</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f4ef;color:#142f33;font:17px/1.63 system-ui,sans-serif}
header{background:#0e343d;color:#fafbf8;padding:3.8rem max(6vw,20px) 2.7rem}header h1{font:clamp(42px,5vw,74px)/1.07 Georgia,serif;max-width:960px;margin:18px 0 30px}header p{color:#c1e7de;font-size:15px;letter-spacing:.05em}aside{display:flex;flex-wrap:wrap;gap:2.3rem}aside b{display:block;font-size:34px;font-weight:600;color:#f4cf8b}aside div{font-size:14px}nav{display:flex;align-items:center;gap:1.3rem;padding:.9rem 5%;position:sticky;top:0;overflow:auto;white-space:nowrap;background:#fff;z-index:3;border-bottom:1px solid #b8cac8;font-size:14px;font-weight:650}nav a{text-decoration:none}
a{color:#046e6b;text-underline-offset:3px}main{max-width:1250px;margin:auto}section{padding:2.2rem clamp(16px,4vw,60px);margin:1.6rem 0;background:white;border:1px solid #d3e0db;scroll-margin-top:58px}section h1{font:clamp(32px,3.7vw,47px)/1.12 Georgia,serif;color:#0f4546}p,ul,ol,blockquote{max-width:940px}h2{line-height:1.3;margin-top:1.9em;font-size:25px}h3{font-size:20px}li{margin-bottom:.6em}p,li,td{overflow-wrap:anywhere}.scroll{overflow:auto;max-height:650px}table{border-collapse:separate;border-spacing:0;font-size:14px;line-height:1.4;width:100%;font-variant-numeric:tabular-nums}td,th{padding:.68rem .6rem;min-width:55px;border-bottom:1px solid #d3e0db;vertical-align:top;text-align:left}th{position:sticky;top:0;background:#174953;color:white}td:first-child{min-width:115px;font-weight:600}tr:nth-child(even){background:#eff6f4}tr:hover{background:#fff5dc}blockquote{padding:.3em 1.4em;border-left:4px solid #8fc5b9;background:#eff6f4;margin:0;font-size:15px}pre{overflow:auto;padding:1em;background:#eef2f0;font-size:14px}iframe{border:0;width:100%;height:1100px}code{font-size:.91em}#cases h2{font-size:21px}#cases{max-height:850px;overflow:auto}
@media print{nav,iframe,#frontier{display:none}.scroll,#cases{max-height:none;overflow:visible}body{font-size:11pt}section{padding:0;border:0;break-before:page}table{font-size:8pt}th,td{padding:3px}}
</style>
<header><p>CONVERSATIONAL MEMORY &nbsp; / &nbsp; RETRIEVAL STUDY &nbsp; / &nbsp; 13 DEC 2026</p><h1>How much evidence fits in 256 tokens?</h1><aside><div><b>63.08%</b>Complete · lexical pair reranking</div><div><b>32.42%</b>Complete · original dense search</div><div><b>14.99%</b>Full preservation · capped events</div></aside><p>LoCoMo · 7 exposed histories · 1,001 positive questions · AI-assisted evidence review</p></header><nav>'''+nav+'</nav><main>'+body+'</main></html>')
