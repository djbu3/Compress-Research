"""Round-robin order for a scalar lexical ranker. These functions consume retained records only."""
from collections import defaultdict

def round_robin(order,sessions):
    """Stable grouping by within-session hit index, traversing sorted results only once."""
    counters=defaultdict(int)
    layers=[]
    for i in order:
        s=sessions[i]
        layer=counters[s]
        if layer==len(layers):layers.append([])
        layers[layer].append(i)
        counters[s]+=1
    return [i for vs in layers for i in vs]

def deploy(payload,question):
    """Byte-only independent reference implementation. No original IDs or empty groups are required."""
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from pointwise import pointwise
    from rank import features
    texts=[];sid=[];offset=0;group=-1
    while offset<len(payload):
        start=offset
        while payload[offset:offset+1].isdigit():offset+=1
        assert payload[offset] in (58,59)
        if payload[offset]==58:group+=1
        assert group>=0
        n=int(payload[start:offset]);offset+=1
        texts.append(payload[offset:offset+n].decode());offset+=n
        sid.append(group)
    assert offset==len(payload)
    scalar=pointwise(*features(texts,question)).tolist()
    rel=round_robin(scalar,sid)
    return [texts[i] for i in scalar],[texts[i] for i in rel]
