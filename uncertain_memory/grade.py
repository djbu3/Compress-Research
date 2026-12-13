from utils8 import *
def parse(d,slot=False):
    # Only an exact, case-insensitive six-column header can be removed.
    lines=[l.strip() for l in d['text'].splitlines() if l.strip() and l.lower().strip()!='source name|relation|target name|month|status|confidence']
    line=lines[0] if len(lines)==1 else '' 
    v=[x.strip().strip('.*@ ').lower() for x in line.split('|')]
    if len(v)!=6:v=['?','unknown','?','unknown','unknown','']
    if slot:v[1]=dict(family='parent',guidance='mentor',team='partner').get(v[1],v[1])
    try:
        c=float(v[5].strip('%'))/100
        if not 0<=c<=1:c=None
    except ValueError:c=None
    return dict(src=v[0].title(),dst=v[2].title(),role=v[1],status=v[4],month=v[3].title() if v[3]!='unknown' else v[3],conf=c,logconf=math.exp(avg(d['logp']) or -100))
def extract():
    allx=read('results/controls.json')
    usage=[]
    for kind in ('direct','event','readback','slots','prose_slots','confirm_old'):
        ds={p.stem:read(p) for p in Path('qwen',kind).glob('*.json')}
        if not ds:continue
        assert len(ds)==dict(direct=264,event=192,readback=192,slots=312,prose_slots=72,confirm_old=48)[kind]
        if kind!='event':allx[kind]={k:parse(d,kind in ('slots','prose_slots')) for k,d in ds.items()}
        for key,g in [('all',list(ds.values())),('natural',[d for k,d in ds.items() if k[0]=='n'])]:
            usage.append(dict(kind=kind,panel=key,requests=len(g),inputs=sum(z['inputs'] for z in g),outputs=sum(z['outputs'] for z in g),trunc=sum(z['finish']=='length' for z in g),wall=sum(z['batch_s']/z['batch_n'] for z in g),output_bytes=avg(len(z['text'].encode()) for z in g)))
    dump('results/predictions.json',allx)
    table('results/usage.csv',usage)
    return allx
def grade(allx):
    review={r['id']:r for r in rows('natural/review.csv')+rows('natural/confirmation_review.csv')}
    g={d['id']:dict(d,group='natural',rel='parent',status='yes',month=None) for d in read('natural/key.json')}
    if 'confirm_old' in allx:
        g.update({d['id']:dict(d,group='confirmation',rel='parent',status='yes',month=None) for d in read('natural/confirm_key.json')})
    g.update({d['id']:d for d in read('controlled_key.json')})
    texts={x['id']:x['text'] for x in read('stimuli.json')+(read('natural/confirm.json') if 'confirm_old' in allx else [])}
    scored=[];stats=[];cal=[];paired=[]
    for i,item in g.items():
        ns=re.findall('@([A-Za-z]+)',texts[i])
        u,v=ns if item['first_child'] else ns[::-1]
        q=review.get(i,{});direct=q.get('support')=='direct'
        for method,res in allx.items():
            if i not in res:continue
            z=res[i];a,b=z['src'],z['dst']
            ok=(a,b)==(u,v)
            known=item['group']!='opaque'
            typed=z['role']==item['rel']
            mo=not item['month'] or item['month']==z['month']
            si=item['status']==z['status']
            scored.append(dict(id=i,method=method,group=item['group'],first=item['first_child'],gold_src=u,gold_dst=v,gold_role=item['rel'],gold_month=item['month'],gold_status=item['status'],direct=direct,review=q.get('child'),**{k:z.get(k) for k in ('src','dst','role','status','month','conf','logconf')},valid=set((a,b))==set((u,v)),direction=ok,type_ok=typed,typed=ok and typed if known else None,time=mo if item['month'] else None,sign=si,complete=ok and typed and si and mo if known else None,abstain=z['role']=='unknown',reverse=(a,b)==(v,u)))
    table('results/language_rows.csv',scored)
    for panel in ('natural','direct58','simple','paraphrase','opaque','glossary','confirmation','direct40'):
        a=[r for r in scored if (r['group']=='natural' and r['direct'] if panel=='direct58' else r['group']=='confirmation' and r['direct'] if panel=='direct40' else r['group']==panel)]
        ref={d['id']:d for d in a if d['method']==('confirm_old' if panel in ('confirmation','direct40') else 'direct')}
        for (method,),b in group(a,'method').items():
            stats.append(dict(panel=panel,method=method,n=len(b),**means(b,'valid direction type_ok typed time sign complete abstain reverse'),**{'dir_first'+str(j):avg(r['direction'] for r in b if r['first']==j) for j in [0,1]}))
            for metric in ['direction','complete']:
                ids=[r for r in b if r[metric]!=None]
                if not ids:continue
                paired.append(dict(panel=panel,method='confirm_old' if panel in ('confirmation','direct40') else 'direct',ref=method,metric=metric,**interval([ref[r['id']][metric]-r[metric] for r in ids])))
            for c in ['conf','logconf']:
                b1=[r for r in b if r[c]!=None and r['typed']!=None]
                if b1:cal.append(dict(panel=panel,method=method,proxy=c,**reliability([r[c] for r in b1],[r['typed'] for r in b1])))
    table('results/language.csv',stats);table('results/language_paired.csv',paired);table('results/calibration.csv',cal)
    for a in stats:
        if a['method']!='cue' or a['panel'] in ('natural','direct58'):print(a['panel'],a['method'],*[round(100*a[k],2) if a[k]!=None else '-' for k in 'valid direction type_ok time sign complete'.split()])
    print('review-label disagreement',[i for i,r in review.items() if r['child']!='?' and (r['child']=='Nora')!=g[i]['first_child']])
if __name__=='__main__':grade(extract())
