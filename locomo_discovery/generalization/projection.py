"""Read one indexed row at a time. Return only answer-free, position-indexed history."""
from pathlib import Path
import hashlib
import json
import os

SOURCE = Path(os.environ.get('LONGMEMEVAL_SOURCE',
              Path.home()/'MEMORY_RESEARCH/.local/sources/longmemeval-s/longmemeval_s_cleaned.json'))
TOKENIZER = Path(os.environ.get('TOKENIZER_PATH', Path.home()/'locomo_retrieval/assets/tokenizer.json'))
SOURCE_SHA = 'd6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442'
TOKENIZER_SHA = 'aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4'
ROOT = Path(__file__).resolve().parent


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def verify(path, expected):
    with Path(path).open('rb') as f:
        got = hashlib.file_digest(f, 'sha256').hexdigest()
    if got != expected:
        raise ValueError(f'{path} has digest {got}, expected {expected}')


def binary_json(path, chunk_size=1 << 20):
    """Top-level JSON array, tracking UTF-8 byte spans. No whole-dataset load."""
    dec = json.JSONDecoder()
    buf = ''
    pos = 0
    expect = '['
    with Path(path).open(encoding='utf-8', newline='') as f:
        while True:
            if len(buf) < chunk_size:
                buf += f.read(chunk_size)
            delta = len(buf) - len(buf.lstrip())
            pos += delta
            buf = buf[delta:]
            if not buf:
                new = f.read(chunk_size)
                if not new:
                    raise ValueError('Unclosed outer array')
                buf = new
                continue
            if buf.startswith(']') and expect == ',':
                if buf[1:].strip() or f.read(1).strip():
                    raise ValueError('Unexpected trailing content')
                return
            if not buf.startswith(expect):
                raise ValueError(f'Expected {expect!r} at byte {pos}')
            pos += 1
            buf = buf[1:]
            while True:
                skip = len(buf) - len(buf.lstrip())
                pos += skip
                buf = buf[skip:]
                try:
                    row, end = dec.raw_decode(buf)
                except json.JSONDecodeError:
                    more = f.read(chunk_size)
                    if not more or len(buf) > 16 * (1 << 20):
                        raise
                    buf += more
                    continue
                break
            size = len(buf[:end].encode())
            yield pos, size, row
            pos += size
            buf = buf[end:]
            expect = ','


def project(row):
    history = tuple((date, tuple((turn['role'], turn['content']) for turn in session))
                    for date,session in zip(row['haystack_dates'],row['haystack_sessions'], strict=True))
    return history, row['question']


def read_case(stream, span):
    stream.seek(span['start'])
    return project(json.loads(stream.read(span['size'])))


def spans(split):
    path = ROOT / 'projection' / f'{split}.jsonl'
    with path.open() as f:
        yield from map(json.loads,f)


def writejson(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True)+'\n')


def put(f, row):
    print(json.dumps(row, ensure_ascii=False, separators=(',',':')), file=f)
