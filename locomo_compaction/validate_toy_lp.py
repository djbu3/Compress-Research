"""Reproduce illustrative LP/MIP arithmetic; no LLM or benchmark calls."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import linprog, milp, LinearConstraint, Bounds


def solve(label, facts, columns, expected_lp, expected_ip, supplied_dual):
    ids = list(facts)
    names = [j[0] for j in columns]
    costs = np.array([j[2] for j in columns], dtype=float)
    A = np.array([[int(i in j[1]) for j in columns] for i in ids], dtype=float)
    lp = linprog(costs, A_ub=-A, b_ub=-np.ones(len(ids)),
                 bounds=(0, None), method="highs")
    ip = milp(costs, integrality=np.ones(len(columns)),
              bounds=Bounds(np.zeros(len(columns)), np.ones(len(columns))),
              constraints=LinearConstraint(A, np.ones(len(ids)), np.inf))
    assert lp.success and ip.success, (label, lp.message, ip.message)
    assert abs(lp.fun - expected_lp) < 1e-7, (label, lp.fun)
    assert abs(ip.fun - expected_ip) < 1e-7, (label, ip.fun)
    y = np.asarray(supplied_dual, dtype=float)
    assert np.all(y >= -1e-8)
    assert np.all(A.T @ y <= costs + 1e-8), (label, A.T @ y, costs)
    assert abs(y.sum() - lp.fun) < 1e-7, (label, y.sum(), lp.fun)
    return {
        "state": label, "fact_ids": ids, "columns": [
            {"id": name, "facts": list(covered), "illustrative_cost": cost}
            for name, covered, cost in columns],
        "lp": float(lp.fun), "mip": float(ip.fun),
        "illustrative_optimal_dual": dict(zip(ids, y.tolist())),
        "solver_dual": (-lp.ineqlin.marginals).tolist(),
        "selected": [names[j] for j, x in enumerate(ip.x) if x > 0.5],
        "costs_are_measured_tokenizer_outputs": False,
    }


rows = []
c1 = [("A", "A", 12), ("B", "B", 12), ("C", "C", 8)]
rows.append(solve("S1.initial", "ABC", c1, 32, 32, [12,12,8]))
c1 += [("AB1", "AB", 17), ("A2", "A", 13)]
rows.append(solve("S1.round1", "ABC", c1, 25,25,[9,8,8]))
c1 += [("AB2", "AB", 15)]
rows.append(solve("S1.round2", "ABC", c1,23,23,[7,8,8]))
c1 += [("AB3", "AB", 16)]
rows.append(solve("S1.round3", "ABC", c1,23,23,[7,8,8]))

c2 = [("AB2", "AB",15),("C","C",8),("D","D",12),("E","E",10)]
rows.append(solve("S2.initial", "ABCDE", c2,45,45,[7,8,8,12,10]))
c2 += [("ABD1","ABD",22)]
rows.append(solve("S2.round1", "ABCDE", c2,40,40,[7,8,8,7,10]))
c2 += [("CE1","CE",14)]
rows.append(solve("S2.round2", "ABCDE", c2,36,36,[7,8,8,7,6]))
c2 += [("ABD2","ABD",20)]
rows.append(solve("S2.round3", "ABCDE", c2,34,34,[7,8,8,5,6]))

c3 = [("ABD2","ABD",20),("CE1","CE",14),("F","F",12),("G","G",12),("H","H",8)]
rows.append(solve("S3.initial", "ABCDEFGH", c3,66,66,[7,8,8,5,6,12,12,8]))
c3 += [("ABDF1","ABDF",28)]
rows.append(solve("S3.round1", "ABCDEFGH", c3,62,62,[7,8,8,5,6,8,12,8]))
c3 += [("CEG1","CEG",21)]
rows.append(solve("S3.round2", "ABCDEFGH", c3,57,57,[7,8,8,5,6,8,7,8]))
c3 += [("ABDF2","ABDF",26)]
rows.append(solve("S3.round3", "ABCDEFGH", c3,55,55,[7,8,8,5,6,6,7,8]))

c4 = [("A","A",12),("B","B",12),("C","C",10),("D","D",8),("AB","AB",15),("BC","BC",18)]
rows.append(solve("two_stage.initial", "ABCD", c4,33,33,[7,8,10,8]))
c4 += [("ABC","ABC",21)]
rows.append(solve("two_stage.final", "ABCD", c4,29,29,[7,8,6,8]))

# Degenerate dual: negative reduced cost need not lower the optimum.
rows.append(solve("degeneracy.initial", "AB", [("AB","AB",1)],1,1,[1,0]))
rows.append(solve("degeneracy.add_A", "AB", [("AB","AB",1),("A","A",0.5)],1,1,[0,1]))
# Positive reduced cost column can improve the integer solution.
pairs = [("AB","AB",10),("BC","BC",10),("AC","AC",10)]
rows.append(solve("integrality.initial", "ABC", pairs,15,20,[5,5,5]))
rows.append(solve("integrality.add_ABC", "ABC", pairs+[("ABC","ABC",16)],15,16,[5,5,5]))

out = Path(__file__).with_name("toy_lp_validation.json")
out.write_text(json.dumps({"description":"Illustrative costs, real solver checks; not LoCoMo results", "states":rows}, indent=2), encoding="utf-8")
for row in rows:
    print(f"{row['state']}: LP={row['lp']:g}, MIP={row['mip']:g}, selected={','.join(row['selected'])}")
print(f"PASS: {len(rows)} states; LP/MIP feasibility, supplied dual feasibility, and strong duality checked.")
