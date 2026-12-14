"""Verify counterfactual targets, forecast separation, and private training split."""
from collections import Counter
import unittest

from transport_score import distance,probe,forecast
from pivotal import plan,variants,outcomes,completions
from pivotal_score import robust
from exchange import plan as trade
from discovery import plan as stories,grounded
from localize import index
from resolve_events import labels as roles
from readout import labels,generate
from readout_score import win,choose
from transport import ARMS


def reply(s):
    return {"status":"ok","text":s}


class Reliability(unittest.TestCase):
    def test_invalid_prefix(self):
        from prepare_pivotal import forbidden,PEOPLE
        for name in (*PEOPLE,"UNKNOWN"):
            for s in (name,name.lower(),name.upper()):
                self.assertFalse(set(forbidden())&set(s+" .**\n"))

    def test_gap(self):
        for w in plan()[0]:
            truth=outcomes(w)
            text=variants(w)
            self.assertEqual(Counter(text["ordinary"]),Counter(text["swapped"]))
            for k in ("direct","remote"):
                yes,no=completions(text[k+"_gap"])
                self.assertEqual((yes,no),(text["ordinary"],text[k+"_no"]))
                for task,expected in truth[k+"_gap"].items():
                    self.assertEqual(robust(truth["ordinary"][task],truth[k+"_no"][task]),expected)
                    self.assertEqual(expected=="UNKNOWN",
                         (k,task) in (("direct","previous"),("remote","state")))
        self.assertIsNone(robust("UNKNOWN","NAME"))
        self.assertIsNone(robust("NAME",None))

    def test_exchange(self):
        for w in trade()[0]:
            chron=w.views()["chrono"]
            self.assertEqual(list(reversed(w.views()["first"])),w.views()["last"])
            self.assertEqual(Counter(w.views()["first"]),Counter(chron))
            self.assertEqual(len(set(w.truth().values())|{w.person}),4)
            # Reverse path through the swap sequence agrees with forward execution.
            node=w.person
            for rnd in w.rounds[::-1]:
                node=next(a if b==node else b for a,b in rnd if node in (a,b))
            self.assertEqual(node,w.truth()["state"])

    def test_inventory(self):
        for c in stories()[0]:
            self.assertEqual(set(c.registry),grounded(c.messages))
            self.assertEqual(set(index(c.messages)),set(c.registry))
            for k,(kind,n) in roles(c).items():
                self.assertEqual(n if kind=="positive" else 0,c.weight[k])

    def test_warning(self):
        p,q=reply("AB ab"),reply("ab cc")
        self.assertEqual(distance(p,q),.5)
        self.assertEqual(distance(q,p),.5)
        self.assertEqual(distance({"status":"failed"},q),1.)
        obj=dict(sessions=4)
        first=probe(obj,p,q,p)
        self.assertEqual(first,probe(dict(obj,gold="no",chrono=q),p,q,p))
        rows=[first,probe(obj,p,reply("c"),p)]*3
        a=forecast(rows,["X"]*6,[0,1]*3,[0,1],[2,3,4,5])
        b=forecast(rows,["X"]*6,[0,1]+[1,0]*2,[0,1],[2,3,4,5])
        self.assertEqual(a["order"]["rates"],b["order"]["rates"])
        self.assertEqual(a["order"]["auc"],1.)
        self.assertEqual(b["order"]["auc"],0.)
        self.assertIsNone(a["order"]["vs_pooled"]["ci95"])

    def test_source_position(self):
        from source_position import effect
        inputs=["Mira bought berries.","The sports team moved.","Evan likes apples."]
        self.assertEqual(effect(inputs,"Which fruit?", "Apples","Berries")["pull"],1)
        self.assertEqual(effect(inputs,"Which fruit?", "Apples","Apples")["pull"],0)
        self.assertFalse(effect(inputs,"Mira or Evan?", "Mira","Evan")["any"])

    def test_readout(self):
        data=[dict(question="q",split=g) for g in ("fit","test")]
        scores={k:[1,0] for k in ARMS}
        self.assertEqual(labels(data,scores),[[1]*4])
        self.assertEqual(labels(data,{k:[1,1] for k in ARMS}),[[1]*4])
        outputs={k:[reply("one"),reply("two")] for k in ARMS}
        self.assertEqual(generate(data,outputs),generate([dict(r,gold="hidden") for r in data],outputs))
        self.assertEqual(choose([1,1,1,1]),0)
        self.assertEqual(win([3,3,3,3],[1,0,1,0]),.5)
        self.assertEqual(win([4,2,2,3],[1,0,0,1]),1.)
        self.assertIsNone(win([0,1],[0,0]))


if __name__=="__main__":
    unittest.main()
