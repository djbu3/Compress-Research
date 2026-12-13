"""Frozen rule. Scores in [0,1]. Paired history means including both wordings when available."""
import numpy as np
def effect(x):
    z=np.array(x,dtype=float);mu=float(z.mean())
    se=float(z.std(ddof=1)/np.sqrt(len(z))) if len(z)>1 else 0.
    return dict(diff=mu,se=se,z=(mu/se if se>1e-10 else (0 if abs(mu)<1e-10 else float(np.sign(mu)*999))))
def gate(delta,conditions,stage,metric='b80',fair=True):
    e=effect(delta)
    # Screens are directional. A result at another cost or on an isolation metric is diagnostic only.
    lead=e['diff']>=.02-1e-8 and min(conditions)>=-.01-1e-8
    if stage=='rep':lead &= e['z']>2 and min(conditions)>0
    if stage=='final':lead &= e['z']>2 and min(conditions)>0 and fair and metric=='b80'
    return bool(lead)
def final_winner(r,refs):
    # Separate closed-grammar and free text claims.
    return all(gate(d,c,'final',fair=f) for d,c,f in refs) and len(refs)>0
