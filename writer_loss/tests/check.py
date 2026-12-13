from views import *
from preserve import *
import unittest
class Test(unittest.TestCase):
    def test_update(self):
        s=read('data/real.json')[0]
        for k in ['E1','short','novel','E0','AtomExtra']:
            a=update('',s,k,50)
            self.assertLessEqual(a[-1],a[-2])
            self.assertEqual(a,update('',s,k,50))
            self.assertEqual(memory.tokens(a[0]),memory.tokens(memory.pack(s['event']))+a[-1])
    def test_conflicts(self):
        paths=[[0,1],[2]]
        self.assertEqual(judge.grade(paths,{0:(0,4),1:(0,4),2:(3,4)},0)[0],'E')
        self.assertEqual(judge.grade(paths,{0:(0,4),1:(0,0),2:(3,4)},0)[0],'C')
        self.assertEqual(judge.grade(paths,{0:(0,4),1:(0,0),2:(3,4)},3)[0],'E')
    def test_prefix(self):
        for h in TEST:
            for k in ['E0','Atomic','Raw','Joint','E1-50']:
                tr=trace(h,k);s=''
                for row in tr:
                    self.assertEqual(sha(s),row['prior']);s+=row['delta'];self.assertEqual(sha(s),row['sha'])
                self.assertEqual(tr[-1]['tokens'],memory.tokens(s))
    def test_unchanged(self):
        for k,expected in [('E0',64.98403),('Raw',99.54457),('Atomic',80.13759),('Joint',85.17)]:
            data=[gzread(f'out/dense/{h}/{k}.gz')[0][0] for h in TEST]
            self.assertAlmostEqual(avg(data,'full'),expected,places=2)
    def test_forecast(self):
        s=read('data/real.json')[5]
        t=dict(s,event=[])
        self.assertTrue(np.array_equal(matrix(features(s),True),matrix(features(t),True)))
        self.assertFalse(np.array_equal(matrix(features(s),False),matrix(features(t),False)))
if __name__=='__main__':unittest.main()
