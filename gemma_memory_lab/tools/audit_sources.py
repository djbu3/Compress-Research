"""Detect reused source sessions across normalized source documents. No QA or labels."""
import argparse
import hashlib
import json
from pathlib import Path
import unicodedata


def normalized(text):
    return " ".join(unicodedata.normalize("NFKC", text or "").casefold().split())


def inventory(document, groups=None):
    sessions, seen = set(), set()
    for history in document["histories"]:
        group = history["group_id"]
        if groups is not None and group not in groups:
            continue
        seen.add(group)
        for session in history["sessions"]:
            # Speaker renaming, new turn IDs and timestamp edits must not turn
            # a repeated conversation into a new source.
            turns = [normalized(t["text"]) for t in session["turns"]]
            body = " ".join(t for t in turns if t)
            if not body:
                body = " ".join(normalized(t.get("caption")) for t in session["turns"]).strip()
            if body:
                sessions.add(hashlib.sha256(body.encode()).digest())
    if not sessions or (groups is not None and groups != seen):
        raise ValueError("Missing source histories or requested source groups")
    return seen, sessions


def audit(candidate, references):
    groups, sessions = candidate
    other_groups = set().union(*(g for g, _ in references))
    other_sessions = set().union(*(s for _, s in references))
    return {"candidate_groups": len(groups), "candidate_unique_sessions": len(sessions),
            "reference_groups": len(other_groups), "reference_unique_sessions": len(other_sessions),
            "shared_group_ids": len(groups & other_groups),
            "shared_session_texts": len(sessions & other_sessions),
            "scope": "Exact normalized session overlap only. Prior exposure, excerpts and paraphrases need review."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, required=True)
    sources = parser.add_mutually_exclusive_group(required=True)
    sources.add_argument("--reference", type=Path, nargs="+", help="Include development and training histories")
    sources.add_argument("--split", type=Path, help="Check holdout against dev in one document")
    args = parser.parse_args()
    doc = json.loads(args.candidate.read_bytes())
    if args.split:
        split = json.loads(args.split.read_bytes())
        groups = split["groups"]
        if set(groups) != {h["group_id"] for h in doc["histories"]} or set(groups.values()) != {"dev", "holdout"}:
            raise ValueError("Expected a complete two-way source assignment")
        candidate = inventory(doc, {g for g in groups if groups[g] == "holdout"})
        refs = [inventory(doc, {g for g in groups if groups[g] == "dev"})]
    else:
        candidate = inventory(doc)
        refs = [inventory(json.loads(f.read_bytes())) for f in args.reference]
    report = audit(candidate, refs)
    print(json.dumps(report, indent=2))
    if report["shared_group_ids"] or report["shared_session_texts"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
