"""Local structural tests using invented texts. No benchmark required."""
from controls import *
import spans

def check():
    corpus=("Orion asks Ada","Ada plays violin","Orion walks home","Beta is alone","Violin needs tuning")
    q="Who knows Orion?"
    scores=spans.lexical(spans.invindex(corpus),[q])[0]
    for C in [Identity,Coverage,LexicalFeedback,LexicalGraph]:
        c=C(corpus)
        row=validate(c.rank(q,(5,)*5,scores.copy()),5)
        assert row[0]==0
        c.rank('different question',(5,)*5,np.arange(5))
        assert (row==validate(c.rank(q,(5,)*5,scores.copy()),5)).all()
    for a in ([1,1],[1.0,0.0],[1,2],[0]):
        try:validate(a,2)
        except ValueError:continue
        raise AssertionError('malformed position order accepted')
    print('Four controls repeat, reject duplicate and invalid positions')
if __name__=='__main__':check()
