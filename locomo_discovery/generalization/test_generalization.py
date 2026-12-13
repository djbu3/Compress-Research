import copy
import io
import json
import math
import tempfile
import unittest
from pathlib import Path
from tokenizers import Tokenizer
from projection import project,binary_json,read_case,TOKENIZER,TOKENIZER_SHA,verify
from retriever import Corpus,BM25,prefix_trace,prior_groups,records,terms,windows,pieces
from retriever import transfer
from score import metrics
class Tests(unittest.TestCase):
    def test_transfer(self):
        h=[('d',[('user','alpha'),('assistant','xx'),('user','a')]), ('d',[('assistant','yy')])]
        rows=list(records(h,'turn',self.tok))
        self.assertEqual(transfer(rows,[1,2,3,100]),[2.3,3.95,4.3,100])
        self.assertEqual(transfer(rows,[1,2,3,100],True),[1,2.65,4.3,100])
        self.assertEqual(transfer(rows,[0,0,0,100]),[0,0,0,100])
    def test_score(self):
        loc=[[2,1,0,2],[3,0,0,1],[2,1,1,2],[4,3,0,1]]
        gold={2,3}
        marked={(2,1),(3,0)}
        self.assertEqual(metrics(loc,1,gold,marked)['partial'],.5)
        self.assertEqual(metrics(loc,2,gold,marked)['marked_all'],0)
        self.assertEqual(metrics(loc,2,gold,marked)['all'],1)
        self.assertEqual(metrics(loc,3,gold,marked)['marked_all'],1)
        self.assertEqual(metrics(loc,0,gold,marked)['empty'],1)
        self.assertEqual(metrics(loc,4,gold,marked)['joint'],1)
    @classmethod
    def setUpClass(cls):
        verify(TOKENIZER,TOKENIZER_SHA)
        cls.tok=Tokenizer.from_file(str(TOKENIZER))
    def test_projection(self):
        row=dict(question_id='SECRET',answer='SECRET',answer_session_ids=['SECRET'],
                 haystack_session_ids=['SECRET'],question='only query',haystack_dates=['date'],
                 haystack_sessions=[[dict(has_answer=True,content='abc',role='user')]])
        clean=project(row)
        row['answer_session_ids']=[]
        row['haystack_sessions'][0][0]['has_answer']=False
        self.assertEqual(clean,project(row))
        self.assertNotIn('SECRET',repr(clean))
        self.assertNotIn('only query',repr(clean[0]))
    def test_spans(self):
        cases=[dict(haystack_dates=['date'],haystack_sessions=[[dict(role='user',content='é한국어 '+str(i))]],question='東京') for i in range(5)]
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'u.json'
            path.write_text(json.dumps(cases,ensure_ascii=False,indent=2))
            with path.open('rb') as f:
                for i,(start,size,row) in enumerate(binary_json(path,13)):
                    self.assertEqual(cases[i],row)
                    self.assertEqual(read_case(f,dict(start=start,size=size)),project(row))
            self.assertEqual(i,4)
    def test_windows(self):
        h=[('date',[('user','abc'),('assistant','xyz'),('user','123')]),('date',[('assistant','孤')])]
        rows=list(records(h,'turn',self.tok))
        self.assertEqual(list(windows(rows)),[(0,1),(1,2),(3,)])
        self.assertEqual(list(prior_groups(rows)),[(0,),(0,1),(2,),(3,)])
        db=Corpus(rows)
        self.assertEqual(db.rank('BM25','xyz')[0],[1,0,2,3])
        self.assertEqual(db.rank('Prior','xyz')[0],[0,1,2,3])
        self.assertEqual(db.rank('Window','xyz')[0],[0,1,2,3])
        self.assertEqual(db.rank('Recent','xyz')[0],[3,2,1,0])
        self.assertEqual(db.single.score('xYZ xyz'),db.single.score('xyz'))
        self.assertAlmostEqual(db.single.idfs['xyz'],math.log(1+3.5/1.5))
        self.assertEqual(terms('a_B-2!foo.'),['a','b','2','foo'])
    def test_lossless(self):
        for t in ('','한글 👨‍👨‍👧‍👧 /日本語\n'*150,'abcd 💡 🐚 内'*400,'   '*5000,'\n\r\t'*400,'<|endoftext|>'*250):
            p=pieces(t,self.tok)
            self.assertEqual(''.join(p),t)
            self.assertTrue(all(len(self.tok.encode(z,add_special_tokens=False).ids)<=96 for z in p))
    def test_prefix(self):
        h=[('2023/05/23 (Tue) 11:48',[('user','long '*3000),('assistant','short')])]
        rows=list(records(h,'turn',self.tok))
        result=prefix_trace(rows,[0,1],self.tok)['points']
        self.assertEqual(result['t1000'],[0,0])
        self.assertEqual(result['k20'][0],2)
        rows=list(records(h,'chunk96',self.tok))
        points=prefix_trace(rows,list(range(len(rows))),self.tok)['points']
        for name,(count,cost) in points.items():
            text=''.join(r.text for r in rows[:count])
            self.assertEqual(len(self.tok.encode(text,add_special_tokens=False).ids),cost)
            if name.startswith('t'):
                cap=int(name[1:])
                self.assertLessEqual(cost,cap)
                self.assertGreater(len(self.tok.encode(text+rows[count].text,add_special_tokens=False).ids),cap)
if __name__=='__main__':unittest.main()
