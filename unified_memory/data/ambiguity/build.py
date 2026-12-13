"""Regenerate human prefixes from a hash-pinned source and check authored probes."""
import csv, io, hashlib, json, os
from pathlib import Path
P=Path(__file__).resolve().parent
FILE='self-dialogs.json'
SHA='1e590ed0ccee279e40c2fb9e083d3b9417477c6bfe35ce5b2277167698dd858d'
# Zero-based row, starting turn, ending turn (excluded).
PANEL=[(3898,0,22),(3028,0,22),(3036,0,18),(4428,3,16),
       (106,0,18),(5592,0,12),(2336,0,18),(4174,0,16),
       (3942,0,16),(4228,3,18),(1296,0,18),(6050,0,14),
       (5250,0,18),(7266,0,16),(3104,0,14),(1584,0,18)]
NINE={639,5527,3370,6512,6170,6887,987,607,1458,3083,4746,3997}
def fixed(n,data):
    p=P/n
    if p.exists():assert data.encode()==p.read_bytes(),n
    else:p.write_bytes(data.encode())
def main():
    b=(Path(os.getenv('TM1_CACHE','~/.cache/future9')).expanduser()/FILE).read_bytes()
    assert hashlib.sha256(b).hexdigest()==SHA
    d=json.loads(b)
    histories=[]
    provenance=io.StringIO()
    out=csv.writer(provenance,lineterminator='\n')
    out.writerow(['id','file','row0','conversation_id','instruction_id','start0','stop0_exclusive'])
    for n,(i,s,e) in enumerate(PANEL,1):
        assert not i%2 and i not in NINE
        h=d[i]
        a='a%02d'%n
        t=[x['speaker'].title()+': '+x['text'] for x in h['utterances'][s:e]]
        assert len(t)==e-s
        out.writerow([a,FILE,i,h['conversation_id'],h['instruction_id'],s,e])
        histories.append({'id':a,'turns':t})
    assert len(set(d[i]['conversation_id'] for i,s,e in PANEL))==len(histories)==16
    fixed('histories.json',json.dumps(histories,ensure_ascii=False,indent=2)+'\n')
    fixed('provenance.csv',provenance.getvalue())
    print(len(histories),'clips',sum(len(h['turns']) for h in histories),'turns')
    test=P/'test.json'
    if test.exists():
        q=json.loads(test.read_text()); assert len(q)==32
        for a,b,h in zip(q[::2],q[1::2],histories,strict=True):
            assert a['history']==b['history']==h['id']
            assert a['kind']=='ambiguous' and b['kind']=='resolved'
            assert a['clarify'] and not b['clarify']
            for k in ('target','new','other','paths'):assert a[k]==b[k]
            for k in ('target','other'):assert a[k].casefold() in ' '.join(h['turns']).casefold(),(a['id'],k)
            for path in b['paths']:
                assert all(0<=i<len(h['turns']) for i in path)
                aliases={'a08':['med'],'a10':['ice green tropical tea']}
                matches=[b['target']]+aliases.get(h['id'],[])
                assert any(u.casefold() in ' '.join(h['turns'][i] for i in path).casefold() for u in matches), (b['id'],path)
                assert not any(set(x)<set(path) for x in b['paths'])
            for z in (a,b):
                assert z['target'].casefold() not in (z['turn']+z['clarify']).casefold(),z['id']
                assert z['new'].casefold() in z['turn'].casefold()
        print('32 probes checked')
if __name__=='__main__':main()
