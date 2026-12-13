"""Export evidence-only casebook, including full witness locations. Gzip traces for every other method live in tables."""
from judge import *
from optional import rows
from memory import tokens
from spans import dates
def run():
    folder=Path('tables/report')
    systems={(r['arm'],r['rank']):r['folder'] for r in readcsv(folder/'systems.csv')}
    selected=[('raw_all','lexpair32'),('raw_all','mini'),('raw_all','ce_lift'),('raw_all','pair96'),('event_all','pair96'),('atom_all','pair96'),('event_density1000','mini_hy'),('B1p_B','mini'),('JG_F','mini'),('B1_F','mini')]
    failures=[];allpos=[];seen=collections.Counter()
    with gzip.open(folder/'evidence.jsonl.gz','wt',compresslevel=4) as f:
        for h in TEST:
            ref=read(BASE/'audit/sets'/f'conv-{h}.json')
            for a,r in selected:
                s=read(f'snap/{h}/{a}.json');x=s['records'];res=rows(systems[a,r],h,a,r)
                for i,kind,cat,first,paths,atoms in cases(s):
                    t=res[i];ix=t[9][:t[6][6]];words=''.join(x[v]+'\n' for v in ix)
                    assert tokens(words)==t[7][6]<=256
                    info=dict(h=h,q=i,kind=kind,category=cat,first=first,arm=a,rank=r,full=t[4][0],b256=t[4][7],frac=t[5][7],nrows=len(ix),spent=t[7][6])
                    allpos.append(info)
                    qa=next(q for q in ref['panel'] if q['qid']==i)
                    props=[dict(id=k,claim=ref['atoms'][k],support=p,conflicts=n) for k,(p,n) in atoms.items()]
                    rec=dict(**info,question=qa['benchmark']['question'],paths=paths,propositions=props,delivery=[dict(row=v,text=x[v]) for v in ix])
                    f.write(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n')
                    if kind!='positive':continue
                    key='conflict' if info['full']=='C' else 'partial' if info['full']=='E' and info['b256']=='M' and info['frac'] else 'miss' if info['full']=='E' and info['b256']=='M' else 'absent' if info['full']=='M' else 'hit'
                    if (a,r) not in [selected[0],selected[4],selected[5],selected[6]]:continue
                    if seen[a,key]:continue
                    if key=='hit' and len(ix)<2:continue
                    if key=='conflict' and not any(n for _,n in atoms.values()):continue
                    seen[a,key]+=1
                    failures.append(f"## {a} · {key} · conversation {h}, question {i}\n\n{rec['question']}\n\nFull {info['full']}. Returned {info['b256']} with {len(ix)} records and {info['spent']} tokens. Route IDs {paths}.")
                    for prop in props:
                        failures.append(f"- {prop['id']}. {prop['claim']}. Support {prop['support']}. Conflicts {prop['conflicts']}.")
                    failures.append('\n'.join(f"> {v}. {x[v]}\n>" for v in ix))
                    extra=sorted(set(itertools.chain(*(g for both in atoms.values() for gs in both for g in gs)))-set(ix))[:8]
                    if extra:failures.append('Relevant records outside the delivered prefix include\n\n'+'\n'.join(f"> {v}. {x[v]}\n>" for v in extra))
    table(folder/'questions.csv',allpos)
    Path('CASES.md').write_text('# Evidence casebook\n\nFirst example encountered per state and type in fixed history and question order. Evidence only. The numbers are zero-based local record positions. Each bracketed group is jointly required, groups are alternatives. The block immediately below the claims shows the complete delivered text in rank order. A hit requires a sufficient route. Partial means some, miss means no credited portion, absent means incomplete even in the store, and conflict marks an incompatible stored premise. E, M and C stand for sufficient, missing and conflicting.\n\n'+'\n\n'.join(failures)+'\n')
    log('rows with exact 256 serialization',len(allpos))
if __name__=='__main__':run()
