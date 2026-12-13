from judge import *
from memory import unpack,passages
def evo(h,arm):
    base=arm.split('_')[0];parent=read(f'snap/{h}/{base}_all.json')
    path=Path('chron',h,arm+'.json');hist=read(path)
    assert len(hist)==parent['step'];prev='';sessions=[];trace=collections.defaultdict(str)
    for k,r in enumerate(hist,1):
        assert sha(prev)==r['prior'] and r['sha']==sha(r['state'])
        s=dict(parent,arm=arm,step=k,records=passages(unpack(r['state'])))
        states=fullstatus(s)
        old={j:t[-1] for j,t in trace.items() if t};new=set(states)-set(old)
        prior=sum(t=='E' for t in old.values());kept=sum(states[j]=='E' and z=='E' for j,z in old.items())
        sessions.append(dict(h=h,arm=arm,step=k,n=len(states),opportunities=len(new),admitted=sum(states[j]=='E' for j in new),new_conflict=sum(states[j]=='C' for j in new),
          prior=prior,kept=kept,dropped=prior-kept,acquired_later=sum(states[j]=='E' and t!='E' for j,t in old.items()),held=sum(t=='E' for t in states.values()),
          changes=int(r['changes']),received=r['received'],added=r['added'],tokens=r['tokens'],ms=r['t_ms']))
        for j,t in states.items():trace[j]+=t
        prev=r['state']
    assert sha(prev)==read(f'snap/{h}/{arm}.json')['sha']
    assert {i:t[-1] for i,t in trace.items()}==fullstatus(read(f'snap/{h}/{arm}.json'))
    byq=[dict(h=h,arm=arm,qid=i,first=len(hist)-len(t)+1,trace=t,never=int('E' not in t),lost=int('E' in t and t[-1]!='E'),modified=int('C' in t),early=int(t[0]=='E'),final=int(t[-1]=='E'),all_held=int(set(t)=={'E'})) for i,t in trace.items()]
    def total(k):return sum(s[k] for s in sessions)
    def qsum(k):return sum(s[k] for s in byq)
    n=len(byq)
    data=dict(h=h,arm=arm,n=n,first=qsum('early'),final=qsum('final'),never=qsum('never'),lost=qsum('lost'),ever_conflict=qsum('modified'),continuous=qsum('all_held'),
       acquisition=100*qsum('early')/n,last=100*qsum('final')/n,adj_kept=total('kept'),adj_prior=total('prior'),retention=100*total('kept')/max(1,total('prior')),
       updates=len(hist),unchanged=len(hist)-total('changes'),record_admission=100*total('added')/max(1,total('received')),maintenance_ms=total('ms')/len(hist))
    for k in [1,3,5,10]:
        seq=[t for t in trace.values() if len(t)>k and t[0]=='E']
        data['eligible'+str(k)]=len(seq);data['held'+str(k)]=sum(t[k]=='E' for t in seq)
    return data,sessions,byq
def history(cohort,match):
    sums=[];steps=[];byq=[]
    folder=Path('tables','history_'+cohort)
    for h in ids(cohort):
        for p in sorted(Path('chron',h).glob('*.json')):
            if not re.fullmatch(match,p.stem):continue
            d,s,r=evo(h,p.stem);sums.append(d);steps.extend(s);byq.extend(r)
        log(h,len(steps))
        table(folder/'conversations.csv',sums);table(folder/'sessions.csv',steps);table(folder/'questions.csv',byq)
    out=[]
    for (arm,),rs in group(sums,'arm').items():
        avg='acquisition last retention record_admission maintenance_ms'.split()
        out.append(dict(arm=arm,**{k:(np.mean if k in avg else sum)([r[k] for r in rs]) for k in rs[0] if k not in ['arm','h']}))
    table(folder/'summary.csv',out)
if __name__=='__main__':history(*sys.argv[1:])
