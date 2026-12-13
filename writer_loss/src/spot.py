from views import *
def build(kind):
    cards=[];meta=[]
    for h in TEST:
        d=read(BASE/f'audit/sets/conv-{h}.json')
        k=dict(early='E3-50',late='E5-50',atomrepair='E2A-50',primary='E5-50')[kind]
        mode='pair' if kind=='primary' else 'dense'
        y=gzread(f'out/{mode}/{h}/{k}.gz')[1:];x=records(h,k)
        z={r[0]:r[4][7] for r in gzread(f'out/{mode}/{h}/E0.gz')[1:]}
        q={t['qid']:t for t in d['panel']}
        group0=[r for r in y if r[1]=='positive']
        order=sorted(group0,key=lambda r:sha('addenda-audit53/'+str(h)+'/'+str(r[0])))
        changed=[t for t in order if (z[t[0]]=='E')!=(t[4][7]=='E')]
        chosen=[(t,'sample') for t in order[:4]]+[(t,'change') for t in changed if t not in order[:4]][:3]
        for t,kt in chosen:
            record=q[t[0]]
            prem=' OR '.join(' AND '.join(d['atoms'][i] for i in b['atoms']) for b in record['paths'])
            ids=t[-1][:t[6][6]]
            show='\n'.join(x[j] for j in sorted(ids))
            cards.append((sha('blind/'+kind+h+'/'+str(t[0])),prem,show,dict(h=h,q=t[0],method=k,subset=kt,verdict=t[4][7],e0=z[t[0]])))
    cards.sort()
    src=''.join(f'\n#{i+1} NEED {p}\n{s}\n' for i,(_,p,s,m) in enumerate(cards))
    return src,[t[-1] for t in cards]
if __name__=='__main__':
    for k in sys.argv[1:]:
        s,m=build(k);p=Path(f'audit/{k}.txt');z=p.with_suffix('.labels')
        if z.exists():
            assert p.read_text()==s
            lab=''.join(z.read_text().split());assert len(lab)==len(m) and set(lab)<=set('MEC')
            table(f'audit/{k}_scores.csv',[dict(**v,second=w,agree=int((w=='E')==(v['verdict']=='E'))) for v,w in zip(m,lab)])
        else:p.write_text(s)
        print(k,len(m))
