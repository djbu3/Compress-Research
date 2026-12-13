from learn import *
def write():
    out=[]
    for s in sorted(syn('transfer'),key=lambda x:sha('direct-graph-85'+x['id']))[:10]:
        out.append(dict(id=s['id'],draft=s['event'],claims=[u['text'] for u in s['facts']]))
    emit('audit/graph.json',out)
    Path('audit/graph.txt').write_text(''.join(f"\nSESSION {i+1}\n"+'\n'.join(v['draft'])+'\nCLAIMS\n'+'\n'.join(str(j+1)+' '+u for j,u in enumerate(v['claims']))+'\n' for i,v in enumerate(out)))
    print(len(out),sum(len(z['claims']) for z in out))
if __name__=='__main__':write()
