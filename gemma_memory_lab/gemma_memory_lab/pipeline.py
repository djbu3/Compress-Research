"""Executable candidate harnesses. No gold answers or benchmark ability labels enter."""
from __future__ import annotations

import json

from . import prompts, review
from .dates import wall_time
from .links import expand_links
from .semantics import (annotate_item, compute_ledger, remove_profile_updates,
                        validate_ledger)
from .transport import parse_json

VARIANTS = ("direct", "brief", "q0", "combined", "ledger", "review")


def render_items(items):
    """Original text is never cut. Annotations are explicit derived metadata."""
    records = []
    for it in items:
        md = it.get("metadata", {})
        records.append({"id": it["id"], "text": it["memory"],
                        "session": md.get("session"),
                        "reported_at": md.get("session_date"),
                        "speaker": md.get("speaker"),
                        "turn_index": md.get("turn_idx"),
                        "caption_owner": md.get("source_owner"),
                        "source_refs": [{k: ref[k] for k in ("session_id", "turn_id", "field") if k in ref}
                                        for ref in md.get("source_refs", [])],
                        "source_item_ids": md.get("source_item_ids", []),
                        "claim_fields": {k: v for k, v in md.get("claim_fields", {}).items()
                                         if k in {"subject", "source_speaker", "fact_type", "status",
                                                  "entity_id", "event_id", "property", "object",
                                                  "event_time", "uncertainty"}},
                        "temporal_annotations": md.get("temporal_annotations", []),
                        "derived": md.get("subtype") not in ("turn_raw", "caption_raw")})
    return records


