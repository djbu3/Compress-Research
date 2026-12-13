from learn import *
from preserve import run
from views import boot
from metrics import quality
def fitraw():
    source=train_rows('dev')
    out=[]
    for k in ('Pre','E3'):
        m=fit(source,pre=k=='Pre')
        assert m['iter']<50
        emit('models/'+k+'.json',m)
        for h in DEV:
            v=[r for r in source if r['h']==h];t=[r for r in source if r['h']!=h]
            m=fit(t,pre=k=='Pre')
            u=[dict(y=r['y'],p=p) for r,p in zip(v,predict(v,m))]
            out.append(dict(model=k,h=h,**quality(u)));print(out[-1])
    table('tables/dev_predict.csv',out)
def prepare():
    src=read('data/real.json')
    for h in DEV+TEST:
        samples=[s for s in src if s['id'].split('-')[0]==h]
        for k,r in [('E3',25),('E3',50),('E3',85),('Pre',50)]:run(h,samples,k,r)
if __name__=='__main__':fitraw();prepare()
