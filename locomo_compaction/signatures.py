"""Cheap text-only screens. Never assign semantic audit labels with this module.

V1 compares bags of independently recovered names, calendar terms and numbers.
V2 checks separate assertions with ordered name roles, polarity, modal/time cues,
a lexical predicate anchor and argument overlap. Unknown means insufficient
evidence to match. Conflicts are heuristic signals, including possible false
alarms. Neither route proves factuality or exhaustively checks new assertions.
"""
import re

_TOKENS = re.compile(r"\d+(?:\.\d+)?|[^\W\d_]+(?:'[^\W\d_]+)?", re.UNICODE)
_ANNOTATIONS = re.compile(r"(?<!\w)#[\w.-]+|\[[^\]]{1,120}\]|\b(?:curr|prev):\S+|\b[a-zA-Z]\d+[.:]\d+\b")
_CLAUSE = re.compile(r"(?<!\d)[.;!?]\s*|(?<=\d)[.;!?](?!\d)\s*|\n+|(?:,\s*|\s+)(?:and|but|while|whereas)\s+(?=[A-Z][a-z])")
_CAL = {x.lower():x[:3].lower() for x in
        "January February March April May June July August September October November December Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()}
_CAL.update({x:x for x in list(_CAL.values())})
_NUM = {x:str(i) for i,x in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
_TIMES=set("yesterday today tomorrow tonight earlier later recently previously last next ago before after since until during currently now formerly".split())
_NEG=set("never no not neither nor without cannot denied denies".split())
_MODES={w:k for k,words in {
    'hope':'hope hopes hoping hoped wish wishes wished wishing dream dreams',
    'plan':'plan plans planned planning intend intends intending intended aim aims aiming',
    'desire':'want wants wanted wanting',
    'uncertain':'might maybe could possibly possible perhaps considering consider',
    'future':'will shall gonna',
    'opinion':'believe believes think thinks thought believed',
    'norm':'should must ought',
}.items() for w in words.split()}
_SKIP=set(("a an the i me you he she him her his hers it its they them their theirs our we us "
           "have has had having had did do does am be being is was were are been can "
           "that this those these at of to for from with in or as and also on then about by "
           "so very really out into my your more in some own back there here how when why where "
           "said says saying tells told reported reports shared shares sharing").split())

def _stem(w):
    # Light inflection matching. Keep the relation visible in the trace.
    if len(w)>4 and w.endswith("ies"): return w[:-3]+"y"
    for suffix in ("ing","ed","s"):
        if len(w)>len(suffix)+2 and w.endswith(suffix) and not w.endswith("ss"):
            w=w[:-len(suffix)]
            break
    return w[:-1] if len(w)>4 and w.endswith("e") else w

def signature(sentence):
    names=[]; numbers=[]; calendar=[]; times=[]; modes=[]; words=[]; negated=False
    clean=_ANNOTATIONS.sub(" ",sentence.replace('’',"'"))
    for tok in _TOKENS.findall(clean):
        low=tok.lower()
        if low.endswith("'s"): low=low[:-2]
        if low in _NEG or low.endswith("n't"):
            negated=True
        elif low in _CAL and (low!='may' or tok[0].isupper()):
            calendar.append(_CAL[low])
        elif low in _TIMES:
            times.append(low)
        elif low in _MODES or low=="may":
            modes.append(_MODES.get(low,"uncertain"))
        elif low[0].isdigit() or low in _NUM:
            numbers.append(_NUM.get(low,low))
        elif low in _SKIP:
            continue
        elif tok[0].isupper() and len(low)>1 and not low.endswith(('ed','ing')):
            names.append(low)
        elif len(low)>1:
            words.append(_stem(low))
    return dict(names=names, numbers=numbers, calendar=calendar, relative=times, mode=modes,
                negative=negated, predicate=next(iter(words),None), arguments=words[1:])

def _anchors(s):
    return set(s['names']+s['numbers']+s['calendar'])

def _compare(f,c):
    issues=[]; conflicts=[]
    def require(key,kind):
        missing=set(f[key])-set(c[key])
        if missing:
            (conflicts if c[key] else issues).append(kind)
    if not f['names']: issues.append('no_named_subject')
    elif not c['names']: issues.append('subject_missing')
    elif f['names'][0]!=c['names'][0]: conflicts.append('attribution')
    elif len(f['names'])>1:
        rest=iter(c['names'][1:])
        if any(name not in rest for name in f['names'][1:]): issues.append('object_or_role')
    require('numbers','number_or_date')
    require('calendar','calendar')
    require('relative','relative_time')
    if f['negative']!=c['negative']: conflicts.append('polarity')
    if set(f['mode'])!=set(c['mode']): conflicts.append('modality')
    if 'since' in c['relative'] and 'since' not in f['relative']: issues.append('scope_extension')
    pred=f['predicate']
    if not pred or pred!=c['predicate']: issues.append('relation_unknown')
    args=set(f['arguments'])
    overlap=len(args.intersection(c['arguments']))/len(args) if args else None
    if overlap is not None and overlap<.75: issues.append('arguments_missing')
    status='conflict' if conflicts else 'unknown' if issues else 'match'
    return dict(status=status,conflicts=conflicts,unknown=issues,argument_recall=overlap)

def check(facts:list[str],text:str)->dict:
    """Derive independent candidate signatures before comparing target texts."""
    candidate=[signature(x.strip()) for x in _CLAUSE.split(_ANNOTATIONS.sub(' ',text)) if x.strip()]
    targets=[signature(f) for f in facts]
    required=set().union(*map(_anchors,targets))
    found=set().union(*map(_anchors,candidate))
    recall=len(required & found)/len(required) if required else None
    edges=[]
    for f in targets:
        options=[]
        for index,c in enumerate(candidate):
            e=_compare(f,c)
            e['clause']=index
            rank=(e['status']=='match',
                  int(bool(f['names'] and c['names'] and f['names'][0]==c['names'][0])),
                  int(bool(f['predicate']) and f['predicate']==c['predicate']),
                  e['argument_recall'] or 0,-(len(e['conflicts'])+len(e['unknown'])),-index)
            options.append((rank,e))
        edges.append(max(options,key=lambda pair:pair[0])[1] if options else
                     dict(status='unknown',clause=None,conflicts=[],unknown=['empty_text'],argument_recall=None))
    ok=bool(edges) and all(e['status']=='match' for e in edges)
    status='match' if ok else 'conflict' if any(e['status']=='conflict' for e in edges) else 'unknown'
    return dict(flat=recall==1.0,structured=ok,details=dict(status=status,flat_recall=recall,
                flat_missing=sorted(required-found),candidate=candidate,targets=targets,edges=edges))
