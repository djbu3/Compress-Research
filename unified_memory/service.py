"""Local packet CLI. No inference service or evaluator. All writes use fresh paths."""
import argparse
from memory import *
from journal import response,deliver
from revise import commit,split,replay
def inspect(pkt):
    base,log=split(pkt);view=decode(base)
    k=unpack(base)[0]
    if k=='J':s='\n'.join(view['raw'])+'\nVersion history\n'+'\n'.join(view['versions'])
    elif k=='F':s='\n'.join(view['versions'])
    else:s='\n'.join(next(iter(view.values())))
    # Render one request and revision per logged decision. Preserve originals and expose update order.
    for p in log:s=deliver(s,p[3],p,'both')
    return s
def request(b,turn):
    return [{'role':'system','content':read('prompts.json')['reader']},
            {'role':'user','content':'Earlier memory\n'+inspect(b)+'\nNew request\n'+turn}]
def change_state(b,turn,result):
    new,status=commit(b,response(result),inspect(b),turn)
    base,active=replay(new)
    return new,status
def create(mode,turns,generated):
    if mode=='source':return pack('R',compact(turns))
    if mode=='event':return pack('E',generated.strip())
    if mode=='atomic':return pack('A',generated.strip())
    rows,bad=parse(generated,len(turns))
    if bad:
        import sys
        print('Rejected malformed change rows',len(bad),file=sys.stderr)
    return ingest(None,turns,rows)
def write(p,b):
    with open(p,'xb') as f:f.write(b)
if __name__=='__main__':
    parser=argparse.ArgumentParser();sub=parser.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('create');a.add_argument('mode',choices=['source','joint','event','atomic']);a.add_argument('turns');a.add_argument('out');a.add_argument('--writer')
    for cmd in ['view','request','update','active']:
        a=sub.add_parser(cmd);a.add_argument('packet')
        if cmd in ['update','request']:a.add_argument('incoming')
        if cmd=='update':a.add_argument('output');a.add_argument('out')
    a=parser.parse_args()
    if a.cmd=='create':
        if a.mode!='source' and not a.writer:parser.error('Supply the cached writer text as --writer')
        write(a.out,create(a.mode,read(a.turns),Path(a.writer).read_text() if a.writer else ''))
    else:
        b=Path(a.packet).read_bytes()
        if a.cmd=='view':print(inspect(b))
        elif a.cmd=='request':print(json.dumps(request(b,a.incoming),ensure_ascii=False))
        elif a.cmd=='active':print(json.dumps(replay(b)[1],ensure_ascii=False))
        else:
            v,s=change_state(b,a.incoming,a.output);print(s)
            if s=='commit':write(a.out,v)
