from measure import *
if __name__=='__main__':
    B=agreement()
    base=[r for r in predicted('small') if r['method'] in ['route','source_recent_ce','raw_ce','raw','event']]
    a=evaluate(base+predicted('small',True));context_support(a,B)
    frames(a,'supplement');summarize(a,'supplement')
