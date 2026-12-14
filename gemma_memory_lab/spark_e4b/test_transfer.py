"""Algebraic and data-separation checks, independent of any reported inference score."""
from dataclasses import replace
from itertools import product
import unittest

from operation import plan,execute
from operation_score import fit,predict
from natural_ops import parse
from parcel import plan as parcels
from polarity import plan as polarities
from pair_score import summarize


class Transfer(unittest.TestCase):
    def test_operation_factorial(self):
        for generator in (plan,polarities):
            cases=generator()[0]
            for i in range(0,len(cases),4):
                values=cases[i:i+4]
                self.assertEqual(len({c.block for c in values}),1)
                self.assertEqual({(c.first if hasattr(c,"first") else c.initial,c.toggle) for c in values},
                                 set(product([0,1],repeat=2)))
        for i,t,x,z in product(range(2),repeat=4):
            self.assertEqual(execute(i,t)!=execute(x,z),(i!=x)!=(t!=z))
        self.assertIsNone(execute(None,0))

    def test_forecast_no_labels(self):
        worlds,order,prompts=plan()
        reads=[(c,dict(initial=1,action=0,state=0)) for c in worlds]
        alt=[(replace(c,first=1-c.first,toggle=1-c.toggle),{}) if c.split=="test" else (c,v)
             for c,v in reads]
        self.assertEqual(fit(reads),fit(alt))
        frozen=fit(reads)
        self.assertEqual(predict(frozen,dict(initial=1,action=0,state=0)),
                         predict(frozen,dict(initial=1,action=0,state=1)))

    def test_retained_history(self):
        worlds,_=parcels()
        for c in worlds:
            full=c.queries["history","set"][1].splitlines()[:-1]
            tags=c.queries["marked","set"][1].splitlines()[:-1]
            short=c.queries["current","set"][1].splitlines()[:-1]
            self.assertEqual(full,[x.split(". ",1)[1] for x in tags])
            self.assertEqual(short,[x.split(". ",1)[1]for x in tags if x.startswith("Current. ")])
            self.assertEqual(len(short),6)

    def test_calendar(self):
        def sample(t):
            return {"text":t,"status":"ok"}
        self.assertEqual(parse([sample("2024-02-28"),sample("2024-03-01")]),("executed","2 days"))
        self.assertEqual(parse([sample("2024-03-01, 2024-02-28")]),("reversed",None))
        self.assertEqual(parse([sample("2023-02-29"),sample("2024-02-29")]),("invalid",None))
        self.assertEqual(parse([sample("UNKNOWN")]),("unknown",None))
        self.assertEqual(parse([dict(status="incomplete")]),("failed",None))

    def test_exact_items(self):
        x=summarize({"base":[1,-1,-1,1],"ce":[1,-1,-1,0],"paired":[1,-1,-1,-1]},[1,0,0,1],1)
        self.assertEqual(x["scores"]["ce"]["ties"],1)
        self.assertEqual(x["paired"]["paired-base/state"]["losses"],1)


if __name__=="__main__":
    unittest.main()
