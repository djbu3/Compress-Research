"""Find fresh Taskmaster-1 dialogues likely to have multiple versions."""
from collections import defaultdict
import json,csv,re,os,pathlib,hashlib,sys
HERE=pathlib.Path(__file__).resolve().parent
CACHE=pathlib.Path(os.getenv('TM1_CACHE','~/.cache/future9')).expanduser()
excluded={x['conversation_id'] for x in csv.DictReader(open(HERE/'old.csv'))}
skip=re.compile(r"\d{4,}|\d+[ -]+\d+[- ]\d+|phone|number is|my name|credit card|@|debit|"
                  r"\bunder (the name|my)|\b\d{2,}[ -]+(\w+ ){1,4}(road|rd|st|street|drive|ave|blvd|lane)",re.I)
change=re.compile(r"change|instead|switch|actually|make that|sorry, i|make it|can we do|turns out",re.I)
extra=re.compile(r"never ?mind|not available|unavailable|out of|change|instead|switch|actually|wait|not have|don't have|sorry|rather",re.I)
def source(s):
    p=CACHE/(s+'-dialogs.json')
    hashes={name:digest for digest,name in (line.split() for line in (HERE/'tm1.sha256').read_text().splitlines())}
    content=p.read_bytes()
    assert hashlib.sha256(content).hexdigest()==hashes[p.name]
    return json.loads(content)
def screen(s):
    groups=defaultdict(list)
    for i,row in enumerate(source(s)):
        if s=='self' and i%2==0:continue
        if row['conversation_id'] in excluded:continue
        T=row['utterances']
        for j in range(8,min(len(T),33)):
            t=T[j]['text']
            if T[j]['speaker']!='USER' or not change.search(t):continue
            V=' '.join(u['text'] for u in T[:j+1])
            if len(V.split())>350 or skip.search(V):continue
            score=j + 6*min(4,len(extra.findall(V))) + 9*bool(re.search('change|instead|switch',t,re.I))
            groups[row['instruction_id'].split('-')[0]].append((score,i,j,t))
    return groups
if __name__=='__main__':
    selected={(r['file'][:-13],int(r['row0']),int(r['incoming_index0'])) for r in csv.DictReader(open(HERE/'provenance.csv'))}
    verified=set()
    for s in ['woz','self']:
        for topic,rs in sorted(screen(s).items()):
            matches=[]
            for rank,(_,i,j,t) in enumerate(sorted(rs,reverse=True)[:28],1):
                if (s,i,j) in selected:
                    matches.append((rank,i,j))
                    verified.add((s,i,j))
                if '--text' in sys.argv:print(i,j,t)
            print(s,topic,len(rs),matches)
    assert len(verified)==24 and verified==selected,selected-verified
