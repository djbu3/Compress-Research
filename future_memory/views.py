"""Stateless, no reference labels, no incoming message."""
import re
def cue(x):
    body=x.partition(': ')[2]
    return len(re.findall(r"\b(?:no|instead|change|cannot|can't|not|other|actually|rather|sorry|different|available|first|last|tomorrow|today|earlier|later)\b",body,re.I))+len(re.findall(r'\d+|\b[A-Z][a-z]+',body[1:]))
def variants(h,full=False):
    def lines(a):return '\n'.join(a)
    out={'raw':lines(h)}
    k=(len(h)+1)//2
    for m,key in [('recent',lambda x:1),('long',len),('cues',cue)]:
        pick=sorted(range(len(h)),key=lambda i:(key(h[i]),i),reverse=True)[:k]
        out[m]=lines(h[i] for i in sorted(pick))
    # Literal prefix coding is reversible (decoder in reader).
    if full:
        for i in range(len(h)):
            out[f'del{i}']=lines(h[:i]+h[i+1:])
        # A single space-delimited token, or one contiguous number phrase.
        for tag,pat in [('digit',r"\d+(?:[:.]\d+)?(?:\s?(?:[aApP][mM]|%))?"),('flip',r"(?i)\b(?:no|not|instead|other|actually|rather|can't|don't|change|different)\b")]:
            spans=list(re.finditer(pat,out['raw']))
            if spans:
                z=spans[-1]
                out[tag]=out['raw'][:z.start()]+out['raw'][z.end():]
    return out
