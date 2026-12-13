"""Synthetic state fixtures only. No live chain or API use."""
import tempfile, json, unittest, csv
from pathlib import Path
from types import SimpleNamespace as NS
import blind

class PacketTests(unittest.TestCase):
    def test_dedup_prefix_and_denominators(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            for arm in ('zzz','yyy'):
                for j,m in enumerate(['one\n','one\n','one\ntwo\nthree\nfour\nfive\n'],1):
                    blind.save(d/'conv-41'/(arm+'_B')/f'{j:03}.json',dict(memory=m))
            p=d/'audit'
            args=NS(folder=d,cohort='pilot',arms='zzz,yyy',tracks='B',convs=None,out=p,conv='conv-41')
            blind.make(args)
            c=p/'public'/'conv-41'
            states=blind.read(c/'states.json');targets=blind.read(c/'targets.json')
            self.assertEqual(len(states),2)
            self.assertNotIn('zzz',str(states))
            labels=blind.read(p/'labels'/'conv-41.json')
            for s,state in states.items():
                labels['states'][s]='E'+'A'*(state['n']-1)
                labels['spans'][s]=[1]
            self.assertEqual(len(labels['claims']),4)
            for q in labels['claims']:labels['claims'][q]=['X','','','fixture']
            (p/'labels'/'conv-41.json').write_text(json.dumps(labels))
            blind.check(args);blind.score(args)
            with (p/'fact_audit.csv').open() as f:rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),2*sum(4-t['session'] for t in targets))
            self.assertEqual(sum(x['prior_positive']=='1' for x in rows),4)
            self.assertEqual(sum(x['new']=='1' for x in rows),2*len(targets))
            with (p/'claim_audit.csv').open() as f:claims=list(csv.DictReader(f))
            self.assertEqual(len(claims),8)
            labels['spans'][s]=[1000]
            with self.assertRaises(ValueError):blind.decoded(states,labels)
    def test_appearance_strata(self):
        ordered={str(x):x for x in range(1,31)}
        sample=blind.short_claims('demo','\n'.join(ordered),range(30),ordered)
        self.assertEqual(len(sample),4)
        self.assertEqual({k for i,k in sample},{0,1,2})
        self.assertEqual(len({i for i,k in sample}),4)
        self.assertFalse(blind.short_claims('empty','',range(30),{}))
if __name__=='__main__':unittest.main()
