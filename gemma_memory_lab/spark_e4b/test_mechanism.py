"""Design invariants and malformed-response checks. No performance estimates."""
import dataclasses
import unittest
from execute import execute,extract
from mechanism import generate, SYSTEM
from mechanism_score import kind
from scope_test import make,inputs
from setscope import generate as sets,inputs as set_inputs
from setscope_score import execute as complement
from natural_counts import LIST,NUMBER
from prepare_protocol import PREAMBLE
from warning_rule import flag,describe


def reply(text):
    return {"text":text,"status":"ok"}


class Contracts(unittest.TestCase):
    def test_counterfactual_identification(self):
        for case in generate():
            if case.overlap!="clean" and case.task=="balance":
                for value,label in [(case.target,"correct"),(case.foil,"substitution"),
                                    (case.target+case.foil,"both"),(0,"neither")]:
                    self.assertEqual(kind(case,case.initial-value),label)

    def test_provenance(self):
        trials=make()
        fake=[dataclasses.replace(c,applies=(),axis="private",overlap="private",
                                  initial=-1,amounts=(),ids=()) for c in trials]
        self.assertEqual(inputs(trials),inputs(fake))
        for c in trials:
            source=c.prompts["balance"][1].rsplit("\n",1)[0]
            self.assertEqual(extract(source),(c.initial,dict(zip(c.ids,c.amounts,strict=True))))
        worlds=sets()
        altered=[dataclasses.replace(c,moved=frozenset({"private"}),axis="private",
                                     overlap="private",names=()) for c in worlds]
        self.assertEqual(set_inputs(worlds),set_inputs(altered))

    def test_stop_rules(self):
        rules={}
        exec(PREAMBLE,rules)
        forbidden=rules["forbidden"]
        for system in [LIST,NUMBER,"Give the correct number."]:
            self.assertEqual(forbidden(system),[])
        self.assertTrue(set(forbidden(SYSTEM)).isdisjoint("1234567890.* !"))
        for c in make():
            for m,(s,user) in c.prompts.items():
                valid="YESNO" if m in ("first","second") else (
                    "NONE, "+"".join(c.ids) if m=="ids" else "0123456789")
                self.assertTrue(set(forbidden(s)).isdisjoint(valid+valid.lower()))
        for c in sets():
            for m,(s,user) in c.prompts.items():
                valid="YESNO" if m in ("first","second") else "NONE, "+"".join(c.names)
                self.assertTrue(set(forbidden(s)).isdisjoint(valid+valid.lower()))

    def test_invalid_intermediate(self):
        c=make()[0]
        src=c.prompts["balance"][1].rsplit("\n",1)[0]
        values={k:reply("0") for k in c.prompts}
        for invalid in ["", "P", "NONE NONE", c.ids[0]+","+c.ids[0]]:
            values["ids"]=reply(invalid)
            self.assertIsNone(execute(src,values)["ids"])
        values["ids"]=reply("NONE")
        self.assertEqual(execute(src,values)["ids"],c.initial)
        values["first"]=reply("NO")
        values["second"]=reply("YES")
        self.assertEqual(execute(src,values)["binary"],c.initial-c.amounts[1])
        obj=sets()[0]
        src=obj.prompts["state"][1].rsplit("\n",1)[0]
        v={k:reply("malformed") for k in obj.prompts}
        self.assertIsNone(complement(src,v)["complement"])
        v["action"]=reply(obj.names[1])
        self.assertEqual(complement(src,v)["complement"],frozenset([obj.names[0]]))

    def test_warning(self):
        self.assertTrue(flag(None,None))
        self.assertFalse(flag(0,0))
        self.assertFalse(flag(frozenset(),frozenset()))
        rows=[(0,1,2,1),(0,1,1,0),(1,1,1,0),(1,None,2,1)]
        perfect=describe(rows)
        self.assertEqual(perfect["auc"],1)
        self.assertEqual(perfect["ci95_pp"],[100,100])
        self.assertIsNone(describe([])["auc"])


if __name__=="__main__":
    unittest.main()
