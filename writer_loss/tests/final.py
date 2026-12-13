"""Integrity checks on the complete cached experiment."""
from views import *
from preserve import policies,tag,models,choose
from codec import restore,snapshot_bytes
import unittest,search
class TestEnd(unittest.TestCase):
    def test_graph(self):
        from learn import syn,labels
        for k,n in [('seed',1674),('transfer',833),('control',832),('adaptive',848)]:
            self.assertEqual(len(labels(k,'fact')),n)
            src=read(f'gpu/sources/conv-{k}.json');jobs=read(f'gpu/jobs/{k}.json')
            for s,t,z in zip(src,jobs,syn(k),strict=True):
                self.assertEqual(set(s),{'session','turns','date'})
                self.assertEqual(t['event'],z['event'])
                self.assertEqual(t['facts'],z['facts'])
                self.assertEqual(t['turns'],[])
    def test_train(self):
        from learn import train_rows
        a=train_rows('dev')
        b=train_rows('test')
        self.assertEqual(len(a),788);self.assertEqual(len(b),4431)
        self.assertFalse({t['h'] for t in a}&{t['h'] for t in b})
        self.assertTrue(all(t['h'] in DEV for t in a))
        self.assertEqual(models('E3')['n'],len(a))
        self.assertEqual(models('E5')['n'],models('E5R')['n'])
        self.assertEqual(models('E5')['n'],788+2592+1296)
    def test_controls(self):
        checks={'E0':(5711.43,64.984,47.278),'Atomic':(10495,80.138,54.592),'Raw':(19217,99.545,63.077)}
        for k,(t,y,b) in checks.items():
            z=[gzread(f'out/pair/{h}/{k}.gz')[0][0] for h in TEST]
            self.assertEqual(sum(r['n'] for r in z),1001)
            self.assertAlmostEqual(avg(z,'tokens'),t,delta=1)
            self.assertAlmostEqual(avg(z,'full'),y,delta=.01)
            self.assertAlmostEqual(avg(z,'b256'),b,delta=.03)
    def test_pair(self):
        for h in TEST:
            for m,r in policies('all'):
                k=tag(m,r)
                dense=gzread(f'out/dense/{h}/{k}.gz')
                pair=gzread(f'out/pair/{h}/{k}.gz')
                for a,b in zip(dense[1:],pair[1:],strict=True):
                    self.assertEqual(a[:4],b[:4]);self.assertEqual(a[4][0],b[4][0])
                    for v,c in zip(b[7][5:],B,strict=True):self.assertLessEqual(v,c)
                    self.assertEqual(len(b[-1]),len(set(b[-1])))
                self.assertEqual(pair[0][0]['keys'],0)
    def test_streams(self):
        for h in TEST:
            for m,r in policies('all'):
                k=tag(m,r);tr=trace(h,k);state=''
                for row in tr:
                    self.assertEqual(sha(state),row['prior']);state+=row['delta']
                    self.assertEqual(sha(state),row['sha'])
                    self.assertTrue(row['allowance'] is None or row['spent']<=row['allowance'])
                    if r>0:
                        self.assertEqual(row['allowance'],(memory.tokens(row['delta'])-row['spent'])*r//100)
                blob=snapshot_bytes(state)
                self.assertEqual(restore(blob)[0],state)
                self.assertEqual(tr[-1]['packed'],len(blob))
                self.assertEqual(memory.tokens(state),tr[-1]['tokens'])
    def test_separation(self):
        for s in read('data/real.json')[:4]:
            a={k:v for k,v in s.items() if k!='atom'}
            for m in ('E1','E3','Pre','Graph','E4','E5','E5R','Pre5','Long','MassRisk'):
                self.assertEqual(choose(s,m,50),choose(a,m,50))
if __name__=='__main__':unittest.main()
