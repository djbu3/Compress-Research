"""Thin offline adapter around pinned upstream task_eval/evaluation.py.

The untouched file lives in offline/upstream. Verify it before running it.
Suppress its unused BERTScore import and verbose print only. Supply an empty
value for missing 'answer' on category 5 because the scorer reads the field
before checking category. No score branch changes and no answer templating.
"""
from contextlib import redirect_stdout
import hashlib
from io import StringIO
from pathlib import Path
import types
from prepare import PINS

NAME = "task_eval/evaluation.py"
PATH = Path(__file__).parent / "offline/upstream" / NAME
source = PATH.read_bytes()
if hashlib.sha256(source).hexdigest() != PINS[NAME][2]:
    raise ValueError("Official scorer digest mismatch")
official = types.ModuleType("locomo_official")
exec(compile(source.replace(b"from bert_score import score\n", b"\n"), str(PATH), "exec"), vars(official))


def score_many(qas, predictions):
    rows = []
    for qa, pred in zip(qas, predictions, strict=True):
        if not isinstance(pred, str):
            raise TypeError("Question answering predictions must be strings")
        row = {"category":qa["category"], "prediction":pred,
               "answer":qa.get("answer", "") if qa["category"] == 5 else qa["answer"]}
        rows.append(row)
    with redirect_stdout(StringIO()):
        scores, _, _ = official.eval_question_answering(rows)
    return list(map(float, scores))


def score(qa, prediction):
    return score_many([qa], [prediction])[0]
