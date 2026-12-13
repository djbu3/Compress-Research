from build import *
from revise import *
import unittest
class Checks(unittest.TestCase):
    def test_headers(self):
        S=rows('data/native/provenance.csv')+rows('data/ambiguity/provenance.csv')+rows('data/transfer/source.csv')
        O=rows('data/native/old.csv')
        self.assertEqual(len(set(x['conversation_id'] for x in S+O)),82)
        self.assertEqual(len(histories()),58)
        self.assertEqual(len(read('queries.json')),108)
        self.assertFalse(any(set(z)!={'turn','history'} for z in read('queries.json').values()))
    def test_storage(self):
        P=read('results/packets.json.gz');H=histories()
        for h,p in P.items():
            joint=bytes.fromhex(p['joint'])
            raw,f=unpack(joint)[1]
            self.assertEqual(restore(raw),H[h])
            R=expand(f);self.assertEqual(R,unpack(bytes.fromhex(p['delta']))[1])
            self.assertEqual(snapshots(R),unpack(bytes.fromhex(p['version']))[1])
            for k in ['factor','delta','joint','joint_plain']:
                for v in ['versions','graph','atomv']:self.assertEqual(render(R,v),decode(bytes.fromhex(p[k]))[v])
            s=None
            for j,turn in enumerate(H[h]):s=ingest(s,[turn],[x for x in R if x[0][-1]==j])
            self.assertEqual(s,joint)
    def test_contexts(self):
        Q=read('queries.json');X=read('contexts.json');L=read('lookup.json')
        seen=set()
        for i,m in L.items():
            self.assertEqual(len(m),15)
            for name,key in m.items():
                u=X[key];self.assertEqual(unique(u),key);seen.add(key)
                self.assertTrue(u.endswith('\nNew request\n'+Q[i]['turn']))
                if name.endswith('_ce') or name in ['raw_bm','route','recent','event_route']:
                    self.assertLessEqual(cost(u.removeprefix('Earlier memory\n').rsplit('\nNew request\n',1)[0].encode()),192)
        self.assertEqual(set(X),seen)
    def test_chains(self):
        state=pack('R',['Uask red','Uask blue']);s=state
        for answer in ['EDIT|red|black|0','EDIT|blue|white|1','EDIT|black|yellow|0']:
            s,status=commit(s,response(answer),'[0] [1]','demo');self.assertEqual(status,'commit')
        self.assertEqual(replay(s),(state,[([1],'blue','white'),([0],'black','yellow')]))
        for a in ['ASK|–|–|0,1','EDIT|black|red|98','MISS|-|-|-','bad','EDIT|-|red|0']:
            self.assertEqual(commit(s,response(a),'[0] [1]','demo')[0],s)
    def test_stale(self):
        b=pack('R',['Utest'])
        for z in ['EDIT|A|B|0','EDIT|B|C|0']:
            b,s=commit(b,response(z),'[0]','demo');self.assertEqual(s,'commit')
        x,s=commit(b,response('EDIT|B|D|0'),'[0]','demo')
        self.assertEqual(s,'stale');self.assertEqual(x,b)
        self.assertEqual(replay(x)[1],[([0],'B','C')])
    def test_large(self):
        h=['long string '*40000]
        self.assertEqual(unpack(pack('R',h)),('R',h))
    def test_binding_counterexample(self):
        H=[['Ash','8','open'],['Oak','8','held'],['Ash','1','held']]
        false=['Ash','8','held']
        self.assertNotIn(false,H)
        self.assertTrue(all(any(x[i]==false[i] and x[j]==false[j] for x in H) for i,j in [(0,1),(1,2),(0,2)]))
    def test_codec(self):
        for codec in ['br','z','plain']:
            x=['서울','25.5%','negation','cats',1]
            self.assertEqual(('Q',x),unpack(pack('Q',x,codec)))
    def test_future_boundary(self):
        a=read('results/write.json.gz');p=read('prompts.json')
        for k,x in a.items():
            mode,h=k.split('/')
            payload=read('inputs.json')[h]
            self.assertEqual(x['prompt'].split('<|im_start|>user\n')[1].split('<|im_end|>')[0],payload)
            self.assertIn(p[mode],x['prompt'])
if __name__=='__main__':unittest.main()