class Pipeline:
    def __init__(self, core, reader, retriever, bank, settings=None):
        self.core = core
        self.reader = reader
        self.retriever = retriever
        self.bank = bank
        self.settings = settings or {}

    def run(self, public_question, variant):
        if variant not in VARIANTS:
            raise ValueError(f"Unknown variant: {variant}")
        allowed = {"qid", "question", "bank_key", "group_id", "question_date"}
        if set(public_question) - allowed:
            raise ValueError("Inference received evaluation-only or unexpected fields")
        question = public_question["question"]
        trace = {"variant": variant, "calls": [], "queries": [question]}
        self.trace = trace
        if public_question.get("question_date"):
            cutoff = wall_time(public_question["question_date"])
            for it in self.bank:
                # Refuse an unsafe external bank before even embedding its text.
                # A summary built with future sessions cannot be fixed by filtering hits.
                if wall_time(it["metadata"].get("session_date")) > cutoff:
                    raise ValueError("Post-question bank content requires an as-of rebuild")

        def chat(client, system, payload, stage, json_mode=False):
            response = client.chat([
                {"role": "system", "content": system},
                {"role": "user", "content": json.dumps(payload, ensure_ascii=False)}
            ], response_json=json_mode)
            trace["calls"].append({"stage": stage, "model": response["model"],
                                   "finish_reason": response["finish_reason"],
                                   "usage": response.get("usage", {})})
            return parse_json(response["content"]) if json_mode else response["content"]

        def materialize(indices):
            if variant == "review" or self.settings.get("expand_dialogue", False):
                indices = expand_links(self.bank, indices)
            items = [self.bank[i] for i in dict.fromkeys(indices)]
            if self.settings.get("remove_profile_updates", False):
                items = remove_profile_updates(items)
            if self.settings.get("annotate_time", False):
                items = [annotate_item(it) for it in items]
            return items

        def expand(indices):
            if not self.settings.get("expand_sources", False):
                return indices
            by_id = {it["id"]: i for i, it in enumerate(self.bank)}
            out = list(dict.fromkeys(indices))
            for i in list(out):
                for sid in self.bank[i].get("metadata", {}).get("source_item_ids", []):
                    if sid in by_id and by_id[sid] not in out:
                        out.append(by_id[sid])
            return out

        def retrieve(query, k):
            return self.retriever.search(query, k)

        initial_k = int(self.settings.get("ground_k", 10))
        probe_k = int(self.settings.get("probe_k", 20))
        direct_k = int(self.settings.get("direct_k", 40))
        brief_k = int(self.settings.get("brief_k", 160))
        if min(initial_k, probe_k, direct_k, brief_k) < 1:
            raise ValueError("Retrieval depths must be positive")
        brief = None
        if variant == "review":
            def originals(seeds):
                # A generated update can point to evidence, but cannot become evidence.
                items = materialize(seeds)
                return render_items([it for it in items if it["metadata"].get("subtype")
                                     in ("turn_raw", "caption_raw")])
            return review.run(self.core, self.reader, chat, retrieve, originals,
                              {"question": question, "question_date": public_question.get("question_date")},
                              trace, direct_k, int(self.settings.get("repair_rounds", 2)))
        if variant in ("brief", "combined"):
            seeds = retrieve(question, brief_k)
            trace["brief_seed_ids"] = [self.bank[i]["id"] for i in seeds]
            source_items = materialize(expand(seeds))
            if not source_items:
                raise ValueError("No evidence available for distillation")
            brief = chat(self.core, prompts.DISTILL_SYSTEM,
                         {"question": question, "question_date": public_question.get("question_date"),
                          "evidence": render_items(source_items)}, "distill")
            trace["brief_source_ids"] = [i["id"] for i in source_items]
            trace["brief"] = brief
        if variant == "brief":
            answer = chat(self.reader, prompts.READER_SYSTEM,
                          {"question": question, "question_date": public_question.get("question_date"),
                           "derived_brief": brief}, "answer")
            return {"answer": answer, "trace": trace}

        indices = retrieve(question, direct_k if variant == "direct" else probe_k)
        if variant in ("q0", "combined", "ledger"):
            ground = materialize(retrieve(question, initial_k))
            plan = chat(self.core, prompts.DECOMPOSE_SYSTEM,
                        {"question": question, "question_date": public_question.get("question_date"),
                         "evidence": render_items(ground)}, "decompose", True)
            subs = plan.get("queries") if isinstance(plan, dict) else None
            if not isinstance(subs, list) or not 1 <= len(subs) <= 4 or not all(
                    isinstance(q, str) and q.strip() for q in subs):
                raise ValueError("Invalid decomposition; no silent fallback")
            trace["queries"].extend(subs)
            for query in subs:
                indices.extend(retrieve(query, probe_k))

        trace["seed_ids"] = [self.bank[i]["id"] for i in dict.fromkeys(indices)]
        indices = expand(indices)
        items = materialize(indices)
        if not items:
            raise ValueError("No retrieved evidence")
        computed = None
        ledger = None
        if variant == "ledger":
            rounds = int(self.settings.get("repair_rounds", 2))
            if rounds < 0:
                raise ValueError("repair_rounds must be nonnegative")
            seen_queries = set(trace["queries"])
            for repair in range(rounds + 1):
                payload = {"question": question, "question_date": public_question.get("question_date"),
                           "evidence": render_items(items)}
                proposed = chat(self.core, prompts.LEDGER_SYSTEM, payload, "ledger", True)
                ledger = validate_ledger(proposed, items)
                verdict = chat(self.core, prompts.VERIFY_SYSTEM,
                               {**payload, "ledger": ledger}, "verify", True)
                if not isinstance(verdict, dict) or not isinstance(verdict.get("approved"), bool):
                    raise ValueError("Invalid verifier response")
                trace.setdefault("ledger_attempts", []).append({"ledger": ledger, "verification": verdict})
                if verdict["approved"] and not any((verdict.get("issues"), verdict.get("missing_queries"),
                                                    ledger.get("missing_queries"))):
                    computed = compute_ledger(ledger)
                    if computed["supported"] and ledger["operation"] in {"count", "sum"} and not computed["selected_rows"]:
                        computed = {"supported": False, "value": None,
                                    "reason": "No included rows establish an exact zero"}
                    break
                pending = verdict.get("missing_queries") or ledger.get("missing_queries", [])
                if not isinstance(pending, list) or not all(isinstance(q, str) for q in pending):
                    raise ValueError("Invalid verifier missing_queries")
                pending = [q for q in pending if q.strip() and q not in seen_queries]
                if repair == rounds or not pending:
                    computed = {"supported": False, "value": None,
                                "reason": "Verifier did not establish a complete supported answer",
                                "issues": verdict.get("issues", [])}
                    break
                before = set(indices)
                for query in pending:
                    seen_queries.add(query)
                    trace["queries"].append(query)
                    indices.extend(retrieve(query, probe_k))
                if set(indices) == before:
                    computed = {"supported": False, "value": None,
                                "reason": "Targeted retrieval produced no new evidence"}
                    break
                indices = expand(indices)
                items = materialize(indices)
            trace["ledger"] = ledger
            trace["computation"] = computed

        trace["retrieved_ids"] = [it["id"] for it in items]
        payload = {"question": question, "question_date": public_question.get("question_date"),
                   "evidence": render_items(items)}
        if brief is not None:
            payload["derived_brief"] = brief
        if ledger is not None:
            if computed["supported"]:
                payload["ledger"] = ledger
            payload["checked_computation"] = computed
            payload["instruction"] = ("Use only supported conclusions. A failed verification means an exact "
                                      "answer remains unresolved; explain supported partial information.")
        answer = chat(self.reader, prompts.READER_SYSTEM, payload, "answer")
        return {"answer": answer, "trace": trace}
