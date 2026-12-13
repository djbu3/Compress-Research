import unittest
from stream import *
class Controls(unittest.TestCase):
    def state(self,m,h):
        b=start(m,{},['x']*len(h))
        for i,H in enumerate(h):
            for v in H:b=observe(m,b,i,list(v))
        return b
    def test_changed_relationship(self):
        now=['zzzz'];A=[['0a10','1b10']+now,['0b10','1a10']+now];B=A[::-1]
        q={0:'0',1:'a'}
        for m in METHODS:
            a,b=[self.state(m,t) for t in [A,B]]
            if m in ['fields','latest']:
                self.assertEqual(a,b)
                self.assertEqual(match(m,a,q),[0,1] if m=='fields' else [])
            else:
                self.assertEqual(match(m,a,q),[0]);self.assertEqual(match(m,b,q),[1])
    def test_parity(self):
        pools=[[u+'p' for u in ['000','011','101','110']]+['zzzz'],[u+'p' for u in ['001','010','100','111']]+['zzzz']]
        for m in METHODS:
            a,b=[self.state(m,[x]) for x in pools]
            if m in ['pair','fields','latest']:self.assertEqual(a,b)
            else:self.assertNotEqual(match(m,a,{0:'0',1:'0',2:'0'}),match(m,b,{0:'0',1:'0',2:'0'}))
    def test_ordinal(self):
        a=['0000','1111','2222'];b=['1111','0000','2222']
        for m in METHODS:
            x,y=[self.state(m,[v]) for v in (a,b)]
            if m in ['ordered','atom','delta','log']:self.assertNotEqual(x,y)
            else:self.assertEqual([match(m,z,{0:'0'}) for z in (x,y)],[[0],[0]] if m!='latest' else [[],[]])
    def test_null_and_ambiguous(self):
        for m in METHODS:
            a=self.state(m,[['0000'],['0000']])
            for x in '02':self.assertEqual(act(m,a,({0:x},1,'8'))[0],a)
    def test_updates(self):
        for f in ['local','churn']:simulate(f,120)
if __name__=='__main__':unittest.main()
