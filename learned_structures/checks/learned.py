from trial import *
import random
for arch in ('cnn','transformer','linear'):
    a,stats=train.baseline(arch,17,.012,4,96)
    obs,gold,qs=synth.world(*synth.split('id',115))
    for task,lines in [('write',list(obs[0][1])),('ask',[q[0] for q in qs])]:
        fun=getattr(a,task)
        y=fun(lines)
        assert fun(lines[::-1])==y[::-1]
        assert y==[fun([z])[0] for z in lines]
        assert fun(lines+['A: How about @Foo? B: '+'I heard '*29+' @Tom knew @Jan.'])[:len(lines)]==y
    print(arch,'batch order and padding checked')
