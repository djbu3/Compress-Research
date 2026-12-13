from simulate import *
import hashlib
def prepare():
    event=[]
    scores=[]
    kin=read('results/kin.json')
    for name,rf,kf in [('initial','review','key'),('confirmation','confirmation_review','confirm_key')]:
        labels=read(f'natural/{kf}.json')
        review={r['id']:r for r in rows(f'natural/{rf}.csv')}
        prose={r['id']:r for r in rows('natural/prose_review.csv')}
        data=read('results/predictions.json')
        for z in labels:
            i=z['id'];r=review[i]
            truth='Nora' if z['first_child'] else 'Owen'
            values={'kin_nli':'Nora' if kin[i]['prob_nora']>=.5 else 'Owen','cue':'Nora' if kin[i]['cue'] else 'Owen'}
            if name=='initial':
                e=prose[hashlib.sha256(('prose'+i).encode()).hexdigest()[:10]]
                values['event_blind']=e['child'] if e['support']=='direct' else '?'
                values['event_relaxed']=e['child']
                event.append(dict(id=i,label=truth,original=r['child'],source_support=r['support'],extracted=e['child'],event_support=e['support'],direct_match=int(e['child']==truth and e['support']=='direct')))
            for k in ['hand','tiny','nli','direct','readback','slots','prose_slots','confirm_old']:
                if i not in data[k]:continue
                d=data[k][i]
                values[k]=d['src'] if {d['src'],d['dst']}=={'Nora','Owen'} else '?'
            for method,v in values.items():
                scores.append(dict(panel=name,method=method,id=i,support=r['support'],prediction=v,valid=int(v!='?'),correct=int(v==truth),blind=int(v==r['child']) if r['support']=='direct' else None))
    table('results/event_review.csv',event)
    table('results/orient_rows.csv',scores)
    result=[]
    for (panel,k),rs in group(scores,'panel method').items():
        direct=[r for r in rs if r['support']=='direct']
        result.append(dict(panel=panel,method=k,n=len(rs),hits=sum(r['correct'] for r in rs),coverage=avg(r['valid'] for r in rs),correct=avg(r['correct'] for r in rs),direct_n=len(direct),direct_labels=avg(r['correct'] for r in direct),direct_read=avg(r['blind'] for r in direct)))
    table('results/orient.csv',result)
def make_messages():
    data=read('results/predictions.json')
    kin=read('results/kin.json');texts={z['id']:z['text'] for z in read('stimuli.json')}
    def guess(a,i):
        if a=='kin_nli':
            p=kin[i]['prob_nora']
            return int(p<.5),max(p,1-p)
        z=data[a][i]
        return (int(z['src']=='Owen') if {z['src'],z['dst']}=={'Nora','Owen'} else 2),z['conf'] or 0.
    for method in ('slots','direct','kin_nli'):
        for vis in ('intact','gap'):
            for rep in range(4):
                items=[];pk=[[] for _ in range(4)]
                for j in range(72):
                    i='n%02d'%(j+1);idx='h'+i[1:] if vis=='gap' else i
                    rng=Random(i+'/'+str(rep)+'/S8')
                    key=rng.randrange(2);track=(rep+j)%2
                    init,conf=guess(method,idx)
                    disagree=int(init!=1-kin[idx]['cue'])
                    items.append(Obs('Nora','Owen','parent',-1,0,init,key,track,conf,disagree,texts[idx],1))
                    later,_=guess(method if vis=='gap' else ('readback' if method=='direct' else 'prose_slots'),i)
                    if rng.random()<(.90 if track else .15) and later!=2:
                        t=rng.choices(range(4),weights=(20,20,25,35))[0]
                        pk[t].append((j,'badge',key^later))
                yield method,vis,rep,items,pk
def main():
    L=read('results/policy.json')
    labels=read('natural/key.json');y={z['id']:1-z['first_child'] for z in labels}
    verified={z['id']:z for z in rows('natural/review.csv')}
    ref=[('Nora','Owen','parent',-1,0) if y[f'n{i:02d}']==0 else ('Owen','Nora','parent',-1,0) for i in range(1,73)]
    runs=[];analysis=[];timings=[];cache=[]
    for method,vis,rep,items,packs in make_messages():
        w=Case(items,packs,ref,[])
        ts=[]
        diagnostics=list(outcomes(w))
        for key in ARMS+['gap']:
            d=play(w,key,L,detail=True)
            trace=d.pop('trace');timings.append(dict(method=method,vis=vis,rep=rep,policy=key,**{k:v for k,v in d.items() if k not in ('us_query','paths','path48','path96','any_support')}))
            ts.append(dict(policy=key,**trace))
            for j,(init,end) in enumerate(zip(trace['raw0'],trace['raw1'])):
                idx=f'n{j+1:02d}';o=items[j]
                runs.append(dict(method=method,vis=vis,rep=rep,policy=key,id=idx,initial=init,final=end,change=end-init,kept=int(action(key,o,L)!='plain'),direct=verified[idx]['support']=='direct',helped=int(end>init),harmed=int(end<init)))
        cache.append(dict(method=method,vis=vis,rep=rep,packets=packs,traces=ts))
        for j,(x,o) in enumerate(zip(diagnostics,items)):
            analysis.append(dict(method=method,vis=vis,rep=rep,id=f'n{j+1:02d}',**x,pred_err=L[cell(o)][0],pred_gain=L[cell(o)][1],gap=int(vis=='gap')))
    table('results/external_worlds.csv',timings);table('results/external_signals.csv',analysis)
    dump('results/external_states.json.gz',cache);dump('results/external_rows.json.gz',runs)
    rep=[];stats=[]
    for (method,),base in group(runs,'method').items():
        for view in ('intact','gap','mix'):
            for direct in (True,False):
                sub=[r for r in base if (not direct or r['direct']) and (view=='mix' or view==r['vis'])]
                bypolicy=group(sub,'policy')
                for (key,),rs in bypolicy.items():
                    article={i:avg(w['change'] for w in g) for (i,),g in group(rs,'id').items()}
                    cost0=[r for r in timings if r['method']==method and r['policy']==key and (r['vis']==view or view=='mix')]
                    rep.append(dict(method=method,vis=view,scope='direct' if direct else 'all',n=len(article),policy=key,**means(rs,'initial final kept helped harmed'),**interval(list(article.values())),**means(cost0,'avgbytes zavg avgtokens ms_write')))
            subset=[r for r in analysis if r['method']==method and (view=='mix' or view==r['vis'])]
            for sig in ('conf','disagree','gap','track','pred_err','pred_gain'):
                for target in ('error','rescue'):
                    p=[1-z[sig] if sig=='conf' else z[sig] for z in subset]
                    a=[1-z['initial'] if target=='error' else int(z['gain']>0) for z in subset]
                    stats.append(dict(method=method,vis=view,signal=sig,target=target,**reliability(p,a)))
    table('results/external.csv',rep);table('results/external_cal.csv',stats)
    print('replays',len(timings),'article x treatment records',len(runs))
if __name__=='__main__':prepare();main()
