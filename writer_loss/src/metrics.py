"""Diagnostic scores. No checks feed the training routine."""
from views import *
from learn import *
def quality(rows):
    y=np.array([int(t['y']) for t in rows]);p=np.array([float(t['p']) for t in rows])
    neg=np.sort(p[y==0]);pos=p[y==1]
    auc=(np.searchsorted(neg,pos,side='left').mean()+np.searchsorted(neg,pos,side='right').mean())/(2*len(neg)) if len(neg) and len(pos) else -1
    return dict(n=len(y),observed=y.mean(),mean=p.mean(),brier=np.mean((p-y)**2),auc=auc,logloss=-np.mean(y*np.log(np.clip(p,1e-8,1))+(1-y)*np.log(np.clip(1-p,1e-8,1))))
from blind_labels import readlab
def audit(when):
    stats=[]
    for channel in ['raw','atom']:
        if channel=='atom' and when!='all':continue
        packet=read('audit/'+channel+'.json');choices=readlab(channel)
        prs=[];lab=labels('real',channel)
        for item,grade in zip(packet,choices,strict=True):
            a=lab[item['id'],item['i']]
            prs.append(dict(uid=item['id'],i=item['i'],reader=grade,verifier=a['y'],p=a['p'][0],y=int(grade=='M')))
        table('audit/'+channel+'_scores.csv',prs)
        stats.append(dict(channel=channel,**quality(prs),tp=sum(r['reader']==r['verifier']=='M' for r in prs),fp=sum(r['reader']!='M' and r['verifier']=='M' for r in prs),fn=sum(r['reader']=='M' and r['verifier']!='M' for r in prs),tn=sum(r['reader']!='M' and r['verifier']!='M' for r in prs),exact=sum(r['reader']==r['verifier'] for r in prs)))
    table('tables/verifier_audit.csv',stats)
def scores(mode):
    out=[];more=[];cases=[]
    for source,t in [('test','raw'),('test','atom'),('transfer','raw')]:
        if source=='transfer' and mode!='all' or t=='atom' and mode!='all':continue
        g=train_rows(source,t)
        if source=='test':
            a=read('audit/'+t+'.json')
            valid=a
            labels0={(u['id'],u['i']):int(c=='M') for u,c in zip(valid,readlab(t),strict=True)}
        for k in (['E3A'] if t=='atom' else ['Pre','E3','Graph','E4','E5R','E5','Pre5']):
            f=Path('models',k+'.json')
            if not f.exists():continue
            yp=predict(g,read(f))
            z=[dict(uid=r['uid'],i=r['i'],h=r['h'],p=p,y=r['y'],source=source,model=k) for r,p in zip(g,yp)]
            cases.extend(z)
            for (h,),v in group(z,'h').items():more.append(dict(source=source,model=k,h=h,**quality(v)))
            out.append(dict(source=source,model=k,**quality(z)))
            if source=='test':
                kept=[dict(r,y=labels0[r['uid'],r['i']]) for r in z if (r['uid'],r['i']) in labels0]
                out.append(dict(source='reader',model=k,**quality(kept)))
    table('tables/predict.csv',out);table('tables/predict_hist.csv',more);table('tables/predict_turns.csv',cases)
def graph_metrics():
    src=syn('transfer');a=labels('transfer','fact');z=[];check=[];ind=[]
    from preserve import choose
    for j,s in enumerate(src):
        for k in ['E0','E1','E3','Pre','Graph','E4','E5R','E5','Pre5','shuffle','novel','Long','Mass','MassRisk','Unpriced']:
            lines,keep,budget,spent=choose(s,k,50)
            # Offline targeting metric. Source-turn coverage alone cannot establish truth.
            for i,t in enumerate(s['facts']):
                z.append(dict(id=s['id'],h=s['id'].rsplit('-',1)[0],i=i,method=k,kind=t['kind'],miss=int(a[s['id'],i]['y']=='M'),selected=int(t['turn'] in keep),tokens=memory.tokens(memory.pack(lines))))
    table('tables/synthetic_transfer.csv',z)
    summary=[]
    for (k,),v in group(z,'method').items():
        for sub,xx in [('all',v),('anchor',[r for r in v if r['kind'] not in ('place','travel')])]:
            store=group(xx,'id')
            positive=[r for r in xx if r['miss']];sel=[r for r in xx if r['selected']]
            summary.append(dict(method=k,subset=sub,n=len(xx),omitted=len(positive),selected=sum(r['selected'] for r in xx),
            tokens=np.mean([g[0]['tokens'] for g in store.values()]),capture=pct([r['selected'] for r in positive]),precision=pct([r['miss'] for r in sel]) if sel else -1))
    table('tables/synth.csv',summary)
    for s in read('audit/graph.json'):
        for i,x in enumerate(s['claims']):
            check.append(dict(id=s['id'],i=i,teacher=a[s['id'],i]['y']))
    for row,u,v in zip(check,readlab('graph_a'),readlab('graph_b'),strict=True):row.update(A=u,B=v)
    table('audit/graph_scores.csv',check)
    for k in ('A','B'):
        true={(u['id'],u['i']):int(u[k]!='E') for u in check}
        for (m,),v in group(z,'method').items():
            y=[u for u in v if true.get((u['id'],u['i']))==1]
            ind.append(dict(reader=k,method=m,n=len(y),caught=sum(u['selected'] for u in y),rate=pct([u['selected'] for u in y])))
    table('tables/synth_audit.csv',ind)
if __name__=='__main__':
    audit(sys.argv[1]);scores(sys.argv[1])
    if sys.argv[1]=='all':graph_metrics()
