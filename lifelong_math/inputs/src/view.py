from common import *
def printview(name,s='.*',m='.*',sort='b256',cuts='full k5 b128 b256 b512 b1000',maxn=100):
    rs=readcsv('tables/'+name+'/summary.csv')
    out=[]
    for (arm,rule),r in group([k for k in rs if k['kind']=='positive' and re.fullmatch(m,k['arm']) and re.fullmatch(s,k['rank'])],'arm rank').items():
        d={x['cut']:float(x['rate']) for x in r}
        out.append((d[sort],arm,rule,*[round(d[c],2) for c in cuts.split()],round(float(r[0]['tokens'])),round(float(r[0]['deployed']))))
    print('arm rank',cuts,'tokens bytes')
    for row in sorted(out,reverse=True)[:int(maxn)]:print(*row[1:])
if __name__=='__main__':printview(*sys.argv[1:])
