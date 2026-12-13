from memory import *
import random
def main():
    queries=read('queries.json');key=read('data/reference.json')
    P=read('results/packets.json.gz');rng=random.Random(810)
    lookup={}
    for prefix in 'nta':
        subset=[]
        for h,x in P.items():
            if h[0]!=prefix:continue
            d=decode(bytes.fromhex(x['joint']))|decode(bytes.fromhex(x['event']))|decode(bytes.fromhex(x['atom']))
            v=['event','atom','versions','atomv'];rng.shuffle(v)
            code=dict(zip('ABCD',v));lookup[h]=code
            tasks=[dict(id=i,turn=z['turn'],retained=z['target'],competitor=z.get('other','') if z['kind']=='ambiguous' else '',reason=z['reason'])
                   for i,z in key.items() if z['history']==h]
            subset.append(dict(id=h,original='\n'.join(d['raw']),tasks=tasks,memories={a:'\n'.join(d[b]) for a,b in code.items()}))
        dump(f'data/masked_{prefix}.json',subset)
    dump('results/mask_map.json',lookup)
if __name__=='__main__':main()
