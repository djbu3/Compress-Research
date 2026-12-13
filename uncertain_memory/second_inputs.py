from utils8 import *
items=read('stimuli.json')+read('natural/confirm.json')
assert len(items)==312 and all(set(x)=={'id','text'} for x in items)
dump('second.json',items)
