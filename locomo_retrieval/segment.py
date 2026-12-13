"""State inputs only. The byte boundaries are the only document metadata."""
from functools import lru_cache
import re
from tokenizers import Tokenizer
from support import *
tok=Tokenizer.from_file('assets/tokenizer.json')
@lru_cache(None)
def count(s):return len(tok.encode(s,add_special_tokens=False).ids)
@lru_cache(None)
def split(line):
    if count(line)<=96:return [line]
    out=[]
    while count(line)>64:
        e=tok.encode(line,add_special_tokens=False);cut=e.offsets[63][1]
        boundaries=[m.end() for m in re.finditer(r'[.!?;]\s+',line[:cut])]
        x=next((i for i in boundaries[::-1] if count(line[:i])>=22),0)
        if not x:x=line.rfind(' ',0,cut)+1 or cut
        assert x>0
        out.append(line[:x]);line=line[x:]
    if line:out.append(line)
    return out
def chunks(s):
    out=[]
    for raw in s.splitlines(keepends=True):
        if not raw.strip():raise ValueError(raw)
        parts=split(raw.rstrip('\n'))
        out.extend(parts[:-1]);out.append(parts[-1]+('\n' if raw.endswith('\n') else ''))
    assert ''.join(out)==s
    return out
def go(file):
    c=file.stem;lookup={};rows=[]
    for state in read(file):
        s=state.pop('memory')
        assert sha(s.encode())==state['digest']
        parts=chunks(s);ids=[lookup.setdefault(t.strip(),len(lookup)) for t in parts]
        lengths=[len(t.encode()) for t in parts]
        rows.append(dict(**state,ids=ids,lens=lengths,bytes=len(s.encode()),tokens=count(s),
            text_tokens=sum(count(t) for t in s.splitlines()),lines=len(s.splitlines())))
    records=list(lookup)
    emit('parts/'+c+'.json',dict(rows=rows,records=records,units=[count(t+'\n') for t in records]))
    print(c,len(records),max(count(t) for t in records),sum(map(len,records)))
if __name__=='__main__':
    for p in sorted(Path('states').glob('*.json')):go(p)
