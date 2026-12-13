from common import *
for name in sys.argv[1:]:
    src=read('graph/'+name+'.json')
    # The writer never reads IDs, graph facts or generation factors.
    emit('gpu/sources/conv-'+name+'.json',[dict(session=i+1,date=x['date'],turns=x['turns']) for i,x in enumerate(src)])
    emit('gpu/jobs/'+name+'_truth.json',[dict(id=x['id'],date=x['date'].split(' on ')[-1],facts=x['facts']) for x in src])
    print(name,len(src),sum(len(x['facts']) for x in src))
