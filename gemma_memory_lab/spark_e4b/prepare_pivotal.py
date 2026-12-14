"""Stop only after the name grammar has already failed. Never constrain the next token."""
from pathlib import Path
import string
from exchange import PEOPLE

def forbidden():
    alphabet=set("".join([*PEOPLE,"UNKNOWN"]).casefold())
    return "".join(c for c in string.ascii_letters+string.digits+string.punctuation
                   if c.casefold() not in alphabet and c not in ".*")


def build():
    s=Path("guard_worker.py").read_text()
    rule=repr(list(forbidden()))
    s=s.replace("params = SamplingParams(temperature=0, seed=seed,",
      '''bad = '''+rule+''' if all(inputs[i][0].startswith("These reports of pin trades") for i in indices) else []
            params = SamplingParams(temperature=0, seed=seed, stop=bad or None, include_stop_str_in_output=True,''')
    s=s.replace('results[i].update(status="ok" if valid else "incomplete",',
                'results[i].update(status="invalid_format" if g.stop_reason in bad else ("ok" if valid else "incomplete"),')
    s=s.replace('save(path.with_suffix(".progress"), {"done": len(rows)})',
                'save(path.with_suffix(".progress"), {"done": len(rows), "invalid":sum(v["status"]!="ok" for v in rows)})')
    assert 'invalid_format' in s and 'bad = ' in s
    compile(s,"pivotal_worker.py","exec")
    Path("pivotal_worker.py").write_text(s)
    launcher=Path("guard_start.sh").read_text().replace("$PWD/guard_worker.py:","$PWD/pivotal_worker.py:")
    assert "$PWD/pivotal_worker.py:" in launcher
    Path("pivotal_start.sh").write_text(launcher)


if __name__=="__main__":
    build()
