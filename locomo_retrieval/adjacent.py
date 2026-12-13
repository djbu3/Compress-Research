"""Check independent readings of two neighboring states per primary history against the automatic verifier."""
from metrics import *
def run(mode):
    detail=[];paired=[];states=[]
    for c in MAIN:
        key=read('mid/keys/'+c+'.json');folder=Path('mid',c)
        refs=read('audit/sets/'+c+'.json');part=read('parts/'+c+'.json')
        assert refs['ref_sha256']==key['ref_hash']
        assert (folder/'facts.txt').read_text().splitlines()==[f"{j} {refs['atoms'][a]}" for j,a in enumerate(key['atoms'],1)]
        manual=read(folder/'manual.json')
        assert set(key['arms'])==set(manual)
        old={}
        ranked=read('rank/'+c+'/manifest.json')['states']
        if mode=='both':auto={r['key']:{q['q']:q for q in r['results']} for r in rows(c,'auto') if r['key'] in key['arms'].values()}
        for tag,name in sorted(key['arms'].items()):
            mem=next(r for r in part['rows'] if r['key']==name)
            s=mem['session'];arm=mem['arm'];assert s==key['k']+int(tag[1])-2
            assert (folder/(tag+'.txt')).read_text().splitlines()==[f"{i} {part['records'][n]}" for i,n in enumerate(mem['ids'],1)]
            item=next(r for r in ranked if r['key']==name);assert item['digest']==mem['digest']
            z=np.load('rank/'+c+'/'+str(item['index'])+'.npz')
            order,stops,kcost,bspent=[z[f] for f in ('order','stops','kcost','spend')]
            ev={key['atoms'][int(i)-1]:(v['yes'],v['conflict']) for i,v in manual[tag].items()}
            current=[]
            for i in key['qids']:
                q=refs['panel'][i]
                if q['first']>s:continue
                assert set(itertools.chain.from_iterable(clauses(q,s)))<=set(key['atoms'])
                r=score_at(q,clauses(q,s),ev,order[i],stops[i],kcost[i],bspent[i])
                current.append(r)
                for j,m in enumerate(METRICS):
                    row=dict(conv=c,arm=arm,key=name,session=s,step=tag[1],qid=i,cut=m,first=q['first'],review=r['status'][j])
                    if mode=='both':row['auto']=auto[name][i]['status'][j]
                    detail.append(row)
                    ky=(arm,i,m)
                    if tag[1]=='1':old[ky]=row
                    else:
                        t=dict(conv=c,arm=arm,session=s,qid=i,cut=m,new=int(q['first']==s))
                        assert (ky not in old)==bool(t['new'])
                        for src in ['review','auto'] if mode=='both' else ['review']:
                            t[src+'_prev']=old[ky][src] if ky in old else '-'
                            t[src+'_now']=row[src]
                        paired.append(t)
            states.append(dict(conv=c,key=name,digest=mem['digest'],evidence=ev,results=current))
    with gzip.open('scores/adjacent.jsonl.gz','wt') as f:
        for s in states:f.write(json.dumps(s,separators=(',',':'))+'\n')
    table('tables/adjacent.csv',paired);table('tables/adjacent_labels.csv',detail)
    summary=[]
    for by,g in grouped(paired,['arm','cut']):
        for method in ['review','auto'] if mode=='both' else ['review']:
            prior=[r for r in g if r[method+'_prev']=='E']
            new=[r for r in g if r['new']]
            prev_abs=[r for r in g if r[method+'_prev'] in ('C','M')]
            def count(x):return sum(r[method+'_now']=='E' for r in x)
            summary.append(dict(**by,method=method,prior=len(prior),kept=count(prior),lost=len(prior)-count(prior),new=len(new),
                acquired=count(new),absent=len(prev_abs),late=count(prev_abs),adjacent_n=len(g)-len(new)))
    table('tables/adjacent_summary.csv',summary)
    for r in summary:
        if r['cut']=='full':print(r)
    if mode=='both':
        agreement=[]
        for by,g in grouped(paired,['cut']):
            v=[r for r in g if not r['new']]
            def change(r,m):
                return (r[m+'_prev']=='E',r[m+'_now']=='E')
            for state in ['11','10','01','00','new']:
                a=[r for r in g if r['new']] if state=='new' else v
                def match(r,m):return (r['new'] and r[m+'_now']=='E') if state=='new' else change(r,m)==tuple(bool(int(x)) for x in state)
                rel=[r for r in a if match(r,'review')];obs=[r for r in a if match(r,'auto')]
                hit=sum(match(r,'auto') for r in rel)
                agreement.append(dict(**by,state=state,n=len(a),review=len(rel),auto=len(obs),both=hit,precision=pc(hit,len(obs)),recall=pc(hit,len(rel))))
        table('tables/adjacent_agreement.csv',agreement)
if __name__=='__main__':run(sys.argv[1])
