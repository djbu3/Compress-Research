"""Read-only replay of frozen trace metrics. No model or deployed scoring functions."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from itertools import chain
from statistics import fmean
from time import perf_counter
import gzip,json,zlib
from tokenizers import Tokenizer
from cases import getworld,literal

tok=Tokenizer.from_file(str(next(Path('..').glob('Five_Second*/five_second_memory/assets/tokenizer.json'))))
COPY={'near','ptrMask','ptrKeyRule','ptrCopy','ptrRandom'}
cnt=Counter()
@lru_cache(10000)
def cost(x):
    return len(tok.encode(x,add_special_tokens=False).ids)
def fr(f):
    a,r,b,t,s=f
    key=('mentor','partner','parent')[r] if type(r)==int else r
    return ('January','April')[t]+' @'+a+' '+key+' @'+b+' '+('confirmed','possible','denied')[s]+'.\n'
def size(text):
    return len(zlib.compress(text.encode(),6)),cost(text)
def load(path):return json.loads(gzip.decompress(path.read_bytes()))
def line(g):return ''.join(' '.join(map(str,f))+'\n' for f in g)
def decode(text):
    fs=[]
    for row in text.splitlines():
        a,r,b,t,s=row.split()
        fs.append((a,int(r) if r.isdecimal() else r,b,int(t),int(s)))
    return fs
def traverse(records,q):
    a,rels,t,sign=q
    path=[]
    for i,r in enumerate(rels):
        status=0 if i+1<len(rels) else sign
        pick=None
        for f in records:
            if f[0]==a and f[1]==r and f[4]==status and f[3]<=t and (pick is None or f[3]>pick[3]):
                pick=f
        if pick is None:return ()
        path.append(pick)
        a=pick[2]
    return tuple(path)
def check(row,world,israw):
    obs,truth,queries=world
    labels=list(chain.from_iterable(truth));known=set(labels)
    stat=row['scores']
    assert len(known)==80 and len(labels)==90 and len(obs)==6 and len(queries)==len(row['items'])==42
    if israw:
        docs=[('January','April')[t]+' '+x+'\n' for t,lines in obs for x in lines]
        packed=''.join(docs)
        records=labels
        assert len(row['positions'])==42
    else:
        written=list(map(tuple,row['written']))
        seen={};gold=set();offset=0;steps=[]
        for (t,text),facts in zip(obs,truth,strict=True):
            delta=written[offset:offset+len(facts)]
            assert len(text)==len(delta) and all(f[3]==t for f in delta)
            gold.update(facts);seen.update(dict.fromkeys(delta))
            steps.append([len(gold),len(gold.intersection(seen)),len(set(seen)-gold),*size(line(seen))])
            offset+=len(facts)
        assert steps==row['steps'] and offset==len(written)
        packed=row['state'];records=decode(packed)
        assert packed==line(seen) and records==list(seen)
        assert stat['extract']==fmean(f==g for f,g in zip(written,labels))
        assert stat['prec']==len(known&set(records))/len(records)
        assert stat['retention']==fmean(v/u for u,v,*_ in steps)
        docs=list(map(fr,labels));cnt['updates']+=len(steps)
        cnt['structured']+=1
    assert (stat['bytes'],stat['tokens'])==size(packed)
    pool=set(records)
    assert stat['recall']==len(known&pool)/len(known)
    minimum={}
    for g,txt in zip(labels,docs,strict=True):minimum[g]=min(cost(txt),minimum.get(g,10**8))
    charge=lambda edges:sum(map(minimum.__getitem__,set(edges)))
    measures=[]
    for j,(item,query) in enumerate(zip(row['items'],queries,strict=True)):
        _,a,rels,t,s,target,cat=query
        assert traverse(labels,(a,rels,t,s))==target
        assert tuple(map(tuple,item['expected']))==target
        if israw:
            order=row['positions'][j]
            assert sorted(order)==list(range(90))
            output=tuple(labels[p] for p in order)
            text=[docs[p] for p in order]
        else:
            q=item['parsed']
            output=traverse(records,q)
            assert item['program']==(q==[a,list(rels),t,s])
            assert item['gold_graph']==(traverse(labels,q)==target)
            assert item['gold_query']==(traverse(records,(a,rels,t,s))==target)
            text=list(map(fr,output))
            cnt['over3']+=len(output)>3
            cnt['untyped_mismatch']+=item['untyped']!=([f[:1]+f[2:] for f in output]==[f[:1]+f[2:] for f in target])
        assert tuple(map(tuple,item['got']))==output[:3]
        left=set(target);need=10**7
        for k,f in enumerate(output,1):
            left.discard(f)
            if not left:
                need=sum(map(cost,text[:k]))
                cnt['prefixes']+=1
                # Retokenize entire delivered prefix, not just each record.
                assert need==cost(''.join(text[:k]))
                break
        assert need==item['need']
        exact=(output[:len(target)] if israw else output)==target
        d=dict(full=set(target)<=pool,exact=exact,ordered=output[:len(target)]==target,
               match=output[:1]==target[:1],b48=need<=48,b80=need<=80,b128=need<=128)
        assert (j,len(target),cat)==(item['i'],item['hop'],item['cat'])
        if j<20:
            other=queries[j^1][5]
            lo=max(charge(target),charge(other));u=charge(target+other)
            assert lo<u
            d.update(tight=need<u,union=u,lo=lo)
            cnt['tight']+=1
        for name,v in d.items():assert item[name]==v,(j,name,v,item[name])
        measures.append(d)
        cnt['questions']+=1
    for k in measures[0]:
        assert stat['low' if k=='lo' else k]==fmean(v[k] for v in measures if k in v)
    assert stat['pair']==fmean(measures[j]['exact'] and measures[j+1]['exact'] for j in range(0,20,2))
    cnt['histories']+=1
def checkrename():
    for seed in [17,53]:
        for lr in [.012,.006]:
            for m in ['ptrMask','ptrClosedMask']:
                def view(c):return load(Path(f'results/final-test/{m}_{seed}_{lr}_{c}.gz'))['rows']
                for old,new in zip(view('newlex'),view('renamed'),strict=True):
                    def sub(x):return x.replace('coach','zuron').replace('teammate','velki')
                    assert sub(old['state'])==new['state']
                    for u,v in zip(old['items'],new['items'],strict=True):
                        for name in ['got','expected','parsed','full','exact','gold_graph','gold_query']:
                            assert sub(json.dumps(u[name]))==json.dumps(v[name])
                        cnt['renamed']+=1
                if seed==17 and lr==.012:
                    for base,alias in zip(view('renamed'),view('aliases'),strict=True):
                        assert base['state']==alias['state']
                        for u,v in zip(base['items'],alias['items'],strict=True):
                            assert u['expected']==v['expected'] and u['full']==v['full']
                            assert json.dumps(u['parsed']).replace('zuron','tavik').replace('velki','norix')==json.dumps(v['parsed'])
                            cnt['alias']+=1
def main():
    assert __debug__,'requires assertions'
    start=perf_counter()
    checkrename()
    for raw in [False,True]:
        for f in sorted(Path('results','raw_final' if raw else 'final-test').glob('*.gz')):
            z=load(f)
            rows=list(z['rows'].values()) if raw else z['rows']
            for i,r in enumerate(rows):
                n,w,keys=getworld(z['case'],z['seed']-9000 if raw else i)
                assert n==(z['seed'] if raw else r['seed'])
                if r['key'] in COPY:w=literal(w,keys)
                check(r,w,raw)
            cnt['files']+=1
    assert (cnt['files'],cnt['histories'],cnt['questions'])==(120,936,39312)
    print('PASS',dict(cnt),'elapsed_s',round(perf_counter()-start,3))
if __name__=='__main__':main()
