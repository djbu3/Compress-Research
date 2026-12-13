"""Simple unfitted direction baseline for a supplied kinship dyad."""
import re
def cue(text):
    """Return 1 for the child in the earlier marked position. Default to 1."""
    a,b,c = re.split(r'@[A-Za-z]+', text.lower())
    # A is the son of B. A is the father of B. A's child B.
    kids={'child','daughter','son','children','sons','daughters','offspring'}
    parents={'parent','parents','mother','father','dad','mom'}
    rel=kids|parents
    def tok(s):return re.findall('[a-z]+',s)
    words=tok(b)
    for i,w in enumerate(words):
        if w in rel:
            if 'of' in words[i+1:]:return int(w in kids)
            if 's' in words[:i] or 'his' in words[:i] or 'her' in words[:i] or 'their' in words[:i]:return int(w in parents)
            return int(w in parents)
    for w in tok(a)[-4:][::-1]:
        if w in rel:return int(w in kids)
    return 1
