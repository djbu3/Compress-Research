"""Optional offline HTML edition. Built with the host's markdown-it-py 3.0.0."""
from markdown_it import MarkdownIt
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from urllib.parse import unquote
import re
md=MarkdownIt('commonmark',{'html':False}).enable('table')
header='''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'">
<title>LoCoMo · Memory under a 1,000-token cap</title>
<style>
*{box-sizing:border-box}html{scroll-padding-top:5rem}body{margin:0;background:#fafaf6;color:#142d34;font:17px/1.6 'Segoe UI',system-ui,sans-serif}
nav{background:#112e38;color:#fff;display:flex;align-items:center;gap:24px;padding:.95rem max(5vw,(100% - 1150px)/2);position:sticky;top:0;z-index:2;font-size:15px;overflow:auto;white-space:nowrap}
nav a{color:#e9faf6;text-decoration:none}nav a:last-child{color:#90ebce;font-weight:700}nav b{margin-right:auto;letter-spacing:1px}
main{width:min(90vw,1150px);margin:3rem auto}article{padding:1rem 0 4rem;border-bottom:1px solid #839698}
article>p,article>ul,article>ol{max-width:88ch}aside{font-size:13px;font-weight:700;letter-spacing:.11em;color:#177458;text-transform:uppercase}
h1,h2,h3{line-height:1.18;letter-spacing:-.025em;text-wrap:balance}h1{font-size:clamp(2rem,4.4vw,3.3rem);max-width:27ch;margin:.6rem 0 1.6rem}h2{font-size:1.75rem;margin:2.4rem 0 1rem}h3{font-size:1.25rem;margin-top:1.8rem}a{color:#006852;text-underline-offset:3px}
li+li{margin-top:.7rem}code,pre{font:14px/1.55 Consolas,monospace;overflow-wrap:anywhere}pre{overflow:auto;background:#edf1ee;padding:1rem;white-space:pre-wrap}blockquote{margin-left:0;padding-left:1rem;border-left:3px solid #aad4c7}
.scroll{overflow:auto;margin:1.4rem 0;background:#fff;border:1px solid #d6e1dd;border-radius:9px}
table{border-collapse:collapse;min-width:100%;font-variant-numeric:tabular-nums;font-size:15px;line-height:1.36}
th,td{padding:.7rem .85rem;text-align:left;border-bottom:1px solid #e1eae7}th{background:#1a4351;color:white;font-weight:600}
tr:nth-child(even){background:#f3f6f4}td:first-child{font-weight:600;min-width:6rem}tr:hover td{background:#e0f5eb}td strong{color:#005644}
#comparison td,#development td{white-space:nowrap}
#study .scroll:nth-of-type(-n+2) tbody tr:nth-child(2){background:#daf2e7}
#study>p:first-of-type,#study>p:nth-of-type(2){font-size:1.08em}
@media print{nav{display:none}main{width:100%;margin:0}.scroll{overflow:visible}table{font-size:8pt}th,td{padding:3px}tr{break-inside:avoid}article{break-before:page}article:first-of-type{break-before:auto}body{font-size:11pt}th{color:#142d34}}
</style></head><body>
<nav><b>LoCoMo</b><a href="#study">Findings</a><a href="#comparison">Final tables</a><a href="#ablation">Ablations</a><a href="#development">Development</a><a href="#pilot">Pilot</a><a href="#reproduce">Reproduce</a><a href="EXPLORER.html">Trace explorer ↗</a></nav>
<main>'''
pages={'RESULTS.md':('study','13 December 2026 · DGX Spark · Retrospective study'),'eval/TABLES.md':('comparison','Seven conversations · 35 complete trajectories'),'ABLATIONS.md':('ablation','Controlled tests · 9 matched inputs'),'dev/TABLES.md':('development','Two development conversations · 16 complete trajectories'),'PILOT.md':('pilot','conv-41 · Actual dialogue and memory states'),'README.md':('reproduce','Local archive · Setup and verification')}
chunks=[header]
for file,(key,label) in pages.items():
    body=md.render(Path(file).read_text()).replace('href="START_HERE.html"','href="#study"')
    for item,(target,_) in pages.items():
        body=body.replace('href="'+item+'"','href="#'+target+'"')
    body=body.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
    chunks.append('<article id="'+key+'"><aside>'+escape(label)+'</aside>'+body+'</article>')
output='\n'.join(chunks)+'</main></body></html>'
class Check(HTMLParser):
    def handle_starttag(self,tag,attrs):
        if tag=='a':
            value=unquote(dict(attrs)['href'])
            if value.startswith('#'):assert value[1:] in {k for k,_ in pages.values()}
            elif not value.startswith(('https://','http://')):assert Path(value).exists(),value
        assert tag not in ('script','iframe','img','form')
Check().feed(output)
assert output.count('<table>')>=30 and '10.29' in output and '7,445' in output
Path('START_HERE.html').write_text(output)
print('Passed link validation,',output.count('<table>'),'tables,',len(output.encode()),'bytes.')
