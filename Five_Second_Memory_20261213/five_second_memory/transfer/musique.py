"""MuSiQue-Ans final-only transfer. Uses only visible title and paragraph text within each question-specific pool."""
from core import *
import memory

FILE=Path('assets/musique_ans_v1.0_dev.jsonl')
SHA='15fa63794d18a94ce12411aca6e2327e65b6e83b0b1490efab3f1962e48abf3b'

def toy(i):
    styles=[
        ('Who is the mentor of the founder of Atlas?', [
          ('Rhea','Rhea founded Atlas and works on electronics.'),
          ('Adele','Adele mentors Rhea, the inventor.'),
          ('Atlas Mountains','Atlas Mountains are tall.'),
          ('Park','The transit map includes a park.'),
          ('Notebooks','A notebook contains blank pages.'),
          ('Wren','Wren studies active volcanoes.')]),
        ('What city has the school where the designer of Mint studied?',[
          ('Mint','The designer of Mint was Florina.'),
          ('Florina','Florina studied at the Coastal Research Academy.'),
          ('Coastal Research Academy','It opened in Milan in 1908.'),
          ('Desert','Snow rarely falls in the desert.'),
          ('Milan','Milan is a city where people travel.'),
          ('Midwest','Autumn winds blow cold over the corn.')])]
    q,rows=styles[i%2]
    ss=2+i%2
    return dict(question=q,id=str(i),answerable=True,answer='IGNORE:secret',question_decomposition=[{'paragraph_support_idx':j} for j in range(ss)],paragraphs=[dict(idx=j,title=a,paragraph_text=(b+' ')*3,is_supporting=j<ss) for j,(a,b) in enumerate(rows)])

def iterdata(x):
    if not x.final:
        for i in range(x.size):yield i,toy(i)
        return
    if not Path('freeze.json').exists() or hashfile(FILE)!=SHA:raise ValueError('Unverified corpus')
    mask=set(sorted(range(2417),key=lambda i:digest('five-second-music-7691/'+str(i)))[:256])
    with FILE.open('rt') as src:
        for i,s in enumerate(src):
            if i in mask:yield i,json.loads(s)
        assert i+1==2417

def visible(row,i):
    # Input projection consumes exactly the title, paragraph text and question.
    docs=[p['title']+'\n'+p['paragraph_text'] for p in row['paragraphs']]
    perm=sorted(range(len(docs)),key=lambda j:digest(f'music-order-771/{i}/'+docs[j]))
    return tuple(docs[j] for j in perm),row['question'],perm

def rank_methods(docs,q,costs,extra):
    t=clock()
    ix=spans.invindex(docs)
    setup=ms(t)
    t=clock()
    s=spans.lexical(ix,[q])[0]
    base=ms(t)
    ranks={}
    for name,cls in {**BASELINES,'policy':extra}.items():
        t=clock()
        obj=cls(docs)
        init=ms(t)
        r,m=ranked(obj,q,costs,s)
        ranks[name]=dict(order=r.tolist(),bm25_index_ms=setup,bm25_score_ms=base,extra_index_ms=init,extra_score_ms=m)
    return ranks

def score_order(order,costs,gold):
    spent=np.cumsum([costs[j] for j in order])
    size=[min(k,len(order)) for k in K]+spent.searchsorted(B,side='right').tolist()
    counts=[len(gold.intersection(order[:j])) for j in size]
    return dict(hits=counts,full=1,complete=[int(n==len(gold)) for n in counts],prefix=size,spent=[int(spent[j-1]) if j else 0 for j in size])
def evaluate(row,i,extra):
    t=clock()
    docs,q,perm=visible(row,i)
    costs=tuple(memory.tokens(v+'\n') for v in docs)
    setup_ms=ms(t)
    ranks=rank_methods(docs,q,costs,extra)
    # Controls only. Neither input order nor RNG key is given to the tested rankers.
    ranks['source_order']=dict(order=np.argsort(perm).tolist())
    ranks['random']=dict(order=np.random.default_rng(2131+i).permutation(len(docs)).tolist())
    t=clock()
    assert row['answerable'] and len({p['idx'] for p in row['paragraphs']})==len(docs)
    gold={j for j,k in enumerate(perm) if row['paragraphs'][k]['is_supporting']}
    assert len(gold)>0
    official={row['paragraphs'][perm[j]]['idx'] for j in gold}
    marked={step.get('paragraph_support_idx') for step in row.get('question_decomposition',[])}
    for name,d in ranks.items():
        d.update(score_order(d['order'],costs,gold))
    return dict(i=i,key=digest(row['id']),n=len(docs),support=len(gold),annotated=sorted(gold),matches_decomposition=(official==marked),
       gold_cost=sum(costs[j] for j in gold),tokens=sum(costs),costs=list(costs),bytes=sum(len((v+'\n').encode()) for v in docs),
       prepare_ms=setup_ms,methods=ranks,grade_ms=ms(t),unique=len(set(docs)),text_digest=digest(dump(docs)))
def test():
    check()
    toyrow=toy(0)
    docs,q,p=visible(toyrow,1)
    for t in toyrow['paragraphs']:
        t['is_supporting']=not t['is_supporting']
        t['idx']+=5000
    toyrow.update(answer='not available',id='future-query-canary',question_decomposition=[])
    assert (docs,q,p)==visible(toyrow,1) and 'secret' not in str((docs,q))
    d=score_order([1,0,2,3],(100,60,100,80),{0,2})
    assert d['complete']==[0,1,1,1,1,0,0,1,1] and d['spent'][5:]==[60,160,340,340]
    print('Question projection, annotated support, conjunction and prefix edges checked')
if __name__=='__main__':
    x=options('musique')
    test()
    log=Log('musique',x)
    done={r['i'] for r in log.previous}
    for i,row in iterdata(x):
        if i not in done:log.save(evaluate(row,i,x.cls))
    assert len(log.previous)==len({r['i'] for r in log.previous})==(256 if x.final else x.size)
    log.finish()
