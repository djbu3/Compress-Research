"""Rebuild fork states from observations, verifying all stored outcomes and charging full token cost."""
from forks import *
def main():
    l=read('results/policy.json');s=[];r=[]
    # Avoid re-running inference or changing the original timing observations.
    for v in ['base','named','bad']:
        t=now()
        for row in read('results/forks_'+v+'.json.gz')['rows']:
            i=row['seed'];w=forks(i,v)
            d=play(w,row['policy'],l,price=True,detail=True)
            for k in 'b0 z0 avgbytes zavg exact paths initial bfinal zfinal any_support'.split():assert d[k]==row[k]
            for p in d['trace']['targets']:s.append(cost(enc(p)))
            r.append(dict(view=v,policy=row['policy'],seed=i,**{k:d[k] for k in 'tok0 tokfinal avgtokens path48 path96'.split()}))
        print(v,'verified',round(now()-t,3))
    print('target range',min(s),max(s))
    table('results/fork_tokens.csv',[dict(view=v,policy=k,**means(z,'tok0 tokfinal avgtokens path48 path96')) for (v,k),z in group(r,'view policy').items()])
if __name__=='__main__':main()
