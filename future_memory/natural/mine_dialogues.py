"""Reproduce the shortlist used by the curator, omitting dialogue text from stdout."""
from collections import defaultdict
import json
import re
from dialogues import CACHE, PANEL

# Deliberately broad lexical filters. The fixed clips were then selected by reading.
revision = (r"actually|instead|change|i meant|scratch|make that|rather|switch|i mean\b|"
            r"i said|hold on|wait,|go back|never mind|nevermind|on second thought")
cues = re.compile(revision + r"|cancel|no,|[ft]irst one|second one|third one|other one|also make",re.I)
change = re.compile(revision,re.I)
skip = re.compile(r"\d{4,}|\d+[ -]+\d+[- ]\d+|phone|number is|my name|credit card|@|debit|"
                  r"\bunder (the name|my)|\b\d{2,}[ -]+(\w+ ){1,4}(road|rd|st|street|drive|ave|blvd|lane)",re.I)

def shortlist(src):
    by_topic = defaultdict(list)
    for i, row in enumerate(json.loads((CACHE/f'{src}-dialogs.json').read_bytes())):
        us = row['utterances']
        typ = row['instruction_id'].split('-')[0]
        candidates = [j for j,t in enumerate(us)
                      if t['speaker']=='USER' and j>=2 and cues.search(t['text'])]
        windows = []
        if not candidates:
            continue
        for start in range(len(us)-4):
            v = us[start:start+14]
            cc = [j for j in candidates if start+2<=j<start+len(v)]
            if not cc:
                continue
            lines = ' '.join(t['text'] for t in v)
            if len(lines.split())>240 or skip.search(lines):
                continue
            n = sum(bool(change.search(us[j]['text'])) for j in cc)
            score = (min(3,n)*5+len(cc)*2
                     -sum(u['text'].count('Does that sound') for u in v)*.1
                     +.25*(start==0)-start*.01)
            windows.append((score,start,cc))
        if windows:
            score,start,cc = max(windows)
            by_topic[typ].append((score,i,start,cc))
    return by_topic

if __name__=='__main__':
    for src in PANEL:
        seen = set()
        grouped = shortlist(src)
        for topic in sorted(grouped):
            best = sorted(grouped[topic],reverse=True)[:12]
            seen.update(i for _,i,_,_ in best)
            print(src, topic, len(grouped[topic]), 'shortlisted rows', [i for _,i,_,_ in best])
        assert all(i in seen for i,_,_ in PANEL[src])
