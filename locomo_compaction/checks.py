"""Additional accounting and selector isolation, no inference."""
from summarize import *
from common import count,sha
from optimize import solve
from pathlib import Path
from collections import Counter
def inspect(folder):
    folder=Path(folder)
    rows=[];same=[]
    for src in sorted(folder.glob('conv-*/*_*/*.json')):
        l=load(src);a=l['arm'];tr=l['track'];cs=l['calls']
        fin=l.get('continuation',l.get('final',{}))
        info=dict(conv=l['conv'],arm=a,track=tr,session=l['session'])
        assert len([r for r in cs if r['kind']=='additional'])<=1
        assert len([r for r in cs if r['kind']=='audit'])<=2
        assert all(sha(r['prompt'])==r['prompt_sha256'] for r in cs)
        if a in ('JS','JG') and fin and tr=='B':
            other=solve(l['facts'],l['pool'],l['final']['edges'],cap=1000,greedy=a!='JG')
            greedy,exact=(other,fin) if a=='JS' else (fin,other)
            same.append(dict(**info,rows=len(l['facts']),greedy_tokens=greedy['tokens'],exact_tokens=exact['tokens'],greedy_missed=len(greedy['omitted']),exact_missed=len(exact['omitted']),same_set=set(greedy['selected'])==set(exact['selected'])))
        prev='' if l['session']==1 else load(src.with_name(f"{l['session']-1:03}.json"))['memory']
        admitted=fin.get('selected',[])
        invalid=[i for i,c in l.get('pool',{}).items() if c['stage'] and i not in l.get('judgments',{})]
        assert set(invalid).isdisjoint(admitted)
        rows.append(dict(**info,previous_tokens=count(prev),copy_prior_only=l['memory']==prev,over_cap=l['tokens']>1000,
                         exact_tokens=l['tokens'],appended=bool(l.get('source_fallback')),missing_cover='no_audited_full_cover' in l['errors'],
                         missing_rows=len(fin.get('omitted',[])) if fin else None,missing_current=sum(i.startswith('n') for i in fin['omitted']) if fin else None,
                         malformed_stage1=any(e.startswith(('missing_or_invalid_atoms','invalid_atom_or_turn')) for e in l['errors']),
                         initial_alternatives=sum(i.startswith('c') for i in l.get('pool',{})),chosen_merges=sum(i[0] in 'ct' for i in admitted),
                         truncated=sum(r.get('finish')=='length' for r in cs),transport=sum(r['error'] and r['error']!='length' or False for r in cs),
                         exhausted='audit_budget' in l['errors'],audit_count=len(l.get('audit_ids',[])),quarantined_source_edges=len(l.get('target_errors',[])),
                         provisional_full=l.get('provisional',{}).get('full_tokens'),final_full=l.get('final',{}).get('full_tokens'),
                         verify_s=sum(r['seconds'] for r in cs if r['kind']=='audit'),exact_cost_residual=l['tokens']-sum(l['pool'][i]['cost'] for i in admitted) if fin and not l.get('source_fallback') else None))
    write(folder/'sanity.csv',rows);write(folder/'same_matrix.csv',same)
    summary=[]
    for a,t in sorted(set((r['arm'],r['track']) for r in rows)):
        ss=[r for r in rows if r['arm']==a and r['track']==t]
        summ=dict(arm=a,track=t,N=len(ss))
        for k in ('copy_prior_only','appended','missing_cover','missing_rows','missing_current','malformed_stage1','initial_alternatives','chosen_merges','truncated','transport','exhausted','audit_count','quarantined_source_edges'):
            summ[k]=sum(r[k] or 0 for r in ss)
        for k in ('provisional_full','final_full'):
            summ[k+'_fit']=sum(r[k]!=None and r[k]<=1000 for r in ss)
        summ['model_vs_exact_mismatch']=sum(bool(r['exact_cost_residual']) for r in ss)
        summary.append(summ)
    write(folder/'robustness.csv',summary)
    print(folder)
    for r in summary:print(*r.values())
if __name__=='__main__':
    for name in sys.argv[1:]:inspect(name)
