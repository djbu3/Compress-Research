"""Endpoint storage by evidence age, and consistency of independently marked identical witness text."""
from metrics import *
def measure():
    detail=[];variants=[];changes=[]
    for c in MAIN:
        part=read('parts/'+c+'.json')
        states=list(rows(c,'review'))
        matrix={r['key']:r['ids'] for r in part['rows']}
        cache=collections.defaultdict(set)
        for state in states:
            ids=matrix[state['key']]
            for a,lists in state['evidence'].items():
                for sign,groups in enumerate(lists):
                    for span in groups:
                        cache[ids[min(span)-1]].add((int(a),tuple(ids[i-1] for i in sorted(span)),bool(sign)))
        for state in states:
            ids=matrix[state['key']]
            t=state['session'];arm=state['key'].split('/')[1]
            ev=map_witness(ids,cache)
            z=np.load('rank/'+c+'/'+str(state['index'])+'.npz')
            order,stops,kcost,bspent=[z[k] for k in ('order','stops','kcost','spend')]
            for q in state['results']:
                if q['kind']!='positive':continue
                v=q['q']
                head=dict(conv=c,arm=arm,q=v,category=q['category'],from_session=q['first'],end=t,
                    third=['early','middle','late'][min(2,(q['first']-1)*3//t)])
                score=score_at(dict(qid=v,kind='positive',benchmark=dict(category=q['category']),first=q['first']),
                               q['routes'],ev,order[v],stops[v],kcost[v],bspent[v])
                detail.append(dict(**head,review=q['status'],shared=score['status']))
                if q['status']!=score['status']:
                    changes.append(dict(**head,review=q['status'],shared=score['status']))
    table('tables/review/age_per_question.csv',detail)
    if changes:table('tables/review/exact_changes.csv',changes)
    print('exact-text witness sensitivity: changed any of eleven cuts',len(changes))
    for group in [['arm','third'],['arm']]:
        summary=[]
        for by,g in grouped(detail,group):
            for i,m in enumerate(METRICS):
                vals=[]
                for _,v in grouped(g,['conv']):
                    vals.append([pc(sum(s[code][i]=='E' for s in v),len(v)) for code in ('review','shared')])
                summary.append(dict(**by,cut=m,n=len(g),history_n=len(vals),review=mean(x for x,y in vals),shared=mean(y for x,y in vals),
                              changed=sum(z['review'][i]!=z['shared'][i] for z in g)))
        table('tables/review/'+('age' if len(group)==2 else 'exact')+'.csv',summary)
        for r in summary:
            if r['cut']=='full':print(*r.values())
if __name__=='__main__':measure()
