"""Small offline report renderer. No network dependencies at read time."""
from pathlib import Path
from markdown_it import MarkdownIt
import re,html
source=Path('RESULTS.md').read_text()
content=MarkdownIt('commonmark',{'html':False}).enable('table').render(source)
content=content.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
nav=[]
def heading(m):
    n=len(nav)
    label=['Recall','Failures','History','Costs','Frontiers','Reliability','Other runs','Reproduction'][n]
    nav.append(f'<a href="#s{n}">{label}</a>')
    return f'<h2 id="s{n}">{m[1]}</h2>'
content=re.sub(r'<h2>(.*?)</h2>',heading,content)
assert len(nav)==8
styles="""
*{box-sizing:border-box}
body{margin:0;background:#f7f8f6;color:#162e3b;font-family:Inter,'Segoe UI',Arial,sans-serif;font-size:16px;line-height:1.57}
main,header div{max-width:1160px;margin:auto;padding:0 27px}
header{background:#122f3b;color:#fff}
header div{display:flex;align-items:center;gap:24px;height:58px}
header a{margin-left:auto;color:#e4f8ea;font-weight:600}
header span{font-size:13px;opacity:.77}
main{padding-bottom:64px}
nav{padding:16px 0 12px;display:flex;flex-wrap:wrap;gap:8px 24px;border-bottom:1px solid #cbd6d2;font-weight:600;font-size:14px}
h1{font-family:Georgia,serif;font-weight:500;margin:32px 0 22px;font-size:clamp(34px,4vw,52px);line-height:1.14;letter-spacing:-1.5px}
h2{margin:42px 0 10px;border-top:1px solid #c9d4d1;padding-top:21px;font-size:29px;line-height:1.2;letter-spacing:-.7px}
h3{font-size:21px;letter-spacing:-.4px;margin:27px 0 9px}
a{color:#096c60;text-underline-offset:3px;text-decoration-thickness:1px}
p,ul{max-width:96ch;margin:12px 0}
li{margin-bottom:8px}
h1+p{font-size:18px;max-width:90ch}
h1+p+p{border-left:4px solid #bd8437;padding:10px 16px;background:#fff6e8}
h1+p+p+p{font-size:14px;font-weight:600}
strong{color:#0d4d49}
.scroll{max-width:100%;overflow:auto;border-radius:8px;border:1px solid #cfdbd7;margin:18px 0 20px;background:white}
table{border-spacing:0;font-variant-numeric:tabular-nums;font-size:14px;line-height:1.35;width:100%}
td,th{padding:10px 12px;white-space:nowrap;vertical-align:middle;text-align:left}
td{border-top:1px solid #e3eae8}
th{background:#dfede9;color:#123b40}
tbody tr:nth-child(even){background:#f8faf9}
tbody tr:hover{background:#f6f0d9}
td:first-child{font-weight:600}
#s0+p+.scroll tr:nth-child(4){background:#e3f2e9;color:#0a5045;font-weight:700}
code{font-family:Consolas,monospace;font-size:.91em}
@media(max-width:670px){body{font-size:15px}main,header div{padding-left:16px;padding-right:16px}header span{display:none}header{font-size:14px}h2{font-size:25px}nav{gap:8px 16px}td,th{padding:8px}}
@media print{body{background:white;font-size:11px}nav,header{display:none}main{padding:0}td,th{font-size:9px;white-space:normal;padding:5px}h1{font-size:28px}h2,h3{break-after:avoid}.scroll{overflow:visible;break-inside:avoid}a{color:inherit}}
"""
page="""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'"><title>LoCoMo | Retrieval-only results</title><style>"""+styles+"""</style></head><body>
<header><div><b>LoCoMo / Results</b><span>Retrieval-only evaluation · 13 December 2026</span><a href="EVIDENCE.html">Open evidence explorer ↗</a></div></header><main><nav>"""+''.join(nav)+'</nav>'+content+'</main></body></html>'
Path('REPORT.html').write_text(page)
print('Tables',page.count('<table>'),'bytes',len(page.encode()))
