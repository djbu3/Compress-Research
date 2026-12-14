"""Fail already-invalid strict-format science outputs on disallowed characters.

Retain the natural-answer sampler. Stop strings do not constrain the next token.
The synthetic parser can never accept any of these characters in its language.
"""
from pathlib import Path

PREAMBLE='''
def forbidden(system):
    import string
    if system.startswith("Use the records, matching the same reference code across lines.") or (
        system.startswith("Use only the supplied records.") and system.endswith("Reply with just the integer.")):
        return list(string.ascii_letters+"?:=+-/")
    if system.startswith("Use only the supplied records.") and system.endswith("or NONE."):
        return list("ACGHIKMPQRSTVWXacghikmpqrstvwx0123456789?:=")
    if system.endswith("YES or NO only."):
        return [v for v in string.ascii_letters+"0123456789?:=" if v.upper() not in "YESNO"]
    if system.startswith("Answer only from the reports.") and "Reply only with names" in system:
        return list("0123456789?:=")
    return []

'''


def build():
    text=Path("reader_worker.py").read_text()
    text=text.replace("def main():",PREAMBLE+"\ndef main():")
    before='outputs = llm.generate(prompts, params, use_tqdm=False)'
    after='''rules = [forbidden(inputs[i][0]) for i in indices]
            if any(rules):
                params = [SamplingParams(temperature=0, seed=seed, max_tokens=None, stop=x or None,
                          include_stop_str_in_output=True, repetition_detection=RepetitionDetectionParams(
                              max_pattern_size=64, min_count=8)) for x in rules]
            outputs = llm.generate(prompts, params, use_tqdm=False)'''
    assert before in text
    text=text.replace(before,after)
    hook='results[i].update(status="ok" if valid else "incomplete",'
    assert hook in text
    text=text.replace(hook,'''invalid = g.stop_reason in forbidden(inputs[i][0])
                results[i].update(status="invalid_format" if invalid else ("ok" if valid else "incomplete"),''')
    text=text.replace('save(path.with_suffix(".progress"), {"done": len(rows)})',
                      'save(path.with_suffix(".progress"), {"done": len(rows), "invalid": sum(r["status"] != "ok" for r in rows)})')
    compile(text,'protocol_worker.py','exec')
    Path("protocol_worker.py").write_text(text)
    start=Path("reader_start.sh").read_text()
    Path("protocol_start.sh").write_text(start.replace("$PWD/reader_worker.py:","$PWD/protocol_worker.py:"))


if __name__=="__main__":
    build()
