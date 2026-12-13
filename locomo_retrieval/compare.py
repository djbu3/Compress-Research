"""Deployment cost and nondominance with matched endpoints. Observed dominance, no uncertainty implied."""
from metrics import *
from costing import csvrows
def combine(mode):
    dest=Path('tables',mode)
    costs={r['arm']:r for r in csvrows('tables/cost.csv') if r['cohort']=='comparison'}
    scores=csvrows(dest/'main.csv')
    joined=[];front=[]
    for arm,row in sorted(costs.items()):
        item=row.copy()
        for r in scores:
            if r['arm']!=arm:continue
            for field in ['rate','micro','fractional','conditional','lo','hi','complete','missing','distorted','retrieval_loss','rescued','mean_tokens']:
                item[r['cut']+'_'+field]=r[field]
        joined.append(item)
    table(dest/'joined.csv',joined)
    for cut in METRICS:
        for kind,dimensions in {
            'bytes_recall':{'total_bytes':-1,cut+'_rate':1},
            'text_recall':{'tokens':-1,cut+'_rate':1},
            'bytes_preservation_recall':{'total_bytes':-1,'full_rate':1,cut+'_rate':1},
            'with_maintenance':{'total_bytes':-1,'full_rate':1,cut+'_rate':1,'maintenance_per_update':-1,'index_per_update_ms':-1},
            'with_latency':{'total_bytes':-1,'full_rate':1,cut+'_rate':1,'maintenance_per_update':-1,'index_per_update_ms':-1,'query95_ms':-1}
        }.items():
            for row in joined:
                def dominates(other):
                    deltas=[(float(other[k])-float(row[k]))*sign for k,sign in dimensions.items()]
                    return min(deltas)>=0 and max(deltas)>0
                if any(r[k]=='' for k in dimensions for r in joined):continue
                beaten=[r['arm'] for r in joined if dominates(r)]
                front.append(dict(view=kind,cut=cut,arm=row['arm'],pareto=int(not beaten),dominators=' '.join(beaten),
                                  size=row['total_bytes'],full=row['full_rate'],recall=row[cut+'_rate']))
    table(dest/'pareto.csv',front)
    for by,rs in grouped([r for r in front if r['view']=='bytes_recall'],['cut']):
        print(by['cut'],[r['arm'] for r in rs if r['pareto']])
def status(when,limit):
    cover,conflict=when
    if conflict is not None and conflict<=limit:return 'C'
    if cover is not None and cover<=limit:return 'E'
    return 'M'
def agreement():
    comparisons=[];atoms=[];fail=[]
    for c in MAIN:
        sample=read('checks/keys/'+c+'.json');sampleq={r['q'] for r in sample['items']}
        ref=read('audit/sets/'+c+'.json');au={s['key']:s for s in rows(c,'auto') if s['endpoint']}
        for state in rows(c,'review'):
            key=state['key'];arm=key.split('/')[1];alt=au[key]
            assert alt['digest']==state['digest']
            for j in range(len(ref['atoms'])):
                def label(s):
                    e,c=s['evidence'].get(str(j),[[],[]])
                    return 'C' if c else 'E' if e else 'M'
                atoms.append(dict(conv=c,arm=arm,atom=j,sample=int(j in sample['atoms']),review=label(state),auto=label(alt)))
            for x,y in zip(state['results'],alt['results'],strict=True):
                assert (x['q'],x['kind'])==(y['q'],y['kind'])
                for i,m in enumerate(METRICS):
                    r=dict(conv=c,arm=arm,q=x['q'],kind=x['kind'],sample=int(x['q'] in sampleq),cut=m,review=x['status'][i],auto=y['status'][i])
                    comparisons.append(r)
    table('tables/atom_agreement.csv',atoms)
    table('tables/decision_agreement.csv',comparisons)
    def diagnostic(g):
        mat=collections.Counter((s['review'],s['auto']) for s in g)
        p=sum(s['review']=='E' for s in g);pos=sum(s['auto']=='E' for s in g)
        hit=mat['E','E'];tn=len(g)-p-pos+hit
        po=pc(hit+tn,len(g))/100;pe=(p*pos+(len(g)-p)*(len(g)-pos))/len(g)**2
        return dict(n=len(g),humanlike_positive=p,auto_positive=pos,true_positive=hit,false_positive=pos-hit,false_negative=p-hit,true_negative=tn,
                    precision=pc(hit,pos),recall=pc(hit,p),specificity=pc(tn,len(g)-p),binary_agreement=100*po,kappa=(po-pe)/(1-pe) if pe!=1 else None,
                    three_class=pc(sum(s['review']==s['auto'] for s in g),len(g)),**{a+b:mat[a,b] for a in 'ECM' for b in 'ECM'})
    allrows=[]
    for panel in ['sample','all']:
        use=lambda r:panel=='all' or r['sample']==1
        for arm in ['all']+sorted({r['arm'] for r in atoms}):
            ok=lambda r:use(r) and (arm=='all' or r['arm']==arm)
            allrows.append(dict(panel=panel,unit='atom',arm=arm,cut='full',**diagnostic([r for r in atoms if ok(r)])))
            for by,g in grouped([s for s in comparisons if ok(s)],['kind','cut']):
                allrows.append(dict(panel=panel,unit=by['kind'],arm=arm,cut=by['cut'],**diagnostic(g)))
    for r in allrows:r['review_positive']=r.pop('humanlike_positive')
    table('tables/reliability.csv',allrows)
    for r in allrows:
        if r['cut'] in ('full','k5','k20') and r['unit']!='negative' and r['arm']=='all':
            print(*[r[k] for k in ('panel','unit','cut','n','true_positive','false_positive','false_negative','true_negative','kappa')])
if __name__=='__main__':
    for m in sys.argv[1:]:
        if m=='agreement':agreement()
        else:combine(m)
