"""QA-free prespecified source panel and assembler. No dependency on model outputs."""
import re,sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'ledger'
def load():
    paths=sorted((ROOT/'inputs').glob('conv-*.json'))
    assert len(paths)==10
    return {p.stem:json.loads(p.read_text()) for p in paths}
def frame(sessions):
    for h in range(3):
        third=sessions[len(sessions)*h//3:len(sessions)*(h+1)//3]
        for session in (third[(len(third)-1)//2],third[-1]):
            yield h,session
def rx(words):return re.compile(r"\b(?:"+words+r")\b",re.I)
personal=rx('I|we|my|our|me|us|mine|ours')
temporal=rx('today|yesterday|tomorrow|last|next|ago|since|days?|weeks?|months?|years?|weekends?|recently|morning|tonight|afternoon|sunday|monday|tuesday|wednesday|thursday|friday|saturday')
modality=rx("plan(?:s|ning|ned)?|hop(?:e|ed|ing)|want(?:ed)?|might|will|gonna|going to|wish|like to|would|could|looking forward|can't wait|intends?|decided|thinking of|thinking about|aiming")
def order(conv,s):
    turns=sorted(s['turns'],key=lambda t:hashlib.sha256(f"17|{conv}|{t['dia_id']}".encode()).digest())
    def rank(t,pattern):
        text=t['text']
        return (0 if (personal.search(text) and pattern.search(text)) else (1 if personal.search(text) else 2))
    return [sorted(turns,key=lambda t:rank(t,pat)) for pat in (temporal,modality,personal)]
def show(conv,sessions):
    print(conv)
    for h,s in frame(sessions):
        print('===',s['session'],s['date'])
        group=order(conv,s)
        for r in group:print([t['dia_id'].split(':')[1] for t in r[:7]])
        wanted={t['dia_id'] for r in group for t in r[:5]}
        for t in s['turns']:
            if t['dia_id'] in wanted:print(t['dia_id'].split(':')[1],t['speaker'],t['text'])
if __name__=='__main__':
    data=load()
    if sys.argv[1:2]==['show']:
        for name in sys.argv[2:]: show('conv-'+name,data['conv-'+name])
    else:
        print({c:[s['session'] for h,s in frame(seq)] for c,seq in data.items()})
