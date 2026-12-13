"""A post-hoc cost control specified once across two exposed datasets."""
from compare import *
from optional import rows
def main():
    folder=Path('tables/half');allout=[];fractions=[]
    for h in TEST:
        x=read(f'snap/{h}/raw_all.json')
        inp=read(f'jobs/test/{h}.json');q=inp['qs'];text=x['records'];g=groups(text,'pair')
        bm=lexical(invindex(text),q);pl=lexical(invindex([visible(text,k,'pair') for k in g]),q)
        c=np.load(f'emb/ext_test/{h}/ce.npz')
        rank=order(shortlist(c['raw__pair'],c['raw__ltop'],pl))
        prices=np.array([memory.tokens(visible(text,k,'pair')+'\n') for k in g])
        cost=np.array([memory.tokens(s+'\n') for s in text])
        info=judge.cases(x)
        with gzip.open(folder/(h+'.jsonl.gz'),'wt',compresslevel=1) as f:
            for ix,b in enumerate(B):
                ords=[];lims=[];fraction=[]
                for row,s in zip(rank,bm):
                    seq=[]
                    for e in row:
                        if prices[e]*2<=b:seq.extend(g[e])
                        else:seq.append(max(g[e],key=lambda i:s[i]))
                    fraction.append(float(np.mean(2*prices[row[:32]]<=b)))
                    unique=list(dict.fromkeys(seq));lims.append(len(unique));ords.append(unique+sorted(set(range(len(text)))-set(unique)))
                res=judge.answers(info,np.array(ords),cost,lims)
                for r in res:
                    f.write(json.dumps([b,r[0],r[1],r[4][ix+6],r[5][ix+6],ords[r[0]][:r[6][ix+5]],r[7][ix+5]],separators=(',',':'))+'\n')
                allout.extend(r for r in judge.summarize(res,dict(h=h,fit=np.mean(fraction))) if r['cut']=='b'+str(b))
    table(folder/'histories.csv',allout)
    base=readcsv('tables/mechanism_ext_test/scores.csv')
    out=[];rng=np.random.default_rng(17)
    for b in B:
        use=lambda v:v['cut']=='b'+str(b) and v['kind']=='positive'
        r=[v for v in allout if use(v)]
        y=np.array([v['rate'] for v in r])
        rec=dict(b=b,complete=y.mean(),fit=np.mean([v['fit'] for v in r]))
        for m in ['both','first','second','distinct','best']:
            g=[s for s in base if use(s) and s['rank']==m];assert [s['h'] for s in g]==TEST
            z=np.array([float(s['rate']) for s in g]);diff=y-z;rec[m]=z.mean()
            rec[m+'_delta']=diff.mean()
            rec[m+'_lo'],rec[m+'_hi']=np.percentile(rng.choice(diff,(20000,len(TEST))).mean(1),[2.5,97.5])
        out.append(rec)
    table(folder/'summary.csv',out)
if __name__=='__main__':Path('tables/half').mkdir(exist_ok=True);main()
