"""Attach a calendar of candidate event differences. No question or target needed."""
from datetime import date, timedelta
from itertools import combinations
import re


def clock(report, text):
    # Every record has its own anchor. Keep disjunctions, including alternative
    # dates in a multi-event utterance. Never equate a vague period with a day.
    observed=set()
    for n,u in re.findall(r"\b(\d+) (day|week)s? ago\b",text,re.I):
        observed.add(report-timedelta(days=int(n)*(7 if u.lower()=="week" else 1)))
    for w,offset in (("yesterday",-1),("tomorrow",1),("today",0)):
        if re.search(r"\b"+w+r"\b",text,re.I):
            observed.add(report+timedelta(days=offset))
    return observed


def table(rows):
    lines=[]
    times=set()
    for dt,who,s in rows:
        d=date.fromisoformat(dt)
        dates=sorted(clock(d,s))
        times.update(dates or [d])
        hint=" | explicit relative date "+", ".join(map(str,dates)) if dates else ""
        lines.append(f"Reported {d} by {who}: {s}{hint}")
    # These are calendar distances. Existence and identity of the events
    # must still be established from the reports, including event modality.
    if len(times)>1:
        lines.append("Calendar distances, excluding start day. An unanchored report day is only a possible event date.")
        for a,b in combinations(sorted(times),2):
            lines.append(f"{a} to {b} = {(b-a).days} days")
    return "\n".join(lines)


def personal_dates(bank,indices):
    from gemma_memory_lab.dates import wall_time
    rows=[]
    for i in sorted(indices,key=lambda i:(wall_time(bank[i]["metadata"]["session_date"]),i)):
        it=bank[i]
        m=it["metadata"]
        rows.append((str(wall_time(m["session_date"]).date()),m.get("source_owner",m["speaker"]),it["memory"]))
    return table(rows)
