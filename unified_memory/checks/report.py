from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote
class Index(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[];self.ids=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.add(a['id'])
        if tag=='a' and 'href' in a:self.links.append(a['href'])
p=Index();p.feed(Path('REPORT.html').read_text())
bad=[]
for l in p.links:
    if l.startswith('https://') or l.startswith('http://'):continue
    if l.startswith('#'):
        if l[1:] not in p.ids:bad.append(l)
        continue
    if not Path(unquote(l.split('#')[0])).exists():bad.append(l)
assert not bad,bad
assert len(p.ids)>=19
print('Verified',len(p.links),'link locations including offline chapters. Remote URLs excluded from file test.')
