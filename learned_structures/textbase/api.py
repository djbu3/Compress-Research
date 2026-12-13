"""Exact text controls for the structure-learning benchmark. No evaluation imports."""
import os
import hashlib
import math
from collections import Counter, defaultdict
from pathlib import Path
import re
from time import perf_counter
import numpy as np


def _ms(start):
    return 1000 * (perf_counter() - start)


def _terms(text):
    return re.findall(r'[^\W_]+', text.lower())


def _rank(scores):
    return np.argsort(-scores, axis=1, kind="stable")


class _BM25:
    def __init__(self, records):
        self.n = len(records)
        freq = [Counter(_terms(s)) for s in records]
        dl = [sum(x.values()) for x in freq]
        avg = sum(dl) / self.n or 1.0
        df = Counter(k for x in freq for k in x)
        self.postings = defaultdict(list)
        for i, x in enumerate(freq):
            for k, f in x.items():
                idf = math.log((self.n + 1.0)/(df[k] + 0.5))
                tf = 2.5 * f / (f + 1.5 * (0.25 + 0.75 * dl[i] / avg))
                self.postings[k].append((i,idf * tf))

    def score(self, queries):
        scores = np.zeros((len(queries),self.n))
        for j,q in enumerate(queries):
            for w,t in Counter(_terms(q)).items():
                for i,value in self.postings.get(w,()):
                    scores[j,i] += value * t
        return scores


def _rrf(bm_order, dense_order):
    positions = np.arange(1,bm_order.shape[1] + 1)
    return _rank(1.0 / (60 + positions[np.argsort(bm_order,axis=1)]) +
                 1.0 / (60 + positions[np.argsort(dense_order,axis=1)]))


def _files(name, env, default):
    path = Path(os.environ.get(env, default)).expanduser()
    for line in Path(__file__).with_name(name + '.sha256').read_text().splitlines():
        digest, filename = line.split()
        with (path/filename).open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=digest:
                raise ValueError(f'Unexpected {name} checkpoint. See textbase/download.sh')
    return path


class TextControls:
    def __init__(self):
        start = perf_counter()
        os.environ['TOKENIZERS_PARALLELISM']='false'
        import torch
        torch.set_num_threads(1)
        from transformers import AutoModel, AutoModelForSequenceClassification, AutoTokenizer
        self.torch = torch
        dense = _files('dense','TEXT_DENSE_MODEL',Path.home()/'MEMORY_RESEARCH/.local/models/all-MiniLM-L6-v2')
        ce = _files('ce','TEXT_CE_MODEL',Path.home()/'.cache/memory-text/ms-marco-TinyBERT-L2-v2')
        kw = dict(local_files_only=True,trust_remote_code=False)
        self.dt = AutoTokenizer.from_pretrained(dense,**kw)
        self.ct = AutoTokenizer.from_pretrained(ce,**kw)
        self.dm = AutoModel.from_pretrained(dense,**kw,use_safetensors=True).float().cpu().eval()
        self.cm = AutoModelForSequenceClassification.from_pretrained(ce,**kw,use_safetensors=True).float().cpu().eval()
        self.nparams = {'dense':sum(p.numel() for p in self.dm.parameters()),
                        'ce':sum(p.numel() for p in self.cm.parameters())}
        self.load_ms = _ms(start)
        self.cost = {}

    def _dense(self, texts):
        batches = []
        with self.torch.inference_mode():
            for i in range(0,len(texts),32):
                x = self.dt(texts[i:i+32],return_tensors='pt',padding=True,truncation=True,max_length=256)
                y = self.dm(**x).last_hidden_state
                m = x['attention_mask'].unsqueeze(2).to(y.dtype)
                pooled = (y * m).sum(1) / m.sum(1).clamp(min=1)
                batches.append(self.torch.nn.functional.normalize(pooled,dim=1).numpy())
        return np.concatenate(batches,axis=0)

    def _rerank(self, docs, queries, hybrid):
        top = hybrid[:,:10]
        n = top.shape[1]
        left = [q for q in queries for _ in range(n)]
        right = [docs[i] for i in top.flat]
        logits = []
        with self.torch.inference_mode():
            for i in range(0,len(left),64):
                x = self.ct(left[i:i+64],right[i:i+64],return_tensors='pt',padding=True,
                            truncation=True,max_length=512)
                assert x['token_type_ids'].any()
                logits.append(self.cm(**x).logits[:,0].numpy())
        scores = np.concatenate(logits).reshape(top.shape)
        order = hybrid.copy()
        order[:,:n] = np.take_along_axis(top,_rank(scores),axis=1)
        return order

    def run(self, docs, queries):
        docs = list(docs)
        queries = list(queries)
        if not docs or not queries or not all(isinstance(s,str) for s in docs + queries):
            raise ValueError('Provide one or more plain text documents and one or more text questions')
        start = perf_counter()
        lexical = _BM25(docs)
        bi = _ms(start)
        start = perf_counter()
        bm = _rank(lexical.score(queries))
        bs = _ms(start)
        start = perf_counter()
        index = self._dense(docs)
        di = _ms(start)
        start = perf_counter()
        dense = _rank(self._dense(queries) @ index.T)
        ds = _ms(start)
        start = perf_counter()
        hybrid = _rrf(bm,dense)
        hs = _ms(start)
        start = perf_counter()
        ce = self._rerank(docs,queries,hybrid)
        cs = _ms(start)
        self.cost = {
            'bm25':dict(index_ms=bi,search_ms=bs),
            'dense':dict(index_ms=di,search_ms=ds),
            'hybrid':dict(index_ms=bi+di,search_ms=bs+ds+hs),
            'ce':dict(index_ms=bi+di,search_ms=bs+ds+hs+cs)
        }
        return dict(bm25=bm,dense=dense,hybrid=hybrid,ce=ce)


def load():
    return TextControls()
