"""Evaluation only. Gold answers and rubrics never enter Pipeline."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

from .prompts import BEAM_JUDGE, MEM0_JUDGE
from .transport import parse_json


def load_protocol(config):
    path = config.get("judge_prompt_file")
    template = Path(path).read_text() if path else MEM0_JUDGE
    beam_path = config.get("beam_judge_prompt_file")
    beam = Path(beam_path).read_text() if beam_path else BEAM_JUDGE
    return {"binary": template, "rubric": beam,
            "hash": hashlib.sha256((template + "\n" + beam).encode()).hexdigest(),
            "name": config.get("judge_protocol", "gemma-memory-lab-local-v1")}


def fill(template, values):
    # Replace only template fields, never strings newly inserted from input data.
    pattern = r"\{\{|\}\}|\{(question|gold|answer|criterion|gold_answer|generated_answer|llm_response|nugget)\}"
    def replace(match):
        if match.group(0) == "{{":
            return "{"
        if match.group(0) == "}}":
            return "}"
        return str(values[match.group(1)])
    return re.sub(pattern, replace, template)


def judge_answer(client, question, answer, protocol):
    if not isinstance(answer, str) or not answer.strip():
        return {"score": 0.0, "label": "WRONG", "reason": "empty answer", "calls": []}
    rubric = question.get("rubric")
    if rubric is not None:
        if not isinstance(rubric, list) or not rubric:
            raise ValueError("Rubric must be a nonempty list of criteria")
        scored = []
        calls = []
        for entry in rubric:
            if not isinstance(entry, (str, dict)):
                raise ValueError("Invalid rubric criterion")
            criterion = entry if isinstance(entry, str) else entry.get("criterion", entry.get("nugget"))
            if not isinstance(criterion, str) or not criterion.strip():
                raise ValueError("Invalid rubric criterion")
            values = {"question": question["question"], "answer": answer,
                      "llm_response": answer, "criterion": criterion, "nugget": criterion}
            response = client.chat([{"role": "user", "content": fill(protocol["rubric"], values)}],
                                   response_json=True)
            data = parse_json(response["content"])
            score = data.get("score") if isinstance(data, dict) else None
            if isinstance(score, bool) or score not in (0, 0.5, 1):
                raise ValueError("Judge returned invalid rubric score")
            scored.append({"criterion": criterion, "score": float(score), "reason": data.get("reason", "")})
            calls.append(response.get("usage", {}))
        return {"score": sum(r["score"] for r in scored) / len(scored),
                "criteria": scored, "calls": calls}
    gold = question.get("gold", question.get("answer"))
    if gold is None:
        raise ValueError("Binary evaluation needs an explicit gold answer")
    values = {"question": question["question"], "gold": gold, "gold_answer": gold,
              "answer": answer, "generated_answer": answer}
    response = client.chat([{"role": "user", "content": fill(protocol["binary"], values)}], response_json=True)
    data = parse_json(response["content"])
    label = data.get("label") if isinstance(data, dict) else None
    if not isinstance(label, str):
        raise ValueError("Judge returned a non-string binary label")
    label = label.strip().upper()
    if label not in ("CORRECT", "WRONG"):
        raise ValueError("Judge returned invalid binary label")
    return {"score": float(label == "CORRECT"), "label": label,
            "calls": [response.get("usage", {})]}
