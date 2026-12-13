"""Render a private self-contained offline reader. Local evidence links require the ZIP."""
from pathlib import Path
from markdown_it import MarkdownIt
from html import escape
import re
m=MarkdownIt('commonmark',{'html':False}).enable('table')
chapters={'FINDING': 'Research decision', 'EXPLORER': 'Explore tradeoffs', 'RESULTS': 'Measured results', 'analysis/TABLES': 'All comparisons', 'analysis/ACQUISITION': 'Where facts vanished', 'ARCHITECTURE': 'System design', 'analysis/structural/README': 'Bindings and codecs', 'analysis/retrieval/README': 'Evidence routing', 'EXPERIMENTS': 'Protocol and costs', 'analysis/PRIOR': 'Precedents', 'PAPER-IDEA': 'Reviewer assessment', 'data/KEYS': 'Adjudication', 'data/human': 'Human checks', 'data/native/README': 'Original edits', 'data/transfer/README': 'Transfer questions', 'data/ambiguity/README': 'Ambiguity pairs', 'REPRODUCE': 'Reproduction', 'LOG': 'Decisions and failures', 'README': 'Archive guide'}
links=''.join(f'<a href="#{k}" data-key="{k}"><span>{i:02d}</span> {v}</a>' for i,(k,v) in enumerate(chapters.items(),1))
content=[]
for k,title in chapters.items():
    if k=='EXPLORER':
        body='<iframe sandbox="allow-scripts" title="Offline evidence explorer" srcdoc="'+escape(Path('EXPLORER.html').read_text(),quote=True)+'"></iframe>'
    else:
        text=Path(k+'.md').read_text()
        body=m.render(text).replace('<table>','<div class="table"><table>').replace('</table>','</table></div>')
        if '/' in k:
            import posixpath
            body=re.sub(r'href="(?!#|https?://)([^"]+)"',lambda x:'href="'+posixpath.normpath(posixpath.join(posixpath.dirname(k),x[1]))+'"',body)
        body=re.sub(r'<img src="comparison.svg"[^>]*>',lambda _:Path('comparison.svg').read_text().replace('<svg ','<svg style="width:100%;height:auto" '),body)
        for y in chapters:
            body=body.replace('href="'+y+'.md"',f'href="#{y}"')
        body=body.replace('href="EXPLORER.html"','href="#EXPLORER"').replace('href="REPORT.html"','href="#FINDING"')
        body=re.sub(r'href="(?!#|https?://)([^"]+)"',r'class="archive" href="\1" title="Open inside the extracted archive"',body)
    content.append(f'<section id="{k}">'+body+'</section>')
doc="""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Can a memory be cheaper to revise? · 14 Dec 2026</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#193746;background:#f8f8f4;font:16px/1.62 system-ui,sans-serif}aside{position:fixed;inset:0 auto 0 0;width:240px;background:#102f3b;color:white;padding:26px 20px 40px;overflow:auto}aside b{color:#8bd3c3;letter-spacing:.15em;font-size:11px}aside h2{font:600 22px/1.26 Georgia,serif;color:white;margin:12px 0 19px}aside a{display:block;color:#e2efee;text-decoration:none;padding:6px;border-radius:6px;font-size:14px}aside span{color:#82b8bb;font-size:11px;padding-right:4px}aside a.active,aside a:hover{background:#265564;color:white}main{margin-left:240px;padding:34px clamp(16px,4vw,68px) 95px;max-width:1450px}header{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#226552;border-bottom:1px solid #c6d9d6;padding-bottom:14px}header a{float:right}section{max-width:1190px}section[hidden]{display:none}h1,h2,h3{line-height:1.2;color:#143345}h1{font:600 clamp(28px,3.5vw,48px)/1.12 Georgia,serif;margin:28px 0 20px;max-width:1000px}h2{font:600 28px/1.2 Georgia,serif;margin-top:38px}h3{font-size:18px}p,li{max-width:88ch}li{margin:7px 0}a{color:#006b65;text-underline-offset:3px}a.archive{text-decoration-style:dotted}code,pre{font:13px/1.55 ui-monospace,monospace}pre{background:#e7efee;padding:16px;overflow:auto;border-left:3px solid #218273}.table{max-width:100%;overflow:auto;border:1px solid #c7d8d6;border-radius:8px;margin:17px 0}table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums;line-height:1.42}th,td{padding:10px 12px;text-align:left;vertical-align:top;border-bottom:1px solid #dde4df}th{background:#164452;color:white}td{background:#fff}tr:nth-child(even) td{background:#edf4f0}tr:hover td{background:#e0eee9}td[style*="right"]{white-space:nowrap}#LITERATURE td,#IDEAS td{white-space:normal;min-width:130px}iframe{display:block;width:100%;height:85vh;border:0;margin-top:15px}footer{font-size:12px;color:#526671;margin-top:32px;border-top:1px solid #c7d8d6;padding-top:12px}strong{color:#12384a}@media(max-width:800px){aside{position:static;width:100%;padding:12px 16px}aside h2{font-size:18px;margin:3px 0}nav{display:flex;overflow:auto}aside a{white-space:nowrap}main{margin:0;padding:15px}header a{display:none}}@media print{aside,footer,header{display:none}main{margin:0;padding:0}.table{overflow:visible}table{font-size:9px}td,th{padding:3px}td[style*="right"]{white-space:normal}}
</style></head><body><aside><b>PRIVATE RESEARCH</b><h2>Can a memory be cheaper to revise?</h2><nav>"""+links+"""</nav></aside><main><header>14 Dec 2026 &nbsp; / &nbsp; Study 10 · Lifelong memory <a href="#EXPLORER">Interactive figures ↗</a></header>"""+''.join(content)+"""<footer>Chapters and interactive figures work offline. Open the study archive for dotted links to source and data. Earlier studies are in the private repository. Private study of evidence, targets and revisions.</footer></main>
<script>
function show(){let node=document.getElementById(location.hash.slice(1));if(!node||node.tagName!=='SECTION')node=document.getElementById('FINDING');
document.querySelectorAll('section').forEach(s=>s.hidden=s!==node);
document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('active',a.dataset.key===node.id));window.scrollTo(0,0)}
window.addEventListener('hashchange',show);show()
</script></body></html>"""
Path('REPORT.html').write_text(doc)
print('chapters',len(content),'links',len(re.findall('href=',doc)),'bytes',len(doc.encode()))
