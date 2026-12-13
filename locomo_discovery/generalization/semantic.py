"""Small, method-masked, premise-level diagnostic. Run after main retrieval."""
import csv
import json
import re
import sys
from collections import Counter
from projection import ROOT, SOURCE, SOURCE_SHA, sha, read_case, spans, verify, writejson
from retriever import CONTROLS, records
from score import table

folder=ROOT/'audit'
runs=ROOT/'runs'/'test'


def panel():
    items={}
    for line in (ROOT/'offline'/'facts.txt').read_text().splitlines():
        case,raw=line.split(' ',1)
        if raw.startswith('X '): continue
        atoms=re.sub(r'(^| \|\|? )\d+\.\d+(?:[/,]\d+\.\d+)* ',r'\1',raw)
        assert not re.search(r'\d+\.\d+',atoms)
        items[int(case)]=atoms.replace(' || ',' OR ').replace(' | ',' AND ')
    assert len(items)==19
    return items


def generate():
    verify(SOURCE,SOURCE_SHA)
    data=panel()
    lookup={s['case']:s for s in spans('test')}
    answers={}
    order={}
    with SOURCE.open('rb') as stream,(runs/'traces.jsonl').open() as traces:
        for r in map(json.loads,traces):
            case=r['case']
            if case not in data or r['policy']!='turn': continue
            history,_=read_case(stream,lookup[case])
            rows=list(records(history,'turn',None))
            assert set(r['methods'])==set(CONTROLS)
            for m,result in r['methods'].items():
                n,cost=result['points']['t256']
                assert cost<=256
                payload=''.join(rows[i].text for i in result['ranked'][:n])
                assert sha(payload)==result['t256_sha']
                key=sha(f'17|masked|{case}|'+payload)
                answers.setdefault(key,[]).append([case,m])
                order[key]='Goal  '+data[case]+'\nPassages\n'+(payload or '[empty]\n')
    assert sum(map(len,answers.values()))==len(data)*len(CONTROLS)
    packet=''.join(f'[{i}] {order[k]}\n' for i,k in enumerate(sorted(order),1))
    folder.mkdir(exist_ok=True)
    labels=folder/'labels.txt'
    if labels.exists() and (folder/'packet.txt').exists():
        assert (folder/'packet.txt').read_bytes()==packet.encode()
    (folder/'packet.txt').write_text(packet)
    writejson(folder/'key.json',{i:answers[k] for i,k in enumerate(sorted(order),1)})
    print('Distinct packets',len(order),'packet SHA256',sha(packet))


def read(start,end):
    packet=(folder/'packet.txt').read_text()
    for part in re.split(r'(?m)(?=^\[\d+\] Goal  )',packet):
        if part and start<=int(part.split(']')[0][1:])<=end:
            print(part,end='')


def score():
    labels={}
    for row in (folder/'labels.txt').read_text().splitlines():
        i,decision,reason=row.split(' ',2)
        assert i not in labels and decision in ('E','M','C') and reason
        labels[i]=(decision,reason)
    key=json.loads((folder/'key.json').read_text())
    assert set(key)==set(labels)
    stats={m:Counter() for m in CONTROLS}
    rows=[]
    with (runs/'per_query.csv').open() as f:
        proxy={(int(r['case']),r['method']):r for r in csv.DictReader(f)
                if r['budget']=='t256' and r['policy']=='turn'}
    for i in sorted(key,key=int):
        decision,reason=labels[i]
        for case,m in key[i]:
            row=proxy[case,m]
            covered=int(row['all'])
            marked=int(row['marked_all'])
            ok=decision=='E'
            stats[m][decision]+=1
            stats[m]['session']+=covered
            stats[m]['marked']+=marked
            stats[m]['session_false_pos']+=covered and not ok
            stats[m]['session_false_neg']+=ok and not covered
            stats[m]['marked_false_pos']+=marked and not ok
            stats[m]['marked_false_neg']+=ok and not marked
            rows.append(dict(case=case,method=m,packet=i,decision=decision,session=covered,marked=marked,
                             tokens=row['tokens'],reason=reason))
    assert len(set((r['case'],r['method']) for r in rows))==len(panel())*len(CONTROLS)
    table(folder/'results.csv',rows)
    fields='E C M session marked session_false_pos session_false_neg marked_false_pos marked_false_neg'.split()
    agg=[dict(method=m,n=len(panel()),**{k:stats[m][k] for k in fields}) for m in CONTROLS]
    table(folder/'counts.csv',agg)
    print((folder/'counts.csv').read_text())


if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='generate':generate()
    elif cmd=='read':read(*map(int,sys.argv[2:]))
    elif cmd=='score':score()
    else:raise ValueError(cmd)
