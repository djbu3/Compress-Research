"""Mask previously fixed premises against the new shortlist deliveries."""
import csv,json,sys
from collections import Counter
from semantic import panel
from projection import sha,writejson
from ce_apply import outdir
from ce_policies import AUDIT,base
from score import table
import semantic

folder=base/'audit'
semantic.folder=folder


def generate():
    facts=panel()
    deliveries={}
    key={}
    with (base/'candidates.jsonl').open() as src,(outdir/'traces.jsonl').open() as traces:
        for d,r in zip(map(json.loads,src),map(json.loads,traces),strict=True):
            i=r['case']
            assert i==d['case']
            if i not in facts:continue
            for m in AUDIT:
                cell=r['methods'][m]
                n,cost=cell['points']['t256']
                assert cost<=256
                payload=''.join(d['cells'][str(k)][0] for k in cell['ranked'][:n])
                assert sha(payload)==cell['t256_sha']
                code=sha(f'17|ce-masked|{i}|'+payload)
                deliveries[code]='Goal  '+facts[i]+'\nPassages\n'+(payload or '[empty]\n')
                key.setdefault(code,[]).append([i,m])
    assert sum(map(len,key.values()))==len(AUDIT)*len(facts)
    packet=''.join(f'[{j}] {deliveries[k]}\n' for j,k in enumerate(sorted(key),1))
    folder.mkdir(exist_ok=True)
    if (folder/'labels.txt').exists() and (folder/'packet.txt').exists():
        assert (folder/'packet.txt').read_bytes()==packet.encode()
    (folder/'packet.txt').write_text(packet)
    writejson(folder/'key.json',{j:key[k] for j,k in enumerate(sorted(key),1)})
    print('packets',len(key),'SHA256',sha(packet))


def score():
    labels={}
    for line in (folder/'labels.txt').read_text().splitlines():
        k,d,reason=line.split(' ',2)
        assert k not in labels and d in ('E','M','C') and reason
        labels[k]=(d,reason)
    key=json.loads((folder/'key.json').read_text())
    assert set(labels)==set(key)
    data=[]
    stats={m:Counter() for m in AUDIT}
    with (outdir/'per_query.csv').open() as fp:
        proxy={(int(r['case']),r['method']):r for r in csv.DictReader(fp) if r['budget']=='t256'}
    for k in sorted(key,key=int):
        dec,reason=labels[k]
        for i,m in key[k]:
            r=proxy[i,m]
            s=int(r['all'])
            z=int(r['marked_all'])
            ok=dec=='E'
            data.append(dict(case=i,method=m,packet=k,decision=dec,session=s,marked=z,tokens=r['tokens'],reason=reason))
            c=stats[m]
            c[dec]+=1
            c['session']+=s
            c['marked']+=z
            c['session_fp']+=s and not ok
            c['session_fn']+=ok and not s
            c['marked_fp']+=z and not ok
            c['marked_fn']+=ok and not z
    assert len(set((x['case'],x['method']) for x in data))==len(AUDIT)*len(panel())
    fields='E C M session marked session_fp session_fn marked_fp marked_fn'.split()
    table(folder/'results.csv',data)
    table(folder/'counts.csv',[dict(method=m,n=len(panel()),**{k:stats[m][k] for k in fields}) for m in AUDIT])
    print((folder/'counts.csv').read_text())


if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='generate':generate()
    elif cmd=='read':semantic.read(*map(int,sys.argv[2:]))
    elif cmd=='score':score()
    else:raise ValueError(cmd)
