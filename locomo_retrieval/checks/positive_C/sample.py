"""Reproduce positive sample, inspect source context and attach manual annotations."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import sys, re, csv, json, shlex
here=Path(__file__).resolve().parent
root=here.parents[1]
with (here/'commands.txt').open('a') as f:
    print('python3',shlex.join(sys.argv),file=f)
def sample(n):
    conv=f'conv-{n}'
    qa=json.loads((root/'audit'/'benchmark'/(conv+'.json')).read_text())
    raw=json.loads((root/'audit'/'source'/(conv+'.json')).read_text())
    source={t['dia_id'][1:]:(s['date'].split(' on ')[-1],t['speaker'],t['text']) for s in raw for t in s['turns']}
    refs={}
    for line in (root/'refs'/(conv+'.txt')).read_text().splitlines():
        qid,claim=line.split(' ',1)
        assert int(qid) not in refs
        refs[int(qid)]=claim
    assert set(refs)==set(range(len(qa)))
    positive=[]
    for i,v in refs.items():
        if v.startswith(('N ','X ')): continue
        assert qa[i]['category'] in {1,2,3,4}
        h=sha256(f'17|positive|{conv}|{i}'.encode()).hexdigest()
        positive.append((h,i))
    print(conv,len(positive),'eligible')
    chosen=[]
    for rank,(h,i) in enumerate(sorted(positive)[:10],1):
        q=qa[i]
        groups=[s.split(' | ') for s in refs[i].split(' || ')]
        chosen.append(dict(conversation=conv,rank=rank,qid=i,sha256=h,category=q['category'],question=q['question'],answer=q['answer'],benchmark_evidence=','.join(q['evidence']),reference=refs[i],paths=len(groups)))
    return chosen,source
if sys.argv[1]=='build':
    rows=[]
    for n in [47,48,49]:
        selected,source=sample(n)
        labels={}
        for line in (here/f'{n}.txt').read_text().splitlines():
            i,support,sufficiency,spans,reason=line.split(' ',4)
            assert int(i) not in labels
            assert support in {'Y','B','N'} and sufficiency in {'Y','B','N'}
            assert set(spans.split(','))<=set(source)
            labels[int(i)]=dict(source_support=support,answer_sufficiency=sufficiency,review_turns=spans,reason=reason)
        assert set(labels)==set(row['qid'] for row in selected)
        for row in selected:
            row.update(labels[row['qid']])
            rows.append(row)
    with (here/'decisions.tsv').open('w') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
    print('Totals',len(rows),sum(r['paths'] for r in rows),'paths',Counter((r['source_support'],r['answer_sufficiency']) for r in rows))
    print('By category',Counter(r['category'] for r in rows))
    for r in rows:
        if (r['source_support'],r['answer_sufficiency'])!=('Y','Y'):
            print(r['conversation'],r['qid'],r['source_support'],r['answer_sufficiency'],r['reason'])
    raise SystemExit
for n in ([47,48,49] if sys.argv[1]=='all' else [int(sys.argv[1])]):
    rows,source=sample(n)
    mode=sys.argv[2] if len(sys.argv)>2 else '0'
    prev=None
    def show(ref):
        global prev
        dt,who,txt=source[ref]
        if dt!=prev: print('#',dt)
        prev=dt
        print(ref,who,txt)
    if mode.startswith('!'):
        for ref,(_,_,txt) in source.items():
            if re.search(mode[1:],txt,re.I): show(ref)
    elif mode.startswith('@'):
        for ref in source:
            if ref.split(':')[0] in mode[1:].split(','): show(ref)
    else:
        for row in rows:
            if len(sys.argv)>3 and str(row['qid']) not in sys.argv[3:]: continue
            print('Q',row['qid'],'c'+str(row['category']),row['question'],'=>',row['answer'],'[',row['benchmark_evidence'],']')
            print('R',row['reference'])
            if mode=='-': continue
            refs=set(re.findall(r'\b\d+:\d+\b',row['reference']))
            refs.update(x[1:] for x in row['benchmark_evidence'].split(',') if x.startswith('D'))
            for ref in refs:
                if ref not in source: print('missing',ref)
            wanted=set()
            for ref in refs:
                if ref not in source:continue
                s,j=ref.split(':')
                for k in range(int(j)-int(mode),int(j)+int(mode)+1):
                    wanted.add(s+':'+str(k))
            for ref in source:
                if ref in wanted: show(ref)
