from score import variance
import unittest,random,itertools,math
from analytic import *
from rank import *
from live import cold,trim,pack_group,unpack_state

class Tests(unittest.TestCase):
    def test_shuffle_exact(self):
        for blocks in ((1,2),(2,3,2),(1,1,3,1),(5,)):
            idx=[i for i,v in enumerate(blocks) for _ in range(v)]
            for n in range(1,len(idx)+1):
                for p in P:
                    exact=statistics.fmean(p**len({idx[k] for k in sel}) for sel in itertools.combinations(range(len(idx)),n))
                    self.assertAlmostEqual(exact,shuffle_prob(blocks,n,p))
    def test_classes(self):
        for n in range(1,21):
            c=classes(n,np.random.default_rng(n))
            self.assertEqual(len(set(c['independent'])),n)
            self.assertEqual(len(set(c['session'])),1)
            self.assertEqual(sorted(Counter(c['pairs']).values()),sorted(Counter(c['shuffled']).values()))
    def test_future_tape(self):
        for mode in MODES:
            rng=threshold_stream([3,7,6],73,4)
            old=threshold_stream([3,7],73,4)
            np.testing.assert_array_equal(rng[mode][:10],old[mode])
    def test_label_exclusion(self):
        row=dict(question='one',haystack_dates=['2024/08/02','2024/06/11','2024/05/01'],question_date='2024/07/01',
                 haystack_sessions=[[{'content':t,'role':'user'}] for t in ['hidden','b','a']])
        base=schedule(row)
        row['question']='other';row['answer']='gold';row['haystack_sessions'][1][0]['has_answer']=True
        self.assertEqual(base,schedule(row));self.assertEqual(base[1],[2,1])
        self.assertFalse('hidden' in str(base))
    def test_empty_prefix(self):
        x=threshold_stream([],73,2)
        self.assertEqual(len(x['session']),0)
        self.assertEqual(bounded([],[],False,1000)[-1],[0,[]])
        empty=trace(np.array([],dtype=int),(np.zeros(0),)*3,features([],'q'))
        self.assertEqual(empty[:4],[0,0,0,[]])
    def test_known_fifo(self):
        a=[2,4,2,10,3]
        self.assertEqual(bounded(a,[2,1,2],False,6)[-1],[5,[2,4]])
        self.assertEqual(bounded(a,[2,1,2],True,6)[-1],[2,[2]])
    def test_codec(self):
        tok=Tokenizer.from_file(str(TOKENIZER))
        s=['2023/10/01 user| A: ;; …\n\n','2023/10/01 assistant| 😁 한국어!\n']
        for slot in (True,False):
            b=pack_group(s,slot);msg,segments=unpack_state(b)
            self.assertEqual(msg,s);self.assertEqual(len(segments),1 if slot else 2)
            self.assertEqual(length(tok,b.decode()),sum(length(tok,i)+1+len(str(len(i.encode()))) for i in s))
            self.assertEqual(trim(b,[],1000,slot,tok),b)
    def test_variance(self):
        for p in P:
            fixed=[3,2,5,1];sz=[1,2,1];q=np.array([3,7,1])
            _,_,var=variance(fixed,sz)
            z=sum(p**sum(x)*(1-p)**(3-sum(x))*(q@x-sum(q)*p)**2 for x in itertools.product([0,1],repeat=3))
            self.assertAlmostEqual(z,var*p*(1-p))
if __name__=='__main__':unittest.main()
