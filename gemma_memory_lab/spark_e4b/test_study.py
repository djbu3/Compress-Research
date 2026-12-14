"""Integrity checks for the study design. No benchmark scores come from here."""
from datetime import date
import unittest

from challenge import prompts
from controlled import render
from event_math import clock,table
from ledger import owner,atomize,ledger
from evaluate import grade_inputs,decode
from select_method import ARMS,SUITES,freeze,screen


class Design(unittest.TestCase):
    def test_report_and_event(self):
        d=date(2024,3,1)
        self.assertEqual(clock(d,"Yesterday I bought it."),{date(2024,2,29)})
        self.assertEqual(clock(d,"A while ago I thought about it."),set())
        self.assertEqual(clock(d,"2 weeks ago"),{date(2024,2,16)})
        record=table([("2024-03-01","A","Yesterday."),("2024-03-11","A","2 days ago.")])
        self.assertIn("2024-02-29 to 2024-03-09 = 9 days",record)

    def test_owner(self):
        rows=[("2025-01-01","Ali","I own the red and gold pins."),
              ("2025-01-02","Alice","I sold my red pin.")]
        self.assertEqual(owner(rows,"How many does Ali own?"),rows[:1])
        self.assertEqual(owner(rows,"What did Alice do?"),rows[1:])
        self.assertEqual(owner(rows,"Did Alice meet Ali?"),rows)
        self.assertEqual(len(atomize(rows[0][2])),2)
        self.assertEqual(len(atomize("I might sell the red and gold pins.")),1)

    def test_cautious_reference(self):
        rows=[("2025-01-01","A","I planned to complete the green trail."),
              ("2025-01-02","B","I finished the yellow trail."),
              ("2025-01-03","A","I finished that trail.")]
        out=ledger(rows)
        self.assertIn("unconfirmed",out)
        self.assertIn("possible reference: green trail",out)
        self.assertNotIn("possible reference: yellow trail",out)

    def test_no_target_in_derived_input(self):
        rows=[("2025-01-01","A","I bought a map.")]
        for mode in ("plain","calendar"):
            def build(gold):
                return prompts([("private_kind",0,1,rows,"What did A buy?",gold)],mode)
            self.assertEqual(build("first"),build("second"))
            self.assertNotIn("private_kind",str(build("anything")))
        for mode in ("plain","calendar","event","atom","ledger","actor"):
            self.assertIn("map",render(rows,"What did A buy?",mode)[1])

    def test_invalid_retained(self):
        ps,ids=grade_inputs([{"question":"x"}]*2,[{"gold":"a"}]*2,
                            [{"status":"incomplete","text":"a"},{"status":"ok","text":"b"}])
        self.assertEqual(len(ps),1)
        self.assertEqual(ids,[[],[0]])
        self.assertIsNone(decode([],ids[0],False))
        self.assertIsNone(decode([{"status":"ok","text":"maybe"}],[0],False))

    def test_promotion_requires_complete_pairs(self):
        def stats(s,valid=True):
            return {k:dict(n=30,correct=s,status={"ok":30},complete=valid) for k in SUITES}
        first={k+"_0":stats(2) for k in ARMS.values()}
        first["order_0"]=stats(29,False)
        first["time_0"]=stats(16)
        self.assertEqual(set(screen(first).values()),{"time"})
        with self.assertRaises(ValueError):
            freeze(first,{"a_1":stats(12),"b_1":stats(20)})
        choice=freeze(first,{"a_1":stats(10),"b_1":stats(8),"time_1":stats(27,False)})
        self.assertEqual(set(choice["selected"].values()),{"raw"})


if __name__=="__main__":
    unittest.main()
