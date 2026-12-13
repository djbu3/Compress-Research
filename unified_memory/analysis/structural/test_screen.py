"""Round-trip and violation checks, including strings without exact source matches."""
import unittest
from screen import *
from intervals import test
from bindings import views
class Checks(unittest.TestCase):
    def test_varint(self):
        for i in [0,1,127,128,255,256,123456789012345]:
            q=Cursor(ui(i));self.assertEqual(q.num(),i);self.assertEqual(q.pos,len(q.b))
    def test_edge_cases(self):
        h=['U가나다 🐳', 'A\x00\x01xx\n!','U\x010\x011','U','A','Utest']*23
        r=[[[1,2,130],'🍏','a','가나다','tag'],[[1,130],'🍏','a','\0','tag'],
           [[137],'🍏','a','b','!']]
        for m in SCHEMA:
            for c in ['plain','z','br']:
                for hh,rr in [(h,r),([],[])]:
                    k,H,R=decode(encode(m,hh,rr,c))
                    self.assertEqual(k,m)
                    self.assertEqual(H,hh if m=='source' or m.startswith('both_') else None)
                    self.assertEqual(R,rr if m!='source' else None)
    def test_pair_failure(self):
        seq=['000','100','110','111','011']
        H={t:{f:{v} for f,v in zip('abc',s)} for t,s in enumerate(seq)}
        bad=test(H)[1]
        self.assertEqual(len(bad),1)
        self.assertEqual(dict(bad[0]),dict(zip('abc','010')))
    def test_current_group(self):
        obs=[[[0],'x','food','pear','old'],[[0],'x','food','plum','new'],
             [[1],'x','day','Mon','open'],[[2],'x','food','apple','new']]
        v=views(obs,'carry',False)['x']
        self.assertEqual(v[1]['food'],{'pear','plum'})
        self.assertEqual(v[2],dict(day={'Mon'},food={'apple'}))
if __name__=='__main__':unittest.main()
