"""Verifies data relationships, not only file checksums."""
from envstudy import *
import unittest
def readcsv(path):
    with open(path,newline='') as f:
        return list(csv.DictReader(f))
class Invariants(unittest.TestCase):
    def test_storage(self):
        for phase,total in [('hold',7*3*9*4*3*2),('thin',7*2*4*2*12*2)]:
            rows=readcsv(f'tables/{phase}/by_history.csv')
            self.assertEqual(len(rows),total)
            for v in rows:
                self.assertLessEqual(int(v['tokens']),int(v['cap']))
                self.assertEqual(int(v['body'])+int(v['key']),int(v['deploy']))
                self.assertEqual(int(v['key']),int(v['rows'])*(0 if v['ranker']=='bm25' else 768))
        for v in readcsv('tables/loss_mean.csv'):
            self.assertAlmostEqual(sum(float(v[k]) for k in ['writer_absent','admission_failure','earlier_only','present']),100)
    def test_reliability(self):
        t=readcsv('tables/boolean_summary.csv')
        for r in readcsv('tables/test/survival.csv'):
            if r['method']!='session' or r['p']!='0.5':continue
            for v in t:
                if v['arm']==r['arm'] and v['cut']=='full' and v['scope']=='all':
                    self.assertAlmostEqual(float(v['mean']),float(r['mean']))
                    self.assertEqual(int(v['cases']),1001)
        for v in readcsv('tables/hotpot_summary.csv'):
            if v['survival']:self.assertAlmostEqual(sum(float(v[k]) for k in ('survival','background','forced')),float(v['diff']))
        self.assertEqual(sum(len(gzrows(p)) for p in Path('tables/hotpot').glob('*.gz')),7405)
    def test_ce(self):
        n=0
        for h in TEST:
            path=Path(f'ce/jobs/{h}.gz')
            with np.load(f'ce/score/{h}.npz') as a:
                self.assertEqual(str(a['sha']),sha(path.read_bytes()))
                self.assertTrue(np.isfinite(a['y']).all());n+=len(a['y'])
        self.assertEqual(n,971352)
        self.assertEqual(len(readcsv('tables/ce_queries.csv')),39039)
        for r in readcsv('tables/ce_account.csv'):
            self.assertAlmostEqual(float(r['pair'])-float(r['one']),float(r['rescue'])-float(r['harm'])+float(r['exception']))
        self.assertEqual(sum(int(r['diff']) for r in readcsv('tables/reader.csv')[:-1]),7)
if __name__=='__main__':unittest.main()
