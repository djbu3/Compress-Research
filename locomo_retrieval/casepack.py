"""Compact payload for the offline browser. Exposes witness text and ranks without recomputation."""
from metrics import *
from costing import csvrows
def export():
    pack=dict(metrics=METRICS,results=csvrows('tables/review/main.csv'),
              cost=[r for r in csvrows('tables/cost.csv') if r['cohort']=='comparison'],
              pareto=csvrows('tables/review/pareto.csv'),histories={})
    for c in MAIN:
        ref=read('audit/sets/'+c+'.json');part=read('parts/'+c+'.json');rec=part['records']
        source=read('audit/source/'+c+'.json');d={}
        turns={t['dia_id']:s['date']+' · '+t['speaker']+' · '+t['text'] for s in source for t in s['turns']}
        for s in rows(c,'review'):
            key=s['key'];ids=next(r['ids'] for r in part['rows'] if r['key']==key)
            z=np.load('rank/'+c+'/'+str(s['index'])+'.npz')
            result={x['q']:[x['status'],x['fraction'],x['start']] for x in s['results']}
            d[key.split('/')[1]]=dict(arm=key,key=key,ids=ids,hits=s['evidence'],results=result,
                order=(z['order']+1).tolist(),lens=z['stops'].tolist(),k_tokens=z['kcost'].tolist(),b_tokens=z['spend'].tolist())
        pack['histories'][c]=dict(ref=ref,turns=turns,data=d,records=rec)
    raw=json.dumps(pack,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    s=Path('viewer.html.in').read_text()
    assert s.count('___PAYLOAD___')==1
    Path('EVIDENCE.html').write_text(s.replace('___PAYLOAD___',raw))
    print('offline payload bytes',len(raw.encode()),'histories',len(pack['histories']))
if __name__=='__main__':export()
