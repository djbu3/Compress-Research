"""Golden unit tests for transactions and supersession. No scores or live requests."""
from service import *
from journal import make_post
from setup10 import histories
from retrieval import unique
import unittest
class Scenarios(unittest.TestCase):
    def test_mock(self):
        # Harness fixtures, not study predictions. No rankings are regenerated.
        X=read('contexts.json');L=read('lookup.json');questions=read('post.json')
        assert set(questions)==set(i for i in L if i.startswith('n'))
        def response_double(k):return 'EDIT|previous|replacement|'+str(min(refs(X[k]),default=0))
        calls,M=make_post(response_double,X,L,questions)
        self.assertEqual(len(M),576)
        for m in M:
            u=calls[m['key']]
            self.assertEqual(unique(u),m['key']);self.assertLess(cost(u.encode()),3200)
        self.assertEqual(sum(x['accepted'] for x in M),576)
    def test_ask(self):
        X=read('contexts.json');L=read('lookup.json')
        calls,M=make_post(lambda k:'ASK|–|–|1,2',X,L,read('post.json'))
        self.assertEqual(sum(x['accepted'] for x in M),0)
    def test_authority(self):
        q=set(read('queries.json'));self.assertEqual(len(q),108)
        self.assertTrue(all(set(row)=={'turn','history'} for row in read('queries.json').values()))
        for f in ['worker.py','worker_primary.py','journal.py','memory.py','retrieval.py']:
            x=Path(f).read_text()
            self.assertFalse(any(tag in x for tag in ('gold.json','reference.json','judgments_','_review.json')))
if __name__=='__main__':unittest.main()
