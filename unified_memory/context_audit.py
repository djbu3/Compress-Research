from lib import *
import random
def main():
    L=read('lookup.json');c=read('contexts.json')
    rng=random.Random(8121)
    keys={}
    for domain in 'nta':
        new=[]
        for item in read(f'data/masked_{domain}.json'):
            for z in item['tasks']:
                i=z['id'];v=['event_ce','atom_ce'];rng.shuffle(v);keys[i]=dict(zip('PQ',v))
                mem={t:c[L[i][m]].removeprefix('Earlier memory\n').rsplit('\nNew request\n',1)[0] for t,m in keys[i].items()}
                new.append(dict(**z,memories=mem))
        dump('data/retrieved_'+domain+'.json',new)
    dump('results/retrieved_map.json',keys)
if __name__=='__main__':main()
