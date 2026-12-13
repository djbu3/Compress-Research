"""Storage encoder. This module is never given queries, rankings or labels."""
from common import *
from functools import lru_cache
from tokenizers import Tokenizer
tok=Tokenizer.from_file(str(BASE/'assets/tokenizer.json'))
@lru_cache(40000)
def tokens(s):return len(tok.encode(s,add_special_tokens=False).ids)
# Repeat the previous segmentation rule exactly.
@lru_cache(40000)
def split(line):
    if tokens(line)<=96:return [line.strip()]
    out=[]
    while tokens(line)>64:
        cut=tok.encode(line,add_special_tokens=False).offsets[63][1]
        stops=[m.end() for m in re.finditer(r'[.!?;]\s+',line[:cut])]
        j=next((v for v in stops[::-1] if tokens(line[:v])>=22),0)
        if not j:j=line.rfind(' ',0,cut)+1 or cut
        out.append(line[:j].strip());line=line[j:]
    if line:out.append(line.strip())
    return out
def passages(lines):return [r for line in lines for r in split(line)]
DATE=re.compile(r'^(\d{1,2} [A-Za-z]+,? \d{4})(:? .*)$')
def date(line):
    m=DATE.match(line);return m[1] if m else None
def blocks(texts):
    out=[];current=''
    for j,line in enumerate(texts):
        d=date(line)
        if d:current=d
        out.append(current)
    return out
def plain(lines):return ''.join(x+'\n' for x in lines)
def pack(lines):
    """Deterministically factor consecutive report-date fields. Escape atypical lines."""
    out=[];prior=None
    for l in lines:
        g=DATE.match(l)
        if not g:
            out.append('!'+l);continue
        if prior!=g[1]:out.append('@'+g[1]);prior=g[1]
        out.append(g[2])
    return plain(out)
def unpack(s):
    prior='';out=[]
    for l in s.splitlines():
        if l.startswith('@'):prior=l[1:]
        elif l.startswith('!'):out.append(l[1:])
        else:out.append(prior+l)
    return out
def raw_session(s):
    d=s['date'].split(' on ')[-1]
    return [d+' '+t['speaker']+'| '+re.sub(r'\s+',' ',t['text']).strip() for t in s['turns']]
def generated(s,writer):
    lines=writer['text'].strip().splitlines()
    if writer['reason']!='stop':lines=lines[:-1]
    out=[]
    for x in lines:
        t=re.sub(r'^\s*(?:[-•*]|\d+[.)])\s*','',x).strip()
        if t and len(t)>5:out.append(s['date'].split(' on ')[-1]+' '+t)
    return out
def stream(h,name):
    sessions=read('sources/conv-'+h+'.json')
    for s in sessions:
        k=s['session']
        if name=='raw':yield k,raw_session(s),None
        else:
            w=read(Path('writers2',name,'conv-'+h,f'{k:03}.json'))
            yield k,generated(s,w),w
def snapshot(h,arm,step,content,codec):
    lines=unpack(content) if codec=='dates' else content.splitlines()
    return dict(h=h,arm=arm,step=step,codec=codec,memory=content,sha=sha(content),tokens=tokens(content),text_bytes=len(content.encode()),records=passages(lines))
def archived(h,step=None):
    sub='pilot' if h=='41' else 'dev' if h in DEV else 'eval'
    x=read(BASE/'states'/('conv-'+h+'.json'))
    k=step or max(r['session'] for r in x if r['run']==sub)
    for r in x:
        if r['session']==k and (r['run'] in [sub,'raw'] or k==3 and r['run'] in ['paired','policy']):
            name=('paired_' if r['run']=='paired' else '')+r['arm']
            v=snapshot(h,name,k,r['memory'],'plain')
            assert v['sha']==r['digest'];v['source_key']=r['key']
            yield v
def init(h):
    xs=list(archived(h));ref=read(BASE/'parts'/('conv-'+h+'.json'))
    for r in xs:
        old=next(x for x in ref['rows'] if x['key']==r['source_key'])
        assert [ref['records'][i] for i in old['ids']]==r['records']
        emit(Path('snap',h,r['arm']+'.json'),r)
    return xs
if __name__=='__main__':
    for h in ids(sys.argv[1]):log(h,[(r['arm'],r['tokens'],len(r['records'])) for r in init(h)])
