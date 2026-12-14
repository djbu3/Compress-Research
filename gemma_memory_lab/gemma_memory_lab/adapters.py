"""Local dataset conversion. Evaluation annotations are excluded from source turns."""
from __future__ import annotations

from .config import digest
from .dates import wall_time


def locomo(data):
    histories, questions = [], []
    excluded = 0
    for ci, conv in enumerate(data):
        key = str(conv.get("sample_id", f"conversation-{ci}"))
        c = conv["conversation"]
        sessions = []
        nums = sorted(int(k.split("_")[1]) for k, v in c.items()
                      if k.startswith("session_") and k.split("_")[-1].isdigit() and isinstance(v, list))
        for n in nums:
            turns = []
            for ti, t in enumerate(c[f"session_{n}"]):
                turns.append({"id": str(t.get("dia_id", ti)), "speaker": t.get("speaker", "Unknown"),
                              "role": "user", "text": str(t.get("text", "")),
                              "caption": t.get("blip_caption")})
            sessions.append({"session_id": f"session_{n}",
                             "date": c.get(f"session_{n}_date_time"), "turns": turns})
        histories.append({"bank_key": key, "group_id": key, "sessions": sessions})
        for qi, q in enumerate(conv["qa"]):
            # Match the historical 1540 non-adversarial panel; record exclusions.
            if int(q.get("category", 0)) not in (1, 2, 3, 4):
                excluded += 1
                continue
            questions.append({"qid": f"{key}:{qi}", "bank_key": key, "group_id": key,
                              "question": q["question"], "gold": q.get("answer", ""),
                              "question_type": str(q["category"]), "benchmark": "locomo"})
    return {"histories": histories}, questions, {"excluded_questions": excluded,
                                               "reason": "categories outside 1,2,3,4"}


def longmemeval(data):
    histories, questions = [], []
    # Group rows connected by identical source sessions (including _abs variants).
    # This is conservative: shared filler can produce large groups; never claim
    # independence merely because qids differ.
    parent = list(range(len(data)))
    owners = {}
    future = affected = 0

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, q in enumerate(data):
        for session in q["haystack_sessions"]:
            public = [{"role": t.get("role"), "content": t.get("content", "")} for t in session]
            h = digest(public)
            if h in owners:
                parent[find(i)] = find(owners[h])
            else:
                owners[h] = i
    component_ids = {}
    for i, q in enumerate(data):
        component_ids.setdefault(find(i), []).append(str(q["question_id"]))
    groups = {root: "source-group-" + digest(sorted(ids))[:16] for root, ids in component_ids.items()}
    for i, q in enumerate(data):
        qid = str(q["question_id"])
        # Some public IDs encode the abstention condition. Never expose them
        # in source_refs, where the bank key is included in reader payloads.
        key = "history-" + digest(qid)[:24]
        group = groups[find(i)]
        sessions = []
        dates = q["haystack_dates"]
        ids = q.get("haystack_session_ids", list(range(len(dates))))
        if not len(dates) == len(ids) == len(q["haystack_sessions"]):
            raise ValueError("LongMemEval session/date/ID count mismatch")
        cutoff = wall_time(q["question_date"])
        skipped = 0
        for index, (date, session) in enumerate(zip(dates, q["haystack_sessions"])):
            if wall_time(date) > cutoff:
                skipped += 1
                continue
            # Haystack IDs can repeat and may begin with "answer_". Preserve
            # occurrence identity by position, independently of evidence labels.
            sid = f"s{index}"
            turns = [{"id": str(ti), "speaker": t.get("role", "unknown"),
                      "role": t.get("role", "unknown"), "text": t.get("content", "")}
                     for ti, t in enumerate(session)]
            sessions.append({"session_id": str(sid), "date": date, "turns": turns})
        future += skipped
        affected += int(skipped > 0)
        histories.append({"bank_key": key, "group_id": group, "sessions": sessions})
        questions.append({"qid": qid, "bank_key": key, "group_id": group, "question": q["question"],
                          "question_date": q.get("question_date"), "gold": q["answer"],
                          "question_type": q.get("question_type"), "benchmark": "longmemeval"})
    return {"histories": histories}, questions, {
        "source_groups": len(groups), "excluded_questions": 0,
        "post_question_sessions_removed": future, "affected_questions": affected,
        "note": "All identical source-session overlaps are grouped, including filler. Review grouping before split."}


def beam(chat, probes):
    """One complete local BEAM history. Keep the probe file evaluator-side."""
    sessions = []
    for batch in chat:
        for exchange in batch["turns"]:
            turns = [{"id": str(t["id"]), "text": t["content"],
                      "role": t["role"], "speaker": t["role"]} for t in exchange]
            anchors = {t["time_anchor"] for t in exchange if t.get("time_anchor")}
            if len(anchors) > 1:
                raise ValueError("Conflicting BEAM timestamps in one exchange")
            sessions.append({"session_id": f"s{len(sessions)}", "turns": turns,
                             "date": next(iter(anchors), batch.get("time_anchor"))})
    key = "beam-" + digest(sessions)[:24]
    questions = []
    for ability, cases in probes.items():
        for case in cases:
            questions.append({"qid": f"{key}:{len(questions)}", "bank_key": key, "group_id": key,
                              "question": case["question"], "rubric": case["rubric"],
                              "benchmark": "beam", "question_type": ability})
    return {"histories": [{"bank_key": key, "group_id": key, "sessions": sessions}]}, questions, {
        "source_groups": 1, "excluded_questions": 0}
