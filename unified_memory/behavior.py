from lib import *
def run(model):
    from gold import accept
    G=read('data/gold.json')
    X=rows(f'results/{model}_cases.csv')
    by={(r['method'],r['id']):r for r in X}
    def hit(x,k):return int(x[k] or 0)
    burden=[];risk=[];acc=[]
    for (m,),a in group(X,'method').items():
        for policy in ['initial','reply']+(['expand'] if m in ('raw_ce','source_recent_ce','raw_bm','recent','route','event_route') else []):
            for subset in ['ambiguous','clear','positive']:
                group1=[u for u in a if (u['kind']=='ambiguous' if subset=='ambiguous' else u['kind']=='resolved' if subset=='clear' else u['kind'] not in ['ambiguous','clarified'])]
                state=Counter()
                for r in group1:
                    z=r
                    if hit(r,'ask') and policy=='expand':
                        z=by['raw',r['id']];state['extra_reads']+=1
                    if hit(r,'ask') and policy=='reply' and subset=='ambiguous':
                        z=by[m,r['h']+'z'];state['extra_reads']+=1;state['replies']+=1
                    for step in ([r] if z is r else [r,z]):
                        state['reader_tokens']+=hit(step,'inputs')+hit(step,'outputs')
                        state['retrieval_us']+=round(1000*float(step['retrieval_ms']))
                    if subset=='ambiguous':
                        zkey=G[z['h']+'y']
                        state['intended_only']+=int(hit(z,'commit') and accept(z['old'],zkey['targets']) and accept(z['new'],zkey['replacements']))
                    state['changed']+=hit(z,'commit')
                    state['wrong_value']+=hit(z,'wrong_edit')
                    state['unresolved_or_unsupported']+=int(not hit(z,'joint'))
                    state['solved']+=hit(z,'joint')
                    state['right_content']+=hit(z,'content')
                    state['ask_first']+=hit(r,'ask')
                    state['ask_after']+=hit(z,'ask')
                    state['unnecessary_questions']+=hit(z,'ask') if subset!='ambiguous' else 0
                burden.append(dict(reader=model,method=m,policy=policy,subset=subset,n=len(group1),
                            **{k:state[k] for k in 'extra_reads replies intended_only reader_tokens retrieval_us changed wrong_value solved right_content ask_first ask_after unnecessary_questions'.split()}))
        ed=[r for r in a if r['kind']!='clarified' and hit(r,'commit')]
        for ykey in ['content','update']:
            ys=[hit(r,ykey) for r in ed]
            pp=[float(r['confidence']) for r in ed]
            if ed:acc.append(dict(model=model,method=m,criterion=ykey,**reliability(pp,ys)))
        for t in [0,.7,.85,.95]:
            kept=[x for x in ed if float(x['confidence'] or 0)>=t]
            risk.append(dict(model=model,method=m,threshold=t,retained=len(kept),correct=sum(hit(x,'update') for x in kept),
                   incorrect_value=sum(hit(x,'wrong_edit') for x in kept),unsafe_ambiguity=sum(x['kind']=='ambiguous' for x in kept),
                   additional_questions=len(ed)-len(kept),extra_questions_on_clear=sum(x['kind']!='ambiguous' for x in ed if x not in kept)))
    for title,out in [('fallback',burden),('risk',risk),('calibration',acc)]:table(f'results/{model}_{title}.csv',out)
if __name__=='__main__':
    import sys
    for model in sys.argv[1:]:run(model)
