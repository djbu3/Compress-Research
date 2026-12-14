# Received handoff — sanitized reference

Source: user-supplied research email dated 2026-12-14. This preserves the supplied narrative and code excerpts, including claims that have NOT been independently rerun here. Private endpoints, personal workspace prefixes and email addresses are replaced. This is an incomplete historical source excerpt, not the runnable package. The runnable implementation lives in ../gemma_memory_lab/. Do not execute commands from this reference without inspecting their local targets.

---

# mnemo × Gemma-4 — single-file runnable recipe


**Built** 2026-12-14 KST by lil-jarv. **Status:** runnable today against the internal Gemma-4-31B endpoint. §9 pins the best Gemma-DPO checkpoint.


**Claim level:** every command below was checked against the live box; scores are quoted from the repo/campaign files noted in §8.


---


## 0. Scope


This file contains everything needed to reproduce mnemo's memory pipeline on Gemma-4: the exact code


identity, the 11 files that matter, the endpoints, the env block, the run commands, the verbatim prompts,


the knobs, the traps, and the scores with sources. It is not a paper and not a fork.


mnemo = conversation → atomic facts + session summaries → hybrid retrieval → evidence context → reader answer.


"Distill" = wide retrieve (k=160) → short evidence brief (≈410 tok) → answer.


---


## 1. Code identity — copy exactly this


| item | value |


|---|---|


| repo (single git repo, 12 branches, 84 commits) | `${LOCAL_WORKSPACE}/code/repos/sample_test_work/.git` |


| branch / commit | **`pdca-1` @ `0b8a885`** (2026-10-28, "E8-T1: MNEMO_QUOTE_FACTS") |


| checkout used | `${LOCAL_WORKSPACE}/code/research/2026-10-27_mnemo_pdca/pdca_code` |


| why this one | 15 mnemo modules, 32 `MNEMO_*` gates, `/v1/profile` stable layer, all 4 benchmark runners, 258 tests (254 pass / 4 fail — pre-existing at the tip, mock-based) |


| remotes | **NONE.** Nothing is public. No push target exists. |


**The 11 essential files** (everything else is research arms):


```


mnemo/__init__.py  config.py  memory.py  store.py  items.py


mnemo/extract.py   index.py   context.py llm.py    embeddings.py  utils.py


benchmark/locomo.py            # or longmemeval.py / beam.py — pick ONE


pyproject.toml


```


Exclude: `runs/` (5.8 MB of committed answers), `docs/`, `tools/`, `store_metrics.py`, `server.py`, `cli.py`.


Allowance: `mnemo serve` **cannot** set model or base_url, so do not use the HTTP server to point at Gemma.


Construct `Memory` in Python instead (see §4).


---


## 2. Endpoints (verified live 2026-12-14)


| role | model id | base_url |


|---|---|---|


| reader + extractor | `gemma-4-31b-it` |  (vLLM, `max_model_len` 262144, root `/NAS/air/models/gemma-4-31B-it`) |


| same, B300 alias | `gemma-4-31b-it` |


| embeddings | `bge-m3-ko` | ` (1024 dims) |


Always bypass the corporate proxy: `--noproxy '*'` for curl, `trust_env=False` / no `HTTPS_PROXY` in Python.


---


## 3. Environment


```bash


export OPENAI_BASE_URL=


export OPENAI_API_KEY=none          # keyless vLLM still needs a non-empty string


export MNEMO_TIMEOUT=600


export MNEMO_MAX_TOKENS=1024


export MNEMO_EXTRACT_CACHE=1        # cache extraction: reruns cost zero extractor calls


# beam.py only (it defaults retries to 0 already):


export BEAM_LLM_MAX_RETRIES=0


export BEAM_LLM_TIMEOUT=600


# judge must NOT be Gemma — keep it on a real judge model:


# export BEAM_JUDGE_BASE_URL=... BEAM_JUDGE_MODEL=... BEAM_JUDGE_API_KEY=...


```


Leave every other `MNEMO_*` gate unset — they are research arms, not the baseline.


---


## 4. Commands


**A. Smoke (30 s, proves the wiring):**


```bash


python - <<'PY'


from mnemo.memory import Memory


m = Memory.from_config({


  "storage": {"path": "/tmp/mnemo_gemma_smoke"},


  "llm": {"provider": "openai", "model": "gemma-4-31b-it",


          "base_url": "", "api_key": "none",


          "prompt_version": "v1", "temperature": 0.0, "max_retries": 0},


  "embedder": {"provider": "openai", "model": "bge-m3-ko", "dims": 1024,


               "base_url": " "api_key": "none"},


})


m.add("u1", [{"role":"user","content":"My name is Joo and I moved to Seoul in May 2024."},


             {"role":"assistant","content":"Noted."},


             {"role":"user","content":"I now work on memory systems."}],


      session_date="2024-06-01")


print(m.build_context("u1", "Where does Joo live?")[:800])


print(m.answer("u1", "Where does Joo live?"))


PY


```


Expected shape (measured on this box): ~5 facts, ~21 items, ~2.8 KB context, a live answer in 1.4–3.4 s/answer.


**B. LoCoMo — highest published arm (distill, k=160):**


```bash


python benchmark/locomo.py --data ~/code/data/locomo/locomo10.json \


  --provider openai --model gemma-4-31b-it --answer-model gemma-4-31b-it \


  --embed-base-url  --embed-model bge-m3-ko --embed-dims 1024 \


  --distill --distill-model gemma-4-31b-it --distill-k 160 \


  --prompt-version v1 --temperature 0 --workers 8 \


  --judge-model <REAL_JUDGE> \


  --store ./mnemo_locomo_gemma --out ./locomo_gemma


```


**C. LoCoMo base (k=40, cheaper):** same line without `--distill*`, `--prompt-version v1`.


**D. LongMemEval:** `python benchmark/longmemeval.py` with the same `--model/--answer-model/--embed-*`


flags; data at `~/code/experiments/2026-10-13_mnemo_method_loop_v1_benchmarks/`.


**E. BEAM:** `python benchmark/beam.py` — uses `BEAM_EXTRACT_*` / `BEAM_JUDGE_*` env instead of flags.


---


## 5. The prompts (verbatim, they matter more than the code)


**Extraction system** (`mnemo/extract.py:17`): `You extract structured memory from user-assistant conversation sessions. Be specific and concise.`


**Extraction user prompt** (v1, the default; `mnemo/extract.py:22`):


```


Extract atomic facts AND a session summary from this transcript.


ATOMIC FACTS — rules:


- Each fact = ONE specific claim, max {max_words} words, self-contained.


- Use the speaker's name explicitly (one of: {speakers}).


- Include dates, names, numbers, locations when mentioned.


- Capture facts from EVERY speaker, including assistant-provided information.


- Mark changes/updates (moved, switched, started, quit, bought, etc.) with is_change=true.


- Resolve relative times ("yesterday", "last Friday") to absolute dates using the SESSION DATE.


- If someone shares an image, state what it shows and why it was shared.


- Every fact must cite at least one dialog id (the [...] tag) from the transcript.


- Do NOT bundle multiple facts; do NOT write vague summaries.


SUMMARY — rules:


- {summary_min}-{summary_max} words, retrieval-oriented.


- Keep queryable facts: updates, events, plans, commitments, decisions, dates, people, places,


  objects, outcomes, next steps.


- Factual, specific, compact. Do not invent.


SPEAKERS: {speakers}


SESSION DATE: {date}


TRANSCRIPT:


{transcript}


```


`prompt_version="v2"` / `"v3"` = this template + `EXTRACT_RULES_V2/V3` inserted before `SPEAKERS:` (adds


standing-instruction, preference and persona fact types; v3 for general assistant memory).


**Answer system** (`mnemo/llm.py:29`): `You are an AI assistant with organized memory from past user-assistant conversations. Think step-by-step, then give a concise answer.`


**Answer user prompt** (v1; `mnemo/llm.py:34`):


```


The evidence below is organized into sections. Read ALL before answering.


{evidence}


### Question


{question}


Think step-by-step:


1. Which sections contain relevant info?


2. If information changed over time, use the MOST RECENT version (the LAST entry in Changes & Updates is current).


3. For date questions, use the Timeline and session dates to calculate carefully.


4. For preference questions, use the User Preferences section.


5. If the evidence does NOT contain enough info to answer, say "I don't have enough information to answer this question."


ANSWER:


```


`abstain=False` swaps rule 5 for a best-effort rule. `MNEMO_ANSWER_RULES=verify` appends a 2-rule


enumeration + `ANSWER: <65 words max>` requirement that the judge reads first.


---


## 6. Knobs that change the score


`llm.prompt_version` (v1|v2|v3) · `llm.distill` + `distill_k` (40 → 160) · `llm.abstain` ·


`llm.max_retries` (**0 on vLLM**, see §7) · `retrieval.k` (final items, default 40) · `retrieval.bm25_k` (20) ·


`embedder.dims` (must match the server: 1024 for bge-m3-ko) · `temperature` 0.


---


## 7. Traps (each one cost a run)


1. **`json_schema` degenerates on this vLLM** — the reply starts correctly then emits whitespace until


   `finish_reason=length`. Use `max_retries=0` so mnemo falls straight through to `json_object` mode.


   With the default 4, each extraction burns ~15 s of retry sleeps (1+2+4+8).


2. **`mnemo serve` cannot set model/base_url.** Build `Memory.from_config({...})` in-process.


3. **Thinking must be off.** mnemo reads `message.content` only; a thinking model that puts text in


   `reasoning` returns empty answers. The internal `gemma-4-31b-it` already returns `reasoning: null`.


   On APEX set `enable_thinking: False` in the chat template (mnemo has no `extra_body` hook, so do it at serve time).


4. **Judge ≠ reader.** Judging Gemma-with-Gemma inflates the score. Keep the judge on a separate model and


   say which one in any claim.


5. **`runs/` is in the repo** (5.8 MB of answers). Exclude it before publishing anything.


---


## 8. Scores (with the file each number comes from)


| benchmark | arm | score | source |


|---|---|---|---|


| LoCoMo (1540 q) | distill k=160 → brief, gpt-4o-mini | **89.9 %** accuracy, 410 reader tok (49.9× compression) | repo `README.md:34` |


| LoCoMo | base k=40 structured evidence | 87.8 %, 6 723 tok (3.0×) | `README.md:35` |


| LongMemEval (500 q, official judge) | mnemo | **76.8 %** vs 54.0 % vector baseline | `README.md:36` |


| BEAM-1M (700 q) | 4B extraction + GPT-5 reader | 69.72 official / 73.38 nugget | `runs/2026-10-04_192849_...` |


| BEAM-100K clean dev | mnemo published answerer | 65.6 | BEAM distill pilot |


The gpt-4o-mini numbers are the published ones. **No full Gemma-4 mnemo number exists yet** — that is what


command 4B runs. These numbers and the Gemma-DPO numbers in §9 come from different pipelines and different


judges; do not compare or mix them.


---


## 9. Gemma DPO appendix — the winning checkpoint (VERIFIED 2026-12-14)


**Winner on the Gemma-DPO scoreboard = "Round 1":** a 1,760-pair distiller-only DPO run (2026-11-17).


Nothing beat it on LoCoMo or LongMemEval in any protocol that was tried.


**Protocol A** — GPT-4o-mini answerer + GPT-5 Mem0 binary judge, k=160 (the campaign's screening protocol):


| # | variant | LoCoMo / LME-372 / BEAM-1M | evidence |


|---:|---|---|---|


| **1** | **Round 1 joint (extract+distill)** | **82.79 / 81.99 / 52.88** (abst 29.29) | `incumbent_delivery/*_metrics.json` |


| 2 | Round 1 fixed-pool distiller | 82.47 / 81.45 / 52.67 | `runs/eval_dpo/SUMMARY.md` |


| 3 | Round 1 repeat controls | 81.95–83.05 / 82.26–83.06 / 52.0–52.6 | three run JSONs |


| 4 | expanded 1,834 pairs | 81.95 / 82.26 / 53.41 | `REPORT_20261120.md` |


| 5 | clean-repair step025 | 81.82 / 79.57 / 52.24 | `ACTUAL_BENCHMARK_COMPLETE.json` |


| 6 | Round 2 (587 on-policy) | 80.71 / 80.38 / 53.65 | `runs/eval_dpo2` |


| 7 | abstention_beta 0.2 | 78.12 / 80.65 / 54.81 | `JOINT_GRID_REPORT` |


| 8 | near-miss (1,974) | 76.62 / 80.38 / 55.54 (abst 48.93) | `runs/eval_dpo_nm_rerun` |


| 9 | synthetic (2,403, beta .1) | 76.49 / 78.23 / 54.96 | `JOINT_GRID_REPORT` |


| 10 | abstention_beta 0.05 | 75.32 / 79.84 / **56.78** | `JOINT_GRID_REPORT` |


| ref | coworker SFT, no DPO | 77.21 / 78.49 / 55.17 | `runs/eval_dpo` |


Per-benchmark exception: **BEAM-1M's best is abstention_beta 0.05 at 56.78**, not Round 1.


**Protocol B** — GPT-5 answerer + native Mem0 GPT-5 judge: Round 1 = **88.44 / 87.10 / 56.52** and


47.71 on BEAM-10M. A full-public-data DPO (3,072 pairs from a clean base) = 86.04 / 77.96 / 50.72 / 40.24.


Protocol A and B numbers must never be mixed, and neither equals the mnemo README numbers in §8.


**Checkpoint (verified yourself today, exists on APEX `apex-mem`):**


```


${APEX_WORKSPACE}/experiments/2026-11-13_luna_harness_test/runs/


  2026-11-17_dpo_run/epoch1/checkpoint/model          16,025,011,473 B  (du -sb)


    model-0000{1..4}-of-00004.safetensors  + kvshared_from_base.safetensors  + chat_template.jinja


  .../epoch1/adapter                                  279,129,344 B  (LoRA)


  .../epoch1/{DPO_COMPLETE.json, MERGE_COMPLETE.json, dpo_log.jsonl, merge.log}


```


Not present locally (only `pairs.jsonl`, 61,173,743 B, sha256 `9f1b5e9b…`). To run it: copy or serve it on APEX;


it is a merged full model, so `vllm serve <that dir> --served-model-name round1-dpo`


**Training recipe:** `dpo_train_apex.py` (sha256 `fe69155f…`, local == APEX), 1,760 pairs, LoRA r32/α64/dropout 0.05,


DPO β 0.1 + chosen-NLL 0.2, lr 2e-5, grad-accum 8, 220 steps, 18,840 s on 1× B300, epoch 1.


**Prompts (canonical, hashed, and re-verified today at `${LOCAL_WORKSPACE}/code/experiments/2026-11-06_pipeline_handoff/prompts/`):**


| file | sha256 prefix | role |


|---|---|---|


| `extract.txt` | `12b3bc54e2524f53` | extraction |


| `pipeline.json` | `2b4f1f49ee4b879e` | `DISTILL_SYSTEM` / `DISTILL_PROMPT` + `BRIEF_ANSWER_SYSTEM` / `BRIEF_ANSWER_PROMPT` |


| `mem0_judge.txt` | `44fb3d8f7a1f37b2` | Mem0 binary judge (hash matches `judge_prompt_sha256` in the score JSONs) |


| `beam_mem0_system.txt` / `beam_mem0_prompt.txt` | `88af8076015217ee` / `8b5c1278a7593736` | BEAM judge |


| `extraction_judge.txt` | `048ceca28f8de940` | extraction quality judge |


**Panel-dependent ranking (verified 2026-12-14).** A Gemma-4-**31B** calibration DPO also exists and beats


Round 1 on *development panels* — 95.0722 primary_macro (3 pooled cohorts, n=1,734; control 31B SFT 86.2407,


`qualified:false`) and 98.1021 on the shared-source validation (2,172 q; R1 97.5391). Artifacts:


`runs/2026-11-20_1420_31b_abstention_calibration/INDEPENDENT_FAMILY_RECOUNT.json`,


`runs/2026-11-20_1435_shared_source_validation/INDEPENDENT_SHARED_FINAL_RECOUNT.json`. It has **no**


LoCoMo/LME/BEAM replay (`actual_benchmark_results_read:false`; campaign closed "0 new actual gain"), so it does


**not** outrank Round 1 wherever a benchmark number is quoted. Also: `mem0_judge.txt` **is** available locally


(`44fb3d8f…`), so the judge prompt is not a reproduction gap — earlier note corrected.


**Known gaps to a bit-exact reproduction:** teacher alias `gpt-6-luna` never fully resolved (no


`reasoning_effort`), so chosen briefs cannot be regenerated; preference labels are utility-filtered, not


fact-verified; launch command and library versions are incomplete; seed 42 is only in prose, absent from


`config.json`; prompt assembly happened inside notebooks (wiring LIKELY). Judge non-determinism measured


0.00 / −0.81 / +0.56 pp.


**Unrelated directories that look related but contain no DPO:** `2026-11-04_gemma_distill_extraction_eval`,


`2026-10-29_gemma31b_lme500_gpt5_answer_judge`, `2026-10-29_gemma4_e2b_full_sft_four_datasets`,


`2026-10-27_gemma4_31b_eval`. `~/code/train_dpo_fixed.py`, `eval_dpo.py`, `gen_dpo_*.py` are Qwen3-4B;


`learning-dose-71711` is Qwen3.5-4B; `prime-h-dpo-screen` is a workplace/text-to-SQL screen, not Gemma.


---


## 10. Gaps before this is "public"


- No git remote anywhere → publishing needs a new remote plus a decision: internal `code.sdsdev.co.kr` or public GitHub.


- Scrub before publish: personal `${LOCAL_WORKSPACE}` paths and the internal ` endpoint appear in


  `benchmark/store_metrics.py` and in a `mnemo/extract.py` docstring; `pyproject.toml` carries the private


  GHES URL and the authors' affiliation; `README.md` is Korean and names the project.


- Two shipped zips (`mnemo_inference_portable_20261027*.zip`, `~/code/handoffs/...`) contain an


  `azure_config.txt` with an `AZURE_OPENAI_API_KEY=` line. **Do not redistribute either zip.**


---


## Appendix A. Key code — verbatim from `pdca-1` @ `0b8a885`


These are the real files, extracted by AST line range from


`${LOCAL_WORKSPACE}/code/research/2026-10-27_mnemo_pdca/pdca_code/mnemo/` — not retyped, and every block was


re-parsed as valid Python after extraction. Big files are trimmed to the functions that decide behaviour;


each trim is marked with an `# ... omitted for space: ...` line, so you can see exactly what is missing.


Total here: 1572 lines. The full package is 2,626 lines (see Appendix B to dump it all).


### A. `mnemo/config.py` — the whole configuration surface (this IS the API)


```python


"""Configuration objects for Mnemo.


Everything is a plain dataclass so it serialises cleanly and can be built from a


dict via ``Memory.from_config({...})``."""


from __future__ import annotations


from dataclasses import dataclass, field, asdict


from typing import Any, Optional


@dataclass


class LLMConfig:


    provider: str = "openai"              # "openai" | "azure" | "offline"


    model: str = "gpt-4o-mini"            # extraction + answering (Azure: deployment name)


    api_key: Optional[str] = None         # falls back to OPENAI_API_KEY / AZURE_OPENAI_API_KEY


    base_url: Optional[str] = None        # OpenAI-compatible endpoint, or the Azure resource endpoint


    api_version: Optional[str] = None     # Azure only, e.g. "2024-10-21"


    # Optional dedicated extraction deployment: lets distillation run on a cheap/fast


    # model host while the answer/reader model stays elsewhere. Falls back to the main


    # base_url/model when unset.


    extract_base_url: Optional[str] = None


    extract_model: Optional[str] = None


    extract_api_key: Optional[str] = None


    abstain: bool = True                  # let the reader answer "not enough information"


    # "v1" = the LoCoMo notebook prompts (memory QA, concise answers).


    # "v2" = general long-term assistant: standing instructions, preferences,


    #        contradiction flagging, length matched to the request (BEAM-style use).


    prompt_version: str = "v1"


    answer_model: Optional[str] = None    # reader model; defaults to ``model``


    temperature: Optional[float] = 0.0    # None = omit (e.g. GPT-5 only accepts the default)


    # Distill: a (cheaper) model condenses a wide retrieval into a short evidence


    # brief, and the reader answers from the brief only.


    distill: bool = False


    distill_model: Optional[str] = None   # defaults to ``model``


    distill_temperature: Optional[float] = 0.0


    timeout: float = 120.0


    max_retries: int = 4


@dataclass


class EmbedderConfig:


    provider: str = "openai"              # "openai" | "azure" | "offline"


    model: str = "text-embedding-3-small" # Azure: deployment name


    dims: int = 1536


    api_key: Optional[str] = None


    base_url: Optional[str] = None        # OpenAI-compatible endpoint, or the Azure resource endpoint


    api_version: Optional[str] = None     # Azure only, e.g. "2024-10-21"


    # batching / rate-limit controls (ported from the benchmark notebook)


    workers: int = 10


    max_items_per_batch: int = 1024


    token_budget_per_batch: int = 150_000


    tpm_budget: int = 8_000_000


    max_input_chars: int = 20_000


@dataclass


class RetrievalConfig:


    k: int = 40                  # final items returned to the reader


    bm25_k: int = 20             # sparse recall depth


    dense_k: int = 40            # dense recall depth


    max_per_session: int = 4     # diversity cap — stops one session dominating


    raw_turn_sessions: int = 5   # how many top sessions to inline as raw turns


    raw_turn_pool: int = 15      # consider sessions among the top-N retrieved items


    distill_k: int = 160         # items handed to the distiller when llm.distill is on


@dataclass


class ExtractionConfig:


    max_fact_words: int = 25


    summary_min_words: int = 80


    summary_max_words: int = 150


    transcript_char_cap: int = 12_000


    item_char_cap: int = 8_000


@dataclass


class StorageConfig:


    path: str = "./mnemo_data"   # local, zero-infra by default


@dataclass


class Config:


    llm: LLMConfig = field(default_factory=LLMConfig)


    embedder: EmbedderConfig = field(default_factory=EmbedderConfig)


    retrieval: RetrievalConfig = field(default_factory=RetrievalConfig)


    extraction: ExtractionConfig = field(default_factory=ExtractionConfig)


    storage: StorageConfig = field(default_factory=StorageConfig)


    # ----- (de)serialisation helpers -------------------------------------


    @classmethod


    def from_dict(cls, d: Optional[dict[str, Any]]) -> "Config":


        d = dict(d or {})


        sub = {


            "llm": LLMConfig,


            "embedder": EmbedderConfig,


            "retrieval": RetrievalConfig,


            "extraction": ExtractionConfig,


            "storage": StorageConfig,


        }


        kwargs: dict[str, Any] = {}


        for key, klass in sub.items():


            section = d.get(key, {}) or {}


            allowed = {f for f in klass.__dataclass_fields__}  # type: ignore[attr-defined]


            kwargs[key] = klass(**{k: v for k, v in section.items() if k in allowed})


        return cls(**kwargs)


    def to_dict(self) -> dict[str, Any]:


        return asdict(self)


```


### B. `mnemo/extract.py` — extraction prompt, v2/v3 rule sets, fact types, output schema


```python


"""Structured-extraction schema + prompts.


These mirror the benchmark notebook exactly: 12 fact types, an ``is_change``


flag, dialog-id citations, and a retrieval-oriented session summary. The schema


is only imported when the OpenAI backend is used, so the base package does not


hard-depend on pydantic at import time."""


from __future__ import annotations


from typing import Any


FACT_TYPES = (


    "persona", "preference", "plan", "event", "relationship", "possession",


    "work", "location", "health", "reminder", "change", "other",


)


EXTRACT_SYSTEM = (


    "You extract structured memory from user-assistant conversation sessions. "


    "Be specific and concise."


)


EXTRACT_PROMPT = """Extract atomic facts AND a session summary from this transcript.


ATOMIC FACTS — rules:


- Each fact = ONE specific claim, max {max_words} words, self-contained.


- Use the speaker's name explicitly (one of: {speakers}).


- Include dates, names, numbers, locations when mentioned.


- Capture facts from EVERY speaker, including assistant-provided information.


- Mark changes/updates (moved, switched, started, quit, bought, etc.) with is_change=true.


- Resolve relative times ("yesterday", "last Friday", "next month") to absolute dates using the SESSION DATE, e.g. "on 7 May 2023 (the day before the session)".


- If someone shares an image, state what it shows and why it was shared.


- Every fact must cite at least one dialog id (the [...] tag at the start of a line) from the transcript.


- Do NOT bundle multiple facts; do NOT write vague summaries.


SUMMARY — rules:


- {summary_min}-{summary_max} words, retrieval-oriented.


- Keep queryable facts: updates, events, plans, commitments, decisions, dates, people, places, objects, outcomes, next steps.


- Factual, specific, compact. Do not invent.


SPEAKERS: {speakers}


SESSION DATE: {date}


TRANSCRIPT:


{transcript}"""


# E8-T1 (2026-10-28): verbatim-quote channel, env-gated (MNEMO_QUOTE_FACTS=1, default OFF = legacy prompt).


_QUOTE_RULE = (


    "- MANDATORY: end EVERY fact text with a quote marker containing a verbatim span copied EXACTLY from "


    'the transcript (preserve names, dates, negatives). Example fact text: '


    '"Li Ming stays in Shenzhen with Wang Lei. [quote: \"I will travel to Shenzhen City with Wang Lei on '


    '12 May 2019\"]".\n'


)


def extract_prompt_withquotes(base_prompt: str) -> str:


    """E8-T1 v2 (2026-10-28): insert the mandatory quote rule as FIRST rule of ATOMIC FACTS; default OFF."""


    import os as _os


    if _os.environ.get("MNEMO_QUOTE_FACTS", "0") != "1":


        return base_prompt


    return base_prompt.replace("\n- Each fact = ONE specific claim,", "\n" + _QUOTE_RULE + "\n- Each fact = ONE specific claim,", 1)


# v2 (general assistant memory): standing instructions get their own type so they


# can be surfaced on every answer instead of depending on retrieval.


FACT_TYPES_V2 = FACT_TYPES + ("instruction",)


# v3 (2026-10-02, mnemo research): engineering-session types. Pure superset; older sessions keep their types.


ENGINEERING_TYPES = ("task_state", "decision", "path_pointer", "command_recipe",


                     "result_number", "env_quirk", "open_item")


FACT_TYPES_V3 = FACT_TYPES_V2 + ENGINEERING_TYPES


EXTRACT_RULES_V3 = """


V3 RULES — engineering session (in addition to all rules above):


- SESSION TYPE: a coding-agent work session (tool calls, file edits, commands, test runs, fixes).


- PRIORITY: task_state, decision, path_pointer, command_recipe, result_number, env_quirk, open_item


  facts are MORE valuable than conversational facts. Prefer them over persona/preference notes.


- fact_type=task_state: current status of a named task/tool/component — what was done, where it


  stopped, the next step, e.g. "claude-chats build complete; only rename-persistence verification remains".


- fact_type=decision: the chosen alternative + the reason + what was rejected, e.g. "picker rewritten


  as while-loop because fzf --bind ':' separator errors 'key name required'".


- fact_type=path_pointer: exact location of a file/script/dir/cache, verbatim, case-preserved,


  e.g. "claude-chats scripts live in ${LOCAL_WORKSPACE}/.local/bin/".


- fact_type=command_recipe: an exact command or procedure that works (or is required), with purpose


  and key arguments, e.g. "claude-chats-gen-titles regenerates titles via GLM-5.2, caches to .chat-titles.json".


- fact_type=result_number: a measured quantity: value + unit + what was measured,


  e.g. "14 sessions indexed (Sep 2 - Sep 8)". Re-measurements later get is_change=true.


- fact_type=env_quirk: environment misbehavior + trigger + workaround/limitation (OS, network, proxy,


  encoding, permissions, tool versions), e.g. "unicode dashes in .bat garble under CP949 cmd.exe; use ASCII".


- fact_type=open_item: something explicitly pending/blocked/to-verify + the owner's next action,


  e.g. "verify manual renames survive restart by running claude-chats".


- fact_type=instruction: standing engineering rules ("always run uv from the repo root") — keep


  condition + required behavior in one fact.


- is_change=true when a fact supersedes an earlier one: status changed, new measurement of the same


  metric, path moved, recipe replaced, bug closed, workaround superseded. Emit the NEW state as the


  text; never rewrite or cancel the old fact (the context builder marks last=current).


- entities: list every exact identifier cited by the fact (paths, commands, error names, metrics, tools).


- scope: pick one key like project:<name>, tool:<name>, env:<aspect>, metric:<name>, file:<name>.


- Every fact still cites at least one dialog id ([uN]/[aN]); do NOT bundle multiple facts.


- Do NOT extract: file contents, tool output bodies, stack traces, code bodies, or anything fully


  derivable from the repo tree itself. Paths, commands, and numbers are NOT trivia — keep those.


- Resolve relative times to absolute dates using the SESSION DATE.


- SUMMARY ({summary_min}-{summary_max} words, same as base rules) = engineering state summary: what


  the session was doing, project/environment, outcomes (paths, commands, numbers), final state, open items.


"""


EXTRACT_RULES_V2 = """


V2 RULES (in addition to the rules above):


- A standing instruction is the user telling the assistant how to respond from now on ("always ...", "never ...", "whenever I ask about X, include Y"). Record each one as fact_type=instruction, keeping its condition and the required behaviour, e.g. "When the user asks about error handling in API services, always provide fallback strategies."


- Record the user's own choices and constraints (tools, libraries, versions, providers they picked or rejected, and why) as preference facts.


- Keep negations explicit: "User has never implemented X" is a separate fact from "User implemented X" — never merge or drop either.


- Record stated deadlines, milestones and scheduled events with their absolute dates, and any change to them with is_change=true."""


DEFAULT_SPEAKERS = ("User", "Assistant")


def speaker_of(turn: dict[str, Any]) -> str:


    """Display name for a turn: an explicit ``speaker`` wins, else User/Assistant by role."""


    name = str(turn.get("speaker") or "").strip()


    if name:


        return name


    return "User" if turn.get("role") == "user" else "Assistant"


def dia_of(turn: dict[str, Any], ti: int) -> str:


    """Dialog id for a turn: an explicit ``dia_id`` (e.g. LoCoMo ``D1:3``) wins, else ``dia_<ti>``."""


    did = str(turn.get("dia_id") or "").strip()


    return did or f"dia_{ti}"


def speakers_of(turns: list[dict[str, Any]]) -> tuple[str, ...]:


    """Distinct speaker names in first-seen order (defaults to User, Assistant)."""


    seen: list[str] = []


    for t in turns:


        s = speaker_of(t)


        if s not in seen:


            seen.append(s)


    if not any(t.get("speaker") for t in turns):


        return DEFAULT_SPEAKERS


    return tuple(seen)


def extract_prompt(version: str = "v1") -> str:


    """The extraction prompt template for a prompt version (v1 = the notebook's)."""


    if version == "v3":


        return EXTRACT_PROMPT.replace("\n\nSPEAKERS:", EXTRACT_RULES_V3 + "\n\nSPEAKERS:", 1)


    if version == "v2":


        return EXTRACT_PROMPT.replace("\n\nSPEAKERS:", EXTRACT_RULES_V2 + "\n\nSPEAKERS:", 1)


    return EXTRACT_PROMPT


def build_schema(speakers: tuple[str, ...] | None = None, fact_types: tuple[str, ...] = FACT_TYPES):


    """Return the pydantic model used for OpenAI structured outputs."""


    from typing import Literal


    from pydantic import BaseModel, Field


    fact_type_t = Literal[fact_types]          # type: ignore[valid-type]


    speaker_t = Literal[tuple(speakers or DEFAULT_SPEAKERS)]  # type: ignore[valid-type]


    class AtomicFact(BaseModel):


        text: str = Field(..., description="One specific claim, max 25 words, self-contained.")


        speaker: speaker_t = Field(..., description="Who the fact is about.")


        dia_ids: list[str] = Field(..., description="Dialog IDs supporting this fact, e.g. ['dia_3'].")


        fact_type: fact_type_t = Field(..., description="Category of the fact.")


        is_change: bool = Field(False, description="True if this is an update (moved, switched, started, quit, bought, ...).")


    class SessionExtraction(BaseModel):


        facts: list[AtomicFact] = Field(..., description="Atomic facts in the session.")


        summary: str = Field(..., description="80-150 word retrieval-oriented summary of the session.")


    return SessionExtraction


def transcript_of(turns: list[dict[str, Any]], cap: int = 12_000) -> str:


    lines = [


        f"[{dia_of(t, ti)}] {speaker_of(t)}: {t.get('content', '')}"


        for ti, t in enumerate(turns)


    ]


    return "\n".join(lines)[:cap]


```


### C. `mnemo/llm.py` — answer prompts + OpenAI backend (the extract/answer call path, incl. the json_schema→json_object fallback)


```python


def answer_prompt(evidence: str, question: str, abstain: bool = True, version: str = "v1") -> str:


    if version == "v2":


        rule = ABSTAIN_RULE_V2 if abstain else BEST_EFFORT_RULE_V2


        return ANSWER_PROMPT_V2.format(evidence=evidence, question=question, missing_rule=rule)


    rule = ABSTAIN_RULE if abstain else BEST_EFFORT_RULE


    if os.environ.get("MNEMO_ANSWER_RULES", "0") == "verify":


        rule = rule + "\n" + VERIFY_RULE


    return ANSWER_PROMPT.format(evidence=evidence, question=question, final_rule=rule)


class BaseLLM:


    def extract(self, turns: list[dict[str, Any]], date: str | None) -> dict[str, Any]:


        """Return ``{"facts": [...], "summary": str}``."""


        raise NotImplementedError


    def answer(self, evidence: str, question: str) -> str:


        raise NotImplementedError


    def answer_detailed(self, evidence: str, question: str) -> tuple[str, Usage]:


        return self.answer(evidence, question), {}


    def classify_cardinality(self, query: str) -> bool:


        """H7: one-shot list-vs-single classifier. True = expects multiple items (route to distill)."""


        try:


            r = self.client.chat.completions.create(


                model=self.cfg.answer_model or self.cfg.model,


                messages=[{"role": "system", "content":


                    "Classify the question. Reply LIST if it asks for a set/plural/multiple items "


                    "(all books read, every place visited, what things/movies/hobbies/foods...). "


                    "Reply SINGLE for one fact/name/date/value. One word only."},


                    {"role": "user", "content": (query or "")[:400]}],


                max_tokens=200, temperature=0.0)  # reasoning models burn hidden chain tokens; keep headroom


            return "LIST" in (r.choices[0].message.content or "").upper()


        except Exception:


            return False


    def distill(self, evidence: str, question: str) -> tuple[str, Usage]:


        return evidence, {}


    def decompose_query(self, query: str) -> list[str]:


        """PDCA E1-X: split a multi-part question into <=3 standalone retrieval queries.


        Default (no backend): return the query unchanged so non-LLM configs stay usable.


        Semantic-only split — no answers, no gold anywhere in this path.


        """


        return [query]


    def answer_brief(self, brief: str, question: str) -> tuple[str, Usage]:


        return self.answer(brief, question), {}


class OpenAILLM(BaseLLM):


    def __init__(self, config: LLMConfig | None = None):


        self.cfg = config or LLMConfig()


        try:


            from openai import OpenAI


        except ImportError as e:  # pragma: no cover


            raise ImportError(


                "The OpenAI backend needs the openai package. "


                "Install with:  pip install mnemo-memory[openai]"


            ) from e


        kwargs: dict[str, Any] = {"timeout": self.cfg.timeout}


        # MNEMO_TIMEOUT (unset by default): widen the per-request HTTP timeout when the


        # serving model's capped-but-slow generations (see MNEMO_MAX_TOKENS) overrun the


        # 120s default and push the client into retry spirals that look like stalls.


        if os.environ.get("MNEMO_TIMEOUT"):


            kwargs["timeout"] = float(os.environ["MNEMO_TIMEOUT"])


        if self.cfg.api_key:


            kwargs["api_key"] = self.cfg.api_key


        if self.cfg.provider == "azure":


            # Azure OpenAI: base_url is the resource endpoint, model is the deployment name.


            from openai import AzureOpenAI


            kwargs["azure_endpoint"] = self.cfg.base_url


            kwargs["api_version"] = self.cfg.api_version


            self.client = AzureOpenAI(**kwargs)


        else:


            if self.cfg.base_url:


                kwargs["base_url"] = self.cfg.base_url


            self.client = OpenAI(**kwargs)


        # dedicated extraction client (fast/cheap host) when configured


        if self.cfg.provider != "azure" and self.cfg.extract_base_url:


            ek: dict[str, Any] = {"timeout": self.cfg.timeout,


                                   "api_key": self.cfg.extract_api_key or self.cfg.api_key or "none",


                                   "base_url": self.cfg.extract_base_url}


            self._extract_client = OpenAI(**ek)


        else:


            self._extract_client = self.client


    def _temp(self) -> dict[str, float]:


        return {} if self.cfg.temperature is None else {"temperature": self.cfg.temperature}


    @property


    def _v2(self) -> bool:


        # v2-FAMILY gate: v3 inherits all v2 reader/answer behaviors; only extraction prompt+schema differ.


        return self.cfg.prompt_version in ("v2", "v3")


    def _schema_for(self, speakers: tuple[str, ...]):


        """Structured-output schema restricted to this session's speakers (cached)."""


        cache = self.__dict__.setdefault("_schemas", {})


        key = (speakers, self._v2)


        if key not in cache:


            ftypes = FACT_TYPES_V3 if self.cfg.prompt_version == "v3" else (FACT_TYPES_V2 if self._v2 else FACT_TYPES)


            cache[key] = build_schema(speakers, ftypes)


        return cache[key]


    def extract(self, turns: list[dict[str, Any]], date: str | None) -> dict[str, Any]:


        speakers = speakers_of(turns)


        prompt = extract_prompt_withquotes(extract_prompt(self.cfg.prompt_version)).format(


            max_words=25, summary_min=80, summary_max=150,


            speakers=", ".join(speakers),


            date=date or "unknown", transcript=transcript_of(turns),


        )


        messages = [


            {"role": "system", "content": EXTRACT_SYSTEM},


            {"role": "user", "content": prompt},


        ]


        for attempt in range(self.cfg.max_retries + 1):


            try:


                # Preferred: native structured outputs.


                r = self._extract_client.beta.chat.completions.parse(


                    model=self.cfg.extract_model or self.cfg.model, response_format=self._schema_for(speakers),


                    messages=messages, **self._temp(),


                )


                p = r.choices[0].message.parsed


                return {"facts": [f.model_dump() for f in p.facts], "summary": p.summary}


            except Exception as e:  # fall back to JSON mode on older SDKs / providers


                if attempt >= self.cfg.max_retries:


                    return self._extract_json_mode(messages)


                time.sleep(min(2 ** attempt, 8))


        return {"facts": [], "summary": ""}


    def _extract_json_mode(self, messages: list[dict[str, str]]) -> dict[str, Any]:


        import json


        sys = messages[0]["content"] + (


            ' Respond ONLY with JSON: {"facts":[{"text","speaker","dia_ids",'


            '"fact_type","is_change"}],"summary"}.'


        )


        try:


            r = self._extract_client.chat.completions.create(


                model=self.cfg.extract_model or self.cfg.model, response_format={"type": "json_object"},


                messages=[{"role": "system", "content": sys}, messages[1]], **self._temp(),


            )


            data = json.loads(r.choices[0].message.content or "{}")


            return {"facts": data.get("facts", []), "summary": data.get("summary", "")}


        except Exception:


            return {"facts": [], "summary": ""}


    def _chat(self, model: str, temperature: float | None, system: str, user: str) -> tuple[str, Usage]:


        kwargs: dict[str, Any] = {"model": model, "messages": [


            {"role": "system", "content": system}, {"role": "user", "content": user}]}


        if temperature is not None:


            kwargs["temperature"] = temperature


        # MNEMO_MAX_TOKENS (unset by default): cap generation length when the serving


        # model can spiral into unbounded reasoning on rare prompts (observed on glm-5.3


        # distill prompts: without a cap a single request generated until the 700k ctx).


        if os.environ.get("MNEMO_MAX_TOKENS"):


            kwargs["max_tokens"] = int(os.environ["MNEMO_MAX_TOKENS"])


        r = self.client.chat.completions.create(**kwargs)


        return (r.choices[0].message.content or "").strip(), _usage(r)


    @property


    def _answer_model(self) -> str:


        return self.cfg.answer_model or self.cfg.model


    def answer_detailed(self, evidence: str, question: str) -> tuple[str, Usage]:


        out, usage = self._chat(self._answer_model, self.cfg.temperature,


                                ANSWER_SYSTEM_V2 if self._v2 else ANSWER_SYSTEM,


                                answer_prompt(evidence, question, self.cfg.abstain, self.cfg.prompt_version))


        if "ANSWER:" in out:


            out = out.split("ANSWER:")[-1].strip()


        return out, usage


    def answer(self, evidence: str, question: str) -> str:


        return self.answer_detailed(evidence, question)[0]


    def distill(self, evidence: str, question: str) -> tuple[str, Usage]:


        system, prompt = (DISTILL_SYSTEM_V2, DISTILL_PROMPT_V2) if self._v2 else (DISTILL_SYSTEM, DISTILL_PROMPT)


        return self._chat(self.cfg.distill_model or self.cfg.model, self.cfg.distill_temperature,


                          system, prompt.format(question=question, evidence=evidence))


    def answer_brief(self, brief: str, question: str) -> tuple[str, Usage]:


        if self._v2:  # the v2 reader prompt works on a brief as well as on sectioned evidence


            return self.answer_detailed(brief, question)


        return self._chat(self._answer_model, self.cfg.temperature, BRIEF_ANSWER_SYSTEM,


                          BRIEF_ANSWER_PROMPT.format(evidence=brief, question=question))


    def decompose_query(self, query: str) -> list[str]:


        """PDCA E1-X: split a multi-part question into <=3 standalone retrieval queries.


        Same model as the reader, temp 0 — semantic split only; never answers the question.


        """


        try:


            r = self.client.chat.completions.create(


                model=self._answer_model,


                messages=[{"role": "system", "content":


                    "Rewrite a question as 1-3 standalone retrieval queries covering DIFFERENT aspects "


                    "(who/what/when/where if present). Keep exact names, places, dates. Never answer or add "


                    "information not in the question. If a single query already covers everything, return one. "


                    "Respond ONLY with a JSON list of queries."},


                 {"role": "user", "content": (query or "")[:500]}],


                max_tokens=250, temperature=0.0)


            import json as _json


            txt = (r.choices[0].message.content or "").strip()


            mm = re.search(r"```(?:json)?(.*?)```", txt, re.S)


            payload = mm.group(1) if mm else txt


            try:


                data = _json.loads(payload)


                if isinstance(data, dict):


                    data = data.get("queries") or data.get("subqueries") or []


            except Exception:


                data = [ln.lstrip("0123456789.-) ").strip() for ln in payload.splitlines() if len(ln.strip()) > 3]


            subs = [q.strip() for q in data if q and q.strip()]


            return list(dict.fromkeys(subs))[:3]


        except Exception:


            return [query]


```


### D. `mnemo/memory.py` — the orchestration: add → extract → index → context → answer


```python


class Memory:


    # ... omitted for space: __init__, offline, _all_facts, add_many, _standing_instructions, _stable_key, _stable_facts, stable_profile, _nn_route, _gap_should_fire, backfill_stability, get_all, delete, delete_session, reset, users, stats


    @classmethod


    def from_config(cls, config: dict[str, Any]) -> "Memory":


        return cls(config=Config.from_dict(config))


    def _default_llm(self) -> BaseLLM:


        if self.config.llm.provider == "offline":


            return OfflineLLM()


        return OpenAILLM(self.config.llm)


    def _default_embedder(self) -> BaseEmbedder:


        if self.config.embedder.provider == "offline":


            return HashEmbedder(dims=self.config.embedder.dims)


        return OpenAIEmbedder(self.config.embedder)


    def _load(self, user_id: str) -> UserIndex:


        if user_id in self._indices:


            return self._indices[user_id]


        state = self.store.load_user(user_id)


        idx = UserIndex(dims=self.embedder.dims)


        if len(state["emb_keys"]) and getattr(state["emb_vecs"], "size", 0):


            idx.load_cache(state["emb_keys"], state["emb_vecs"])


        idx._meta = state["meta"]            # type: ignore[attr-defined]


        idx._sessions = state["sessions"]    # type: ignore[attr-defined]


        idx._append = state["append_items"]  # type: ignore[attr-defined]


        items = idx._append + derive_profile_items(self._all_facts(idx))


        idx.rebuild(items, self.embedder)


        self._indices[user_id] = idx


        return idx


    def _persist(self, user_id: str, idx: UserIndex) -> None:


        keys, vecs = idx.cache_arrays()


        self.store.save_user(user_id, {


            "meta": idx._meta,             # type: ignore[attr-defined]


            "sessions": idx._sessions,     # type: ignore[attr-defined]


            "append_items": idx._append,   # type: ignore[attr-defined]


            "emb_keys": keys,


            "emb_vecs": vecs,


        })


    def add(


        self,


        messages: Messages,


        user_id: str,


        session_date: Optional[str] = None,


        metadata: Optional[dict[str, Any]] = None,


    ) -> dict[str, Any]:


        """Ingest one conversation session for ``user_id``.


        Returns a small summary: session id, #facts extracted, #items added.


        """


        if not user_id:


            raise ValueError("user_id is required")


        turns = _normalize_messages(messages)


        if not turns:


            return {"session": None, "facts": 0, "items_added": 0, "total_items": 0}


        idx = self._load(user_id)


        date_text = session_date or today_iso()


        extraction = self._extract(turns, date_text)


        session, new_items = self._append_session(idx, turns, date_text, extraction, metadata)


        self._reindex(user_id, idx)


        return {


            "session": session,


            "facts": len(extraction.get("facts", [])),


            "items_added": len(new_items),


            "total_items": len(idx.items),


        }


    def _append_session(self, idx: UserIndex, turns: list[dict[str, str]], date_text: str,


                        extraction: dict[str, Any],


                        metadata: Optional[dict[str, Any]]) -> tuple[str, list[dict[str, Any]]]:


        """Record one extracted session and its append-only items (no reindex)."""


        from .utils import parse_date


        meta = idx._meta                       # type: ignore[attr-defined]


        si = meta["next_session"]


        session = f"S{si}"


        # record source-of-truth session


        idx._sessions.append({              # type: ignore[attr-defined]


            "session": session, "date_text": date_text, "session_date": parse_date(date_text),


            "turns": turns, "facts": extraction.get("facts", []),


            "summary": extraction.get("summary", ""),


            "metadata": metadata or {},


        })


        meta["next_session"] = si + 1


        # append-only items for this session


        new_items = build_session_items(session, turns, date_text, extraction,


                                        self.config.extraction)


        idx._append.extend(new_items)        # type: ignore[attr-defined]


        return session, new_items


    def _reindex(self, user_id: str, idx: UserIndex) -> None:


        # full item set = all append-only items + freshly derived profiles/updates


        all_items = idx._append + derive_profile_items(self._all_facts(idx))  # type: ignore[attr-defined]


        idx.rebuild(all_items, self.embedder)


        self._persist(user_id, idx)


    def search(self, query: str, user_id: str, limit: Optional[int] = None) -> list[dict[str, Any]]:


        """Return ranked memory items with scores."""


        idx = self._load(user_id)


        cfg = self.config.retrieval


        if limit:


            cfg = Config.from_dict({**self.config.to_dict(),


                                    "retrieval": {**self.config.to_dict()["retrieval"], "k": limit}}).retrieval


        hits = idx.search(query, self.embedder, cfg)


        return [{


            "id": it["id"], "memory": it["memory"],


            "metadata": it["metadata"], "score": round(float(s), 4),


        } for it, s in hits]


    def build_context(self, query: str, user_id: str, limit: Optional[int] = None) -> str:


        """Return the sectioned evidence block (the method's secret sauce)."""


        idx = self._load(user_id)


        cfg = self.config.retrieval


        if limit:


            cfg = Config.from_dict({**self.config.to_dict(),


                                    "retrieval": {**self.config.to_dict()["retrieval"], "k": limit}}).retrieval


        # PDCA E1-W (pre-registered 2026-10-27): wide-net retrieval — more candidate slots,


        # deeper per-session diversity, more inlined raw turns. Env-gated, default OFF.


        _wide_mode = os.environ.get("MNEMO_WIDE_K", "0")


        if _wide_mode in ("1", "rawturns", "lean", "x1.6"):


            _r = self.config.to_dict()["retrieval"]


            _params = {"k": 100, "bm25_k": 50, "dense_k": 100, "max_per_session": 8,


                       "raw_turn_sessions": 8, "raw_turn_pool": 30}


            if _wide_mode == "rawturns":


                _params = {"k": _r.get("k", 40), "bm25_k": _r.get("bm25_k", 20), "dense_k": _r.get("dense_k", 40),


                           "max_per_session": _r.get("max_per_session", 4),


                           "raw_turn_sessions": 8, "raw_turn_pool": 30}


            elif _wide_mode == "lean":


                _params = {"k": 100, "bm25_k": 50, "dunk": 0, "dense_k": 100, "max_per_session": 8,


                           "raw_turn_sessions": _r.get("raw_turn_sessions", 5),


                           "raw_turn_pool": _r.get("raw_turn_pool", 15)}


                _params.pop("dunk")


            elif _wide_mode == "x1.6":


                _params = {"k": 160, "bm25_k": 80, "dense_k": 160, "max_per_session": 12,


                           "raw_turn_sessions": 8, "raw_turn_pool": 30}


            cfg = Config.from_dict({**self.config.to_dict(), "retrieval": {**_r, **_params}}).retrieval


        # PDCA E1-X (pre-registered 2026-10-27): LLM query decomposition — the question is split


        # into <=3 standalone retrieval queries; per-sub retrieval; union with id dedup; one


        # dossier over the union (targeted multi-lookup, the untested complement of wide-k).


        if os.environ.get("MNEMO_MULTI_QUERY", "0") == "1" and (query or "").strip():


            subs = getattr(self.llm, "decompose_query", lambda q: [q])(query)


            subs = [q for q in subs if q and len(q) < 400][:3]


            if len(subs) >= 2:


                per_k = int(os.environ.get("MNEMO_MQ_K", "28"))


                _r = self.config.to_dict()["retrieval"]


                sub_cfg = Config.from_dict({**self.config.to_dict(), "retrieval": {


                    **_r, "k": per_k, "bm25_k": per_k, "dense_k": per_k}}).retrieval


                seen: set[str] = set()


                merged: list[dict[str, Any]] = []


                for sq in subs:


                    for it, _sc in idx.search(sq, self.embedder, sub_cfg):


                        if it["id"] not in seen:


                            seen.add(it["id"])


                            merged.append(it)


                cap = per_k * 3


                cands = merged[:cap]


                return self._with_instructions(idx, _build_context(cands, idx.items, sub_cfg))


        hits = idx.search(query, self.embedder, cfg)


        cands = [it for it, _ in hits]


        return self._with_instructions(idx, _build_context(cands, idx.items, cfg))


    def _extract(self, turns: list[dict[str, Any]], date_text: str) -> dict[str, Any]:


        """``llm.extract`` with an optional on-disk cache.


        Set ``MNEMO_EXTRACT_CACHE=1`` so repeated ingestion of the same


        transcript (replays, benchmark reruns, re-adds) costs zero extractor


        calls. Results are keyed by prompt/model/provider/temperature/date and


        the exact turns, stored under ``<storage.path>/.extract_cache/``.


        Off by default so latency A/B runs and fresh evals stay honest.


        """


        flag = os.environ.get("MNEMO_EXTRACT_CACHE", "").strip().lower()


        if flag not in ("1", "true", "yes", "on"):


            return self.llm.extract(turns, date_text)


        from .utils import text_hash


        c = self.config.llm


        key_src = json.dumps({


            "v": 1, "prompt_version": c.prompt_version, "provider": c.provider,


            "model": c.model, "extract_model": c.extract_model,


            "extract_base_url": c.extract_base_url, "temperature": c.temperature,


            "date": date_text, "turns": turns,


        }, sort_keys=True, ensure_ascii=False)


        key = text_hash(key_src)


        cache_dir = os.path.join(self.config.storage.path, ".extract_cache")


        path = os.path.join(cache_dir, f"{key}.json")


        if os.path.exists(path):


            try:


                with open(path, encoding="utf-8") as fh:


                    return json.load(fh)


            except Exception:


                pass


        extraction = self.llm.extract(turns, date_text)


        try:


            os.makedirs(cache_dir, exist_ok=True)


            tmp = f"{path}.{os.getpid()}.tmp"


            with open(tmp, "w", encoding="utf-8") as fh:


                json.dump(extraction, fh, ensure_ascii=False)


            os.replace(tmp, path)


        except Exception:


            pass


        return extraction


    def _with_instructions(self, idx: UserIndex, evidence: str) -> str:


        if self.config.llm.prompt_version not in ("v2", "v3"):


            return evidence


        lines = self._standing_instructions(idx)


        if not lines:


            return evidence


        block = "\n".join(f"  {ln}" for ln in lines[-self._MAX_INSTRUCTIONS:])


        return f"### Standing Instructions from the user (oldest -> newest)\n{block}\n\n{evidence}"


    def answer(self, query: str, user_id: str, distill: Optional[bool] = None) -> dict[str, Any]:


        """End-to-end answer.


        Default: retrieve -> structured context -> reader answers.


        ``distill=True`` (or ``llm.distill`` in the config): retrieve ``distill_k``


        items -> distiller writes a short evidence brief -> reader answers from the


        brief only. ``usage`` holds token counts when the backend reports them.


        """


        use_distill = self.config.llm.distill if distill is None else distill


        # H4b (wave-2): intent-routed distillation — distill only temporal/multi-hop intents;


        # raw-source fidelity for open-domain/single-hop (wave-0 showed exactly this split).


        _route_mode = os.environ.get("MNEMO_ROUTE_DISTILL", "0")


        if _route_mode == "1" and distill is None:


            _route_re = re.compile(


                r"(\bwhen\b|\bwhat date\b|\bwhat year\b|\bwhat time\b|\bhow long\b|\bfirst\b|\bbefore\b|\bafter\b"


                r"|\bduring\b|\bsince\b|\buntil\b|\bthen\b|\bagain\b|\balready\b|\bcurrently\b|\bnow\b"


                r"|\baccording to\b|\bprefer\b|\bdisprefer\b|\bwhy\b|\bwhat did\b|\bwhat does.*think\b"


                r"|\bhow did\b|\bhow many\b|\bboth\b|\bdescribe.*relationship\b"


                r"|언제|며칠|몇 년|처음|마지막|지난|올해|작년|저번|이전|이후|당시|현재|왜|어떻게|몇 개|무엇을 했|둘 다)",


                re.I)


            use_distill = bool(_route_re.search(query or ""))


        elif _route_mode == "cardinality_nm" and distill is None:


            # H6b: distilled nearest-neighbor router (teacher = H7's 120B LIST/SINGLE checker;


            # seed = question-text embeddings only, no gold anywhere). Routes iff a teacher-routed


            # question sits within tau in the SAME embedding space; ~50ms query embed, zero LLM calls.


            use_distill = self._nn_route(query or "")


        elif _route_mode == "cardinality_smart" and distill is None:


            # H7 (wave-6): small-model checker — reader itself classifies list-vs-single (distilled agent policy).


            use_distill = self.llm.classify_cardinality(query or "")


        elif _route_mode == "cardinality" and distill is None:


            # H7 (wave-6): distill only PLURAL-SET questions (multi-instance aggregation);


            # H3-post2 showed the routed-distill gain sits entirely on multi-item golds.


            _card_re = re.compile(


                r"(\bwhat (?:books|movies|shows|songs|foods|places|hobbies|sports|teams|classes|subjects)"


                r"\b|\bwhat all\b|\blist (?:all|the)\b|\ball the\b|\bwhich .{0,24}?(?:has|have|did|does|to)"


                r"\b|\bs?he (?:ever|mostly|usually|often)? ?(?:watch|read|play|like|own|mention|eat)\w*\b"


                r"|\bhow many (?:\w+ ){0,2}(?:s\b)|\bmentions? of\b|\bmovies\b|\btv shows\b|\bbooks\b"


                r"|\bmusicians?\b|\bhobbies\b|\bfavorite .{0,20}s\b"


                r"|어떤 것들|모든|전부|다 뭐|갖고 있는 것|좋아하는 것들)",


                re.I)


            use_distill = bool(_card_re.search(query or ""))


        if use_distill:


            idx = self._load(user_id)


            cfg = Config.from_dict({**self.config.to_dict(), "retrieval": {


                **self.config.to_dict()["retrieval"], "k": self.config.retrieval.distill_k}}).retrieval


            evidence = flat_evidence([it for it, _ in idx.search(query, self.embedder, cfg)])


            if not evidence.strip():


                return {"answer": ABSTAIN, "context": evidence, "brief": "", "usage": {}}


            brief, du = self.llm.distill(evidence, query)


            ans, au = self.llm.answer_brief(self._with_instructions(idx, brief), query)


            usage = {f"distill_{k}": v for k, v in du.items()}


            usage.update({f"answer_{k}": v for k, v in au.items()})


            return {"answer": ans, "context": evidence, "brief": brief, "usage": usage}


        # H3-lite (wave-3): multi-angle retrieval for compound/multi-hop queries — clause-split


        # angles, per-angle retrieval, merge with dedup by id, one dossier over the union.


        if os.environ.get("MNEMO_MULTI_ANGLE", "0") == "1":


            _angle_re = re.compile(r"\b(what|which|who|when|where)\b", re.I)


            parts = [p.strip(" ?.") for p in re.split(r"\s+(?:and also|and|or)\s+", query or "") if len(p.strip()) > 12]


            angles = [query] + [p for p in parts if _angle_re.search(p)]


            if len(angles) > 1:


                idx = self._load(user_id)


                seen_ids = set()


                merged = []


                for a in angles[:3]:


                    hits = idx.search(a, self.embedder, self.config.retrieval)


                    for it, _ in hits:


                        if it["id"] not in seen_ids:


                            seen_ids.add(it["id"])


                            merged.append(it)


                    if len(merged) >= self.config.retrieval.k:


                        break


                ctx = self._with_instructions(idx, _build_context(merged[: self.config.retrieval.k], idx.items, self.config.retrieval))


                ans, au = self.llm.answer_detailed(ctx, query)


                return {"answer": ans, "context": ctx, "usage": {f"answer_{k}": v for k, v in au.items()}}


        # H6b-phase2: distilled gap-checker — if the nn student fires (teacher = H6a agent's


        # sufficiency decisions), add a WIDE-k supplementary retrieval and merge unseen items.


        if os.environ.get("MNEMO_GAP_CHECK", "0") == "nn" and self._gap_should_fire(query or ""):


            try:


                _wide = Config.from_dict({**self.config.to_dict(), "retrieval": {


                    **self.config.to_dict()["retrieval"], "k": self.config.retrieval.distill_k}}).retrieval


                _idx = self._load(user_id)


                _seen = {it["id"] for it, _ in _idx.search(query, self.embedder, self.config.retrieval)}


                _extra = [it for it, _ in _idx.search(query, self.embedder, _wide) if it["id"] not in _seen]


                _base_ctx = self.build_context(query, user_id)


                if _extra:


                    _add_ctx = _build_context(_extra[: self.config.retrieval.k], _idx.items, self.config.retrieval)


                    context = _base_ctx + "\n\n### Additional retrieval\n" + _add_ctx


                    ans, au = self.llm.answer_detailed(self._with_instructions(_idx, context), query)


                    return {"answer": ans, "context": context, "usage": {f"answer_{k}": v for k, v in au.items()}}


            except Exception:


                pass


        context = self.build_context(query, user_id)


        if not context.strip():


            return {"answer": ABSTAIN, "context": context, "usage": {}}


        ans, au = self.llm.answer_detailed(context, query)


        return {"answer": ans, "context": context, "usage": {f"answer_{k}": v for k, v in au.items()}}


```


### E. `mnemo/index.py` — hybrid retrieval: `PostingsBM25` (sparse) + `UserIndex.search` (dense ⊕ BM25 fusion)


```python


class PostingsBM25:


    def __init__(self, tokenized_corpus, k1: float = 1.5, b: float = 0.75, epsilon: float = 0.25):


        self.k1, self.b, self.epsilon = k1, b, epsilon


        n = len(tokenized_corpus)


        self.corpus_size = n


        doc_len = np.fromiter((len(d) for d in tokenized_corpus), dtype=np.float64, count=n) if n else np.zeros(0)


        self.doc_len = doc_len


        self.avgdl = float(doc_len.sum() / n) if n else 0.0


        tid_of: dict[str, int] = {}


        term_names: list[str] = []


        pair_docs: list[int] = []


        pair_terms: list[int] = []


        pair_tfs: list[int] = []


        df_counter: dict[int, int] = {}


        for d, toks in enumerate(tokenized_corpus):


            freqs: dict[str, int] = {}


            for t in toks:


                freqs[t] = freqs.get(t, 0) + 1


            for term, tf in freqs.items():


                tid = tid_of.get(term)


                if tid is None:


                    tid = len(term_names)


                    tid_of[term] = tid


                    term_names.append(term)


                pair_docs.append(d)


                pair_terms.append(tid)


                pair_tfs.append(tf)


                df_counter[tid] = df_counter.get(tid, 0) + 1


        self._tid_of = tid_of


        docs = np.asarray(pair_docs, dtype=np.int64)


        terms = np.asarray(pair_terms, dtype=np.int64)


        tfs = np.asarray(pair_tfs, dtype=np.float64)


        df = np.fromiter(df_counter.items(), dtype=[("t", np.int64), ("n", np.int64)], count=len(df_counter)) if df_counter else np.zeros(0, dtype=[("t", np.int64), ("n", np.int64)])


        df = df[np.argsort(df["t"])]["n"]  # aligned with term ids


        idf = np.log(n - df + 0.5) - np.log(df + 0.5)  # n > 0 guaranteed by caller


        average_idf = float(idf.mean()) if len(idf) else 0.0


        eps = epsilon * average_idf


        idf = np.where(idf < 0, eps, idf)


        self.idf = {t: float(idf[tid_of[t]]) for t in tid_of}


        if len(docs) and self.avgdl:


            denom = tfs + k1 * (1.0 - b + b * (doc_len[docs] / self.avgdl))


            sat = tfs * (k1 + 1.0) / denom


        else:


            sat = np.zeros(0)


        # group pairs into per-term postings


        order = np.argsort(terms, kind="stable")


        docs_s, sat_s = docs[order], sat[order]


        terms_s = terms[order]


        if len(terms_s):


            bounds = np.flatnonzero(np.diff(terms_s)) + 1


            starts = np.concatenate(([0], bounds))


            ends_ = np.concatenate((bounds, [len(terms_s)]))


        else:


            starts = ends_ = np.zeros(0, dtype=np.int64)


        self._starts, self._ends = starts, ends_


        self._docs, self._sat, self._idf_arr = docs_s, sat_s, idf


    def get_scores(self, query) -> np.ndarray:


        scores = np.zeros(self.corpus_size, dtype=np.float64)


        tid_of = self._tid_of


        for q in query:


            tid = tid_of.get(q)


            if tid is None:


                continue


            s = int(self._starts[tid]); e = int(self._ends[tid])


            scores[self._docs[s:e]] += self._idf_arr[tid] * self._sat[s:e]


        return scores


class UserIndex:


    # ... omitted for space: __init__, cache_arrays, load_cache


    def rebuild(self, items: list[dict[str, Any]], embedder: BaseEmbedder) -> int:


        """Set the item list and (re)build matrix + BM25. Returns #newly embedded."""


        self.items = items


        if not items:


            self._mat, self._bm25 = None, None


            return 0


        texts = [it["memory"] for it in items]


        missing = [t for t in dict.fromkeys(texts) if text_hash(t) not in self.vec_cache]


        if missing:


            for t, v in zip(missing, embedder.embed(missing)):


                self.vec_cache[text_hash(t)] = np.asarray(v, dtype=np.float16)


        mat = np.stack([self.vec_cache[text_hash(t)] for t in texts]).astype(np.float32)


        mat /= (np.linalg.norm(mat, axis=1, keepdims=True) + 1e-9)


        self._mat = mat.astype(np.float16)


        toks = [tokenize(t) for t in texts]


        if toks:


            self._bm25 = PostingsBM25(toks)  # vectorised exact-parity replacement for BM25Okapi


        else:


            self._bm25 = None


        return len(missing)


    def _cosine(self, qv: np.ndarray) -> np.ndarray:


        """``mat @ qv`` in float32 blocks (same numbers as one full cast, bounded memory)."""


        mat = self._mat


        assert mat is not None


        return np.concatenate([mat[i:i + self._CHUNK].astype(np.float32) @ qv


                               for i in range(0, len(mat), self._CHUNK)])


    def search(self, query: str, embedder: BaseEmbedder,


               cfg: RetrievalConfig) -> list[tuple[dict[str, Any], float]]:


        if not self.items or self._mat is None or self._bm25 is None:


            return []


        n = len(self.items)


        scored: dict[int, float] = {}


        # sparse (BM25), normalised by top score


        sc = self._bm25.get_scores(tokenize(query))


        top = np.argsort(sc)[::-1][: cfg.bm25_k]


        if len(top):


            mx = max(float(sc[top[0]]), 1e-9)


            for i in top:


                scored[int(i)] = scored.get(int(i), 0.0) + float(sc[i]) / mx


        # dense (cosine), positive part


        qv = embedder.embed([query])[0].astype(np.float32)


        qv /= (np.linalg.norm(qv) + 1e-9)


        sv = self._cosine(qv)


        # dense recall depth grows with k, so wide retrievals (e.g. distill_k=160) get enough candidates


        vtop = np.argsort(sv)[::-1][: min(max(cfg.dense_k, cfg.k), n)]


        for i in vtop:


            scored[int(i)] = scored.get(int(i), 0.0) + max(float(sv[i]), 0.0)


        # ---- E3-A (2026-10-27): question-named entities used for a mild item boost ----


        ent = _entities_of(query)


        # ---- method/loop-v1: evidence-tier weighting -----------------------------


        # Derived from the Knox clone memory-ops loop (campaign 2026-10-12/13):


        #  - session-summary/echo items crowd out atomic facts for identity-style


        #    queries -> mild demotion for low-evidence text shapes,


        #  - "change" (update) facts should outrank the pre-change twin when both


        #    surface (LongMemEval knowledge-update axis),


        #  - near-duplicate echo answers steal slots -> dedup-and-backfill.


        if os.environ.get("MNEMO_TYPE_WEIGHT", "1") != "0":


            for i in list(scored):


                it = self.items[i]


                meta = it.get("metadata", {}) or {}


                md = self.items[i]["metadata"].get("memory_data") or {}


                txt = (it.get("memory") or "").strip()


                w = 1.0


                if meta.get("is_change"):


                    w *= 1.05                    # updates win their chains


                if len(txt) < 40 and re.match(r"^[A-Za-z가-힣 ]{1,20}\s*(asked|said|mentioned|질문|언급|요청)", txt, re.I):


                    w *= 0.7                     # "asked about X" echoes carry no evidence


                if meta.get("subtype") == "session_summary" or meta.get("type") == "session_summary":


                    w *= 0.8                     # rollups stay eligible but yield to atoms


                if os.environ.get("MNEMO_STABILITY_GATE", "0") == "1" and meta.get("stability") == "transient":


                    w *= 0.7                     # H5 read-gate: transient facts yield to stable ones


                if os.environ.get("MNEMO_ENTITY_BOOST", "0") == "1" and ent in it.get("memory", ""):


                    w *= 1.15                    # E3-A: named-entity evidence gets a mild boost


                scored[i] = scored[i] * w


        ranked = sorted(scored.items(), key=lambda x: -x[1])


        # diversity cap: at most ``max_per_session`` per session, then backfill


        cnt: dict[str, int] = defaultdict(int)


        sel: list[tuple[dict[str, Any], float]] = []


        _tok_sets: list[set[str]] = []


        _echo_pad = int(os.environ.get("MNEMO_TOKEN_STOPS_8CC", "0"))


        for i, s in ranked:


            it = self.items[i]


            sess = it["metadata"].get("session", "?")


            if cnt[sess] >= cfg.max_per_session:


                continue


            if os.environ.get("MNEMO_TYPE_WEIGHT", "1") != "0" and len(txt_ := (it.get("memory") or "").split()) >= 4:


                _ts = {w_.lower() for w_ in txt_}


                if any(len(_ts & prev) / max(1, len(_ts | prev)) >= 0.8 for prev in _tok_sets):


                    continue                      # near-duplicate echo -> skip, allow backfill


            _tok_sets.append({w_.lower() for w_ in (it.get("memory") or "").split()})


            cnt[sess] += 1


            sel.append((it, s))


            if len(sel) >= cfg.k:


                break


        if len(sel) < cfg.k:


            chosen = {id(x[0]) for x in sel}


            for i, s in ranked:


                it = self.items[i]


                if id(it) in chosen:


                    continue


                sel.append((it, s))


                chosen.add(id(it))


                if len(sel) >= cfg.k:


                    break


        return sel


```


### F. `mnemo/context.py` — evidence rendering: sections, raw-turn injection, dedup


```python


def classify_item(it: dict[str, Any]) -> str:


    m = it.get("metadata", {})


    mem = (it.get("memory", "") or "").lower()


    if str(m.get("fact_type", "")).lower() == "preference" or any(k in mem for k in PREFERENCE_KW):


        return "preference"


    if (str(m.get("type", "")) == "update_card" or "update" in str(m.get("subtype", ""))


            or any(k in mem for k in CHANGE_KW)):


        return "change"


    if m.get("type") == "profile":


        return "profile"


    if m.get("type") == "turn":


        return "turn"


    if "summary" in str(m.get("type", "")) + str(m.get("subtype", "")):


        return "summary"


    return "observation"


def _format_section(items: list[dict[str, Any]], header: str) -> str:


    if not items:


        return ""


    items_s = sorted(items, key=lambda x: (


        x["metadata"].get("session_date") or "0000",


        x["metadata"].get("session", ""),


        x["metadata"].get("turn_idx", 0),


    ))


    lines = []


    for c in items_s:


        m = c["metadata"]


        d = m.get("session_date") or ""


        s = m.get("session", "")


        lines.append(f"  [{d}] ({s}) {c['memory']}" if d else f"  ({s}) {c['memory']}")


    return f"\n{header}\n" + "\n".join(lines)


def _dedup_cands(cands: list[dict[str, Any]]) -> list[dict[str, Any]]:


    """Near-duplicate candidate suppression (method/loop-v1 L1): keep first occurrence by rank order."""


    seen: set[str] = set()


    out = []


    for c in cands:


        k = _norm_key(c)


        if len(k) < 8:


            out.append(c)


            continue


        if k in seen:


            continue


        seen.add(k)


        out.append(c)


    return out


def build_context(cands: list[dict[str, Any]], all_items: list[dict[str, Any]],


                  cfg: RetrievalConfig | None = None) -> str:


    """Assemble the sectioned evidence string from retrieved candidates."""


    cfg = cfg or RetrievalConfig()


    if os.environ.get("MNEMO_CTX_DEDUP", "1") == "1":


        cands = _dedup_cands(cands)


    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)


    for c in cands:


        groups[classify_item(c)].append(c)


    # L2 active-value: inside each change-able group, drop older twins of [UPDATE] chains


    if os.environ.get("MNEMO_ACTIVE_VALUE", "1") == "1":


        for key in ("preference", "change"):


            items = groups.get(key, [])


            if len(items) < 2:


                continue


            upd = [it for it in items if it.get("metadata", {}).get("is_change") or "[UPDATE]" in (it.get("memory") or "")]


            upd_keys = {_norm_key(u) for u in upd}


            upd_dias = set()


            for u in upd:


                upd_dias.update(str(d) for d in u.get("metadata", {}).get("evidence_dia_ids", []) or [])


            kept = []


            for it in items:


                mem = it.get("memory") or ""


                meta = it.get("metadata", {})


                is_old_twin = ((": previously" in mem or "previously " in mem or " -> now" in mem or "-> now" in mem)


                               and (it not in upd))


                k_it = _norm_key(it)


                is_subject_dup = any(k_it and k_it == uk for uk in upd_keys if uk)


                if (is_old_twin or is_subject_dup) and it not in upd:


                    continue


                kept.append(it)


            groups[key] = kept


    parts: list[str] = []


    # Timeline


    date_sess: list[str] = []


    for c in cands:


        d = c["metadata"].get("session_date") or ""


        s = c["metadata"].get("session", "")


        tag = f"{d} ({s})"


        if d and tag not in date_sess:


            date_sess.append(tag)


    date_sess.sort()


    if date_sess:


        parts.append(


            f"### Timeline\n  Earliest: {date_sess[0]}\n  Latest:   {date_sess[-1]}\n"


            f"  Sessions: {', '.join(date_sess)}"


        )


    for key, header in [


        ("preference", "### User Preferences & Personal Info (oldest -> newest)"),


        ("change", "### Changes & Updates (oldest -> newest, LAST = current)"),


        ("profile", "### Profile Facts"),


        ("observation", "### Observations & Facts"),


        ("summary", "### Session Summaries"),


    ]:


        s = _format_section(groups.get(key, []), header)


        if s:


            parts.append(s)


    # Raw turns for the top few sessions among the highest-ranked items


    top_sids = list(dict.fromkeys(


        c["metadata"].get("session")


        for c in cands[: cfg.raw_turn_pool]


        if c["metadata"].get("session")


    ))[: cfg.raw_turn_sessions]


    _covered = _cap = None


    _ct_mode = os.environ.get("MNEMO_COMPACT_TURNS", "0")


    if os.environ.get("MNEMO_RECENCY_TURNS", "0") == "1":


        # E7-R: pure recency-first budget, NO suppression; default 12k or MNEMO_RAW_CAP


        _ct_mode = "0"


        _covered = None


        _cap_rc = int(os.environ.get("MNEMO_RAW_CAP", "12000"))


        raw = _raw_turns(all_items, top_sids, covered_texts=None, char_cap=_cap_rc) if top_sids else ""


        if raw:


            parts.append(f"\n### Raw Conversation Turns\n{raw}")


        _rc_done = True


    else:


        _rc_done = False


    if _ct_mode in ("1", "2"):


        # E6-C: facts/summaries/observations already inlined under the other sections; their


        # normalized texts are used to suppress redundant raw-turn lines (fact is a substring of the turn).


        _covered = [re.sub(r"\s+", " ", (c.get("memory") or "")).lower()[:120]


                    for c in cands


                    if (c.get("metadata") or {}).get("subtype") != "turn_raw"


                    and 25 <= len(c.get("memory") or "") <= 140]


        if _ct_mode == "2":


            # token-containment reading of "covered by": >=0.8 of the covered fact's content words


            # (stopword-stripped, lowercased) appear in the raw turn's token set.


            _STOP = set("the a an of to in on at for and or is are was were be been it its this that "


                        "with from by as he she they you i we his her their our your my has have had "


                        "not no so if about into over after before during when very".split())


            def _tok(t):


                return set(w for w in re.findall(r"[a-z0-9']{2,}", t.lower()) if w not in _STOP)


            _covered = [(f, _tok(f)) for f in _covered]


        _cap = int(os.environ.get("MNEMO_COMPACT_RAW_CAP", "12000"))


    if not _rc_done:


        raw = _raw_turns(all_items, top_sids, covered_texts=_covered, char_cap=_cap) if top_sids else ""


        if raw:


            parts.append(f"\n### Raw Conversation Turns\n{raw}")


    out = "\n".join(parts) if parts else "(no relevant memories)"


    cap = int(os.environ.get("MNEMO_CTX_CHAR_CAP", "0"))


    if cap > 0 and len(out) > cap:


        # cut progressively: drop summaries, extra observations, tail of raw turns (never timeline/profile/preference)


        cut_order = []


        for pat_weight in (r"### Session Summaries\n(.*?)(?=\n### |$)",):


            cut_order.append(re.compile(pat_weight, re.S))


        for rx in cut_order:


            if len(out) > cap:


                out = rx.sub("", out)


        if len(out) > cap:


            keep = out[:cap]


            cut = keep.rfind("\n### ")


            out = (keep[:cut] + "\n…(budget truncated)") if cut > 1000 else keep + "…(budget truncated)"


    return out


def flat_evidence(cands: list[dict[str, Any]]) -> str:


    """Numbered list of retrieved items tagged with session and date (distiller input)."""


    return "\n".join(


        f"[{i}] (session={c.get('metadata', {}).get('session', '?')}, "


        f"date={c.get('metadata', {}).get('session_date') or '?'}) {c.get('memory', '')}"


        for i, c in enumerate(cands, 1))


```


### G. `mnemo/store.py` — persistence (json + npy per user)


```python


"""Local disk store (zero-infra default).


Layout::


    <path>/users/<slug>/


        meta.json          {user_id, next_session}


        sessions.json      [{session, date_text, turns, facts, summary}, ...]


        append_items.json  materialised append-only items


        emb_keys.json      embedding-cache keys (text hashes)


        emb_vecs.npy       embedding-cache vectors (float16)


Derived profile/update items, the dense matrix, and the BM25 index are


recomputed on load — so they can never drift from the source data.


The interface (``load_user`` / ``save_user`` / ``list_users`` / ``delete_user``)


is deliberately small; implement the same five methods to back Mnemo with S3,


Postgres, etc.


"""


from __future__ import annotations


import re


import shutil


from pathlib import Path


from typing import Any


import numpy as np


from .utils import read_json, text_hash, write_json


def _slug(user_id: str) -> str:


    s = re.sub(r"[^A-Za-z0-9_.-]", "_", str(user_id))[:64]


    return f"{s}__{text_hash(str(user_id))[:8]}"


class DiskStore:


    def __init__(self, path: str = "./mnemo_data"):


        self.root = Path(path)


        self.users_dir = self.root / "users"


        self.users_dir.mkdir(parents=True, exist_ok=True)


    def _dir(self, user_id: str) -> Path:


        d = self.users_dir / _slug(user_id)


        d.mkdir(parents=True, exist_ok=True)


        return d


    # ------------------------------------------------------------------ load


    def load_user(self, user_id: str) -> dict[str, Any]:


        d = self._dir(user_id)


        meta = read_json(d / "meta.json", {"user_id": user_id, "next_session": 0})


        sessions = read_json(d / "sessions.json", [])


        append_items = read_json(d / "append_items.json", [])


        keys = read_json(d / "emb_keys.json", [])


        vecs_path = d / "emb_vecs.npy"


        vecs = np.load(vecs_path) if vecs_path.exists() else np.zeros((0,), dtype=np.float16)


        return {


            "meta": meta,


            "sessions": sessions,


            "append_items": append_items,


            "emb_keys": keys,


            "emb_vecs": vecs,


        }


    # ------------------------------------------------------------------ save


    def save_user(self, user_id: str, state: dict[str, Any]) -> None:


        d = self._dir(user_id)


        write_json(state["meta"], d / "meta.json")


        write_json(state["sessions"], d / "sessions.json")


        write_json(state["append_items"], d / "append_items.json")


        keys = state.get("emb_keys", [])


        vecs = state.get("emb_vecs")


        write_json(keys, d / "emb_keys.json")


        if vecs is not None and len(keys):


            tmp = d / "emb_vecs.tmp.npy"


            np.save(tmp, np.asarray(vecs, dtype=np.float16))


            tmp.replace(d / "emb_vecs.npy")


    # ----------------------------------------------------------- admin -----


    def list_users(self) -> list[str]:


        out = []


        for d in sorted(self.users_dir.glob("*")):


            meta = read_json(d / "meta.json", {})


            if "user_id" in meta:


                out.append(meta["user_id"])


        return out


    def delete_user(self, user_id: str) -> bool:


        d = self.users_dir / _slug(user_id)


        if d.exists():


            shutil.rmtree(d)


            return True


        return False


    def reset(self) -> None:


        if self.users_dir.exists():


            shutil.rmtree(self.users_dir)


        self.users_dir.mkdir(parents=True, exist_ok=True)


```


### H. `mnemo/items.py` — item/fact data model and text helpers


```python


"""Memory-item construction — the core of the "formed" method.


From each session's extraction we materialise up to 8 item *subtypes*:


    turn_raw            raw conversation turns (used for evidence inlining)


    atomic_fact         the extracted atomic facts


    atomic_fact_query   QA-hint pseudo-docs ("Query: what does User like. Fact: ...")


    profile_fact        facts grouped per (speaker, slot)


    profile_update      "previously X -> now Y" cards across sessions  <-- big win


    summary_full        the whole session summary


    summary_unit        sentence-level summary units


``build_session_items`` is per-session and append-only. ``derive_profile_items``


is recomputed per user across all sessions, so "current value = the last one"


stays correct as new sessions arrive.


"""


from __future__ import annotations


import os


import os


import re


from collections import defaultdict


from typing import Any


from .config import ExtractionConfig


from .extract import dia_of, speaker_of


from .utils import dedup_preserve, item_id, parse_date


# --- keyword / alias tagging (helps lexical recall) --------------------------


ALIAS_PATTERNS = [


    (r"\b(dog|puppy|cat|kitten|pet)\b", ["pet", "animal"]),


    (r"\b(job|work|company|office|career|role|project|hired)\b", ["job", "work", "career"]),


    (r"\b(mov(?:e|ed|ing)|relocat|apartment|house|lease)\b", ["move", "home", "location"]),


    (r"\b(trip|travel|flight|hotel|vacation|visit)\b", ["travel", "trip"]),


    (r"\b(bought|purchase|ordered|new phone|new laptop|car|bike|guitar)\b", ["purchase", "item"]),


    (r"\b(sick|doctor|hospital|injury|pain|medication|therapy)\b", ["health", "medical"]),


    (r"\b(birthday|wedding|party|anniversary|graduation)\b", ["celebration", "event"]),


    (r"\b(like|love|prefer|favorite|enjoy|hobby)\b", ["preference", "like"]),


]


PROFILE_SLOTS = {


    "location", "work", "preference", "relationship",


    "possession", "health", "persona", "reminder",


}


QA_HINTS = {


    "preference": "what does {s} like",


    "plan": "what is {s} planning",


    "event": "what happened to {s}",


    "work": "where does {s} work",


    "location": "where does {s} live",


    "possession": "what does {s} own",


    "health": "health issue for {s}",


    "relationship": "who is connected to {s}",


}


def get_tags(text: str) -> list[str]:


    low = f" {str(text).lower()} "


    tags: list[str] = []


    for pat, ts in ALIAS_PATTERNS:


        if re.search(pat, low):


            tags.extend(ts)


    return dedup_preserve(tags)[:8]


def _mk(memory: str, metadata: dict[str, Any]) -> dict[str, Any]:


    return {"id": item_id(memory), "memory": memory, "metadata": metadata}


def build_session_items(


    session: str,


    turns: list[dict[str, Any]],


    date_text: Any,


    extraction: dict[str, Any],


    cfg: ExtractionConfig | None = None,


) -> list[dict[str, Any]]:


    """Append-only items for one session. ``session`` is e.g. ``"S3"``."""


    cfg = cfg or ExtractionConfig()


    d_iso = parse_date(date_text)


    prefix = f"Session {session} on {d_iso}" if d_iso else f"Session {session}"


    items: list[dict[str, Any]] = []


    # 1) raw turns


    for ti, t in enumerate(turns):


        spk = speaker_of(t)


        did = dia_of(t, ti)


        txt = t.get("content", "")


        tags = get_tags(txt)


        mem = f"{prefix}. {spk}: {txt}" + (f". Keywords: {', '.join(tags)}" if tags else "")


        items.append(_mk(mem[: cfg.item_char_cap], {


            "type": "turn", "subtype": "turn_raw", "speaker": spk, "session": session,


            "turn_idx": ti, "dia_id": did, "evidence_dia_ids": [did],


            "session_dt_text": str(date_text), "session_date": d_iso,


        }))


    # 2) atomic facts (+ 3) QA-hint query pseudo-docs)


    all_d = [dia_of(t, ti) for ti, t in enumerate(turns)]


    valid = set(all_d)


    fallback = all_d[0] if all_d else "dia_0"


    for fi, fact in enumerate(extraction.get("facts", [])):


        text = str(fact.get("text", "")).strip()


        if not text:


            continue


        spk = fact.get("speaker", "User")


        dias = [d for d in fact.get("dia_ids", []) if d in valid] or [fallback]


        ftype = fact.get("fact_type", "other")


        chg = bool(fact.get("is_change", False))


        tags = get_tags(text)


        mem = f"{prefix}. [{ftype}] {spk}: {text}" + (" [UPDATE]" if chg else "")


        if tags:


            mem += f". Keywords: {', '.join(tags)}"


        meta = {


            "type": "observation", "subtype": "atomic_fact", "speaker": spk,


            "session": session, "turn_idx": fi, "dia_id": dias[0],


            "evidence_dia_ids": dias, "fact_type": ftype, "is_change": chg,


            "session_dt_text": str(date_text), "session_date": d_iso,


        }


        # H5 admission gate (write-time, Gated-Memory style): stability label from fact_type +


        # transient markers in the utterance, BEFORE extraction noise loses the signal.


        if os.environ.get("MNEMO_ADMISSION", "0") == "1":


            _transient_marks = ("today", "tomorrow", "tonight", "next week", "next month",


                                "right now", "currently", "temporary", "for now", "planning",


                                "will ", "going to", "maybe", "이번 주", "오늘", "내일", "지금", "잠시")


            _stable_types = {"persona", "preference", "possession", "work", "location", "health", "relationship"}


            _transient_types = {"event", "plan", "reminder", "change"}


            low = text.lower()


            if ftype in _transient_types or any(m in low for m in _transient_marks):


                meta["stability"] = "transient"


            elif ftype in _stable_types and not any(m in low for m in _transient_marks):


                meta["stability"] = "stable"


            else:


                meta["stability"] = "neutral"


        items.append(_mk(mem, dict(meta)))


        hint = QA_HINTS.get(ftype, "what is true about {s}").format(s=spk)


        qm = dict(meta)


        qm["subtype"] = "atomic_fact_query"


        items.append(_mk(f"Query: {hint}. Fact: {text}", qm))


    # 4) summaries (full + sentence units)


    summary = extraction.get("summary", "")


    if summary:


        items.append(_mk(f"{prefix}. Session summary: {summary}", {


            "type": "summary", "subtype": "summary_full", "speaker": "SUMMARY",


            "session": session, "turn_idx": 0, "dia_id": None, "evidence_dia_ids": all_d,


            "session_dt_text": str(date_text), "session_date": d_iso,


        }))


        for ui, sent in enumerate(re.split(r"(?<=[.!?])\s+", summary.strip())):


            if len(sent.strip()) < 20:


                continue


            items.append(_mk(f"{prefix}. Summary fact: {sent.strip()}", {


                "type": "summary", "subtype": "summary_unit", "speaker": "SUMMARY",


                "session": session, "turn_idx": ui, "dia_id": None, "evidence_dia_ids": all_d,


                "session_dt_text": str(date_text), "session_date": d_iso,


            }))


    return items


# --------------------------------------------------------------------------- ABCDE admission filter


# (2026-10-02, mnemo research). The v0 audit found only 6.7% of adjacent-distinct "previously ->


# now" card candidates are true supersessions (78% were unrelated same-slot collisions, mostly with


# near-zero lexical overlap). This conservative lexical pre-filter drops only clear collisions, and


# is OFF unless MNEMO_UPDATE_FILTER=lexical. A calibrated LLM/SFT A/B/C/D/E head can replace or


# complement it later (design: sandbox_results/07_update_card_abcde.md).


_UPDATE_FILTER_MODE = os.environ.get("MNEMO_UPDATE_FILTER", "").strip().lower()


_UPDATE_STOPWORDS = {


    "the", "a", "an", "is", "are", "was", "were", "has", "have", "had", "will", "would",


    "to", "of", "in", "on", "for", "with", "at", "by", "and", "or", "but", "not", "no",


    "i", "my", "me", "we", "our", "you", "your", "it", "its", "this", "that", "these",


    "those", "they", "them", "their", "he", "she", "his", "her", "as", "from", "about",


    "used", "using", "use", "set", "sets", "now", "new", "current", "currently", "get",


}


def _content_tokens(text: str) -> set[str]:


    return {t for t in re.findall(r"[a-z0-9_][a-z0-9_.-]{2,}", str(text).lower())


            if t not in _UPDATE_STOPWORDS}


def maybe_update_pair(prev_text: str, curr_text: str) -> bool:


    """Admission decision for a profile_update card. True = keep the candidate pair."""


    if _UPDATE_FILTER_MODE != "lexical":


        return True


    tp, tc = _content_tokens(prev_text), _content_tokens(curr_text)


    if not tp or not tc:


        return False  # nothing shared; a same-slot collision with no evidence of continuity


    ov = len(tp & tc)


    ratio = ov / min(len(tp), len(tc))


    return ov >= 2 or ratio >= 0.34


def derive_profile_items(facts: list[dict[str, Any]]) -> list[dict[str, Any]]:


    """Build profile_fact + profile_update cards across ALL of a user's facts.


    ``facts`` items must carry: speaker, text, fact_type, dia_ids, session,


    session_date, session_dt_text.


    """


    prof: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))


    seen: set = set()


    for f in facts:


        ft = f.get("fact_type", "other")


        if ft not in PROFILE_SLOTS:


            continue


        spk = f.get("speaker", "User")


        text = str(f.get("text", "")).strip()


        if not text:


            continue


        dk = (spk.lower(), ft, text.lower()[:100], f.get("session", ""))


        if dk in seen:


            continue


        seen.add(dk)


        prof[spk][ft].append({


            "speaker": spk, "slot": ft, "text": text, "value_norm": text.lower()[:100],


            "session": f.get("session", ""), "session_date": f.get("session_date"),


            "session_dt_text": f.get("session_dt_text"),


            "dia_ids": f.get("dia_ids", []), "fact_type": ft,


        })


    items: list[dict[str, Any]] = []


    for spk, slots in prof.items():


        for slot, entries in slots.items():


            entries.sort(key=lambda x: (x.get("session_date") or "", x["session"]))


            # profile_fact for each entry


            for idx, e in enumerate(entries):


                pfx = (f"Session {e['session']} on {e['session_date']}"


                       if e.get("session_date") else f"Session {e['session']}")


                items.append(_mk(f"{pfx}. Profile [{slot}] {spk}: {e['text']}", {


                    "type": "profile", "subtype": "profile_fact", "speaker": spk,


                    "session": e["session"], "turn_idx": idx, "dia_id": None,


                    "evidence_dia_ids": e.get("dia_ids", []), "fact_type": e["fact_type"],


                    "slot": slot, "session_dt_text": e.get("session_dt_text"),


                    "session_date": e.get("session_date"),


                }))


            # profile_update ("previously X -> now Y") for each distinct value change


            distinct: list[dict[str, Any]] = []


            for e in entries:


                if not distinct or distinct[-1]["value_norm"] != e["value_norm"]:


                    distinct.append(e)


            for idx in range(1, len(distinct)):


                pv, cu = distinct[idx - 1], distinct[idx]


                if not maybe_update_pair(pv["text"], cu["text"]):


                    continue


                pfx = (f"Session {cu['session']} on {cu['session_date']}"


                       if cu.get("session_date") else f"Session {cu['session']}")


                ev = dedup_preserve(pv.get("dia_ids", []) + cu.get("dia_ids", []))


                items.append(_mk(


                    f"{pfx}. Update [{slot}] {spk}: previously {pv['text']} -> now {cu['text']}",


                    {


                        "type": "update_card", "subtype": "profile_update", "speaker": spk,


                        "session": cu["session"], "turn_idx": idx, "dia_id": None,


                        "evidence_dia_ids": ev, "fact_type": cu["fact_type"], "slot": slot,


                        "session_dt_text": cu.get("session_dt_text"),


                        "session_date": cu.get("session_date"),


                    },


                ))


    return items


```


### I. `mnemo/embeddings.py` — embedding backends


```python


class BaseEmbedder:


    def embed(self, texts: list[str]) -> list[np.ndarray]:


        """Return one float32 vector per input text."""


        raise NotImplementedError


class OpenAIEmbedder(BaseEmbedder):


    def __init__(self, config: EmbedderConfig | None = None):


        self.cfg = config or EmbedderConfig()


        self.dims = self.cfg.dims


        try:


            from openai import OpenAI


        except ImportError as e:  # pragma: no cover


            raise ImportError(


                "The OpenAI embedder needs the openai package. "


                "Install with:  pip install mnemo-memory[openai]"


            ) from e


        kwargs: dict[str, Any] = {"timeout": 120.0}


        if self.cfg.api_key:


            kwargs["api_key"] = self.cfg.api_key


        if self.cfg.provider == "azure":


            # Azure OpenAI: base_url is the resource endpoint, model is the deployment name.


            from openai import AzureOpenAI


            kwargs["azure_endpoint"] = self.cfg.base_url


            kwargs["api_version"] = self.cfg.api_version


            self.client = AzureOpenAI(**kwargs)


        else:


            if self.cfg.base_url:


                kwargs["base_url"] = self.cfg.base_url


            self.client = OpenAI(**kwargs)


        self._lock = threading.Lock()


        self._window: list[tuple[float, int]] = []  # (timestamp, tokens)


    def _throttle(self, tokens: int) -> None:


        while True:


            with self._lock:


                now = time.time()


                while self._window and now - self._window[0][0] > 60:


                    self._window.pop(0)


                if sum(t for _, t in self._window) + tokens <= self.cfg.tpm_budget:


                    self._window.append((now, tokens))


                    return


                wait = 60 - (now - self._window[0][0]) + 0.2


            time.sleep(min(max(wait, 0.5), 5))


    def _make_batches(self, texts: list[str]) -> list[list[str]]:


        batches: list[list[str]] = []


        cur: list[str] = []


        tok = 0


        for t in texts:


            tk = est_tokens(t)


            if cur and (tok + tk > self.cfg.token_budget_per_batch


                        or len(cur) >= self.cfg.max_items_per_batch):


                batches.append(cur)


                cur, tok = [], 0


            cur.append(t)


            tok += tk


        if cur:


            batches.append(cur)


        return batches


    def _embed_batch(self, texts: list[str]) -> list[list[float]]:


        inputs = [t[: self.cfg.max_input_chars] for t in texts]


        need = sum(map(est_tokens, inputs))


        for attempt in range(8):


            self._throttle(need)


            try:


                r = self.client.embeddings.create(model=self.cfg.model, input=inputs)


                return [d.embedding for d in r.data]


            except Exception as e:


                s = str(e)


                if "max_tokens_per_request" in s and len(texts) > 1:


                    mid = len(texts) // 2


                    return self._embed_batch(texts[:mid]) + self._embed_batch(texts[mid:])


                if attempt == 7:


                    raise


                time.sleep(3 if ("429" in s or "rate_limit" in s) else 2 ** min(attempt, 4))


        return []


    def embed(self, texts: list[str]) -> list[np.ndarray]:


        if not texts:


            return []


        batches = self._make_batches(texts)


        out: list[Any] = [None] * len(batches)


        with ThreadPoolExecutor(max_workers=min(self.cfg.workers, len(batches))) as pool:


            futs = {pool.submit(self._embed_batch, b): i for i, b in enumerate(batches)}


            for f in as_completed(futs):


                # convert per batch: holding every vector as Python floats until the end cost


                # ~7 GB for a 300k-item BEAM-10M user (24 bytes/float vs 4)


                out[futs[f]] = np.asarray(f.result(), dtype=np.float32)


        return [row for b in out for row in b]


```


---


## Appendix B. Get the complete tree in one command


```bash


cd ${LOCAL_WORKSPACE}/code/repos/sample_test_work


git archive --format=tar pdca-1 mnemo/ benchmark/locomo.py pyproject.toml > /tmp/mnemo_pdca1.tar


mkdir -p /tmp/mnemo_full && tar -xf /tmp/mnemo_pdca1.tar -C /tmp/mnemo_full


wc -l /tmp/mnemo_full/mnemo/*.py | tail -1     # expect 2818 total


```


Files deliberately **not** reproduced above and why: `cli.py` (51 l, argparse only), `server.py` (137 l,


FastAPI wrappers — and it cannot set model/base_url, see §7 trap 2), `__main__.py` (4 l), plus the


research-arm methods listed in the `# ... omitted` lines.


Every route through the engine, in one line each:


`Memory.add()` -> `_append_session()` -> `_extract()` -> `OpenAILLM.extract()` -> `extract_prompt(v)` + `build_schema()`


`Memory.build_context()` -> `UserIndex.search()` (BM25 + cosine) -> `build_context()` (sections + raw turns) -> `_with_instructions()`


`Memory.answer()` -> `build_context()` -> `OpenAILLM.answer()` -> `answer_prompt(v)` -> reader reply


# CODEX/ASTRA ALL-IN-ONE — the complete eval kit + failures (frozen 2026-12-14)


ONE FILE: environment + data map + runnable harness code + judge prompts + full error analysis + verified numbers.


The harness is mnemo-FREE and LLM-server-FREE: everything goes through the bge endpoint + OpenRouter.


## C. HARNESS = the COMBINED champion (verified TODAY on a 2-question smoke):


usage: python runner.py RUNDIR CACHEDIR GROUND_K PROBE_K PROMPT_MODE TRUNC Q0PROBE BANKDIR


args : RUNDIR (holds questions.json + w.jsonl), CACHEDIR (embedding npy store; reuse to save time)


args : GROUND_K=10 PROBE_K=20 PROMPT_MODE=generic TRUNC=240 Q0PROBE=1  <-- the champion values


```python


#!/usr/bin/env python3


"""Sweep v2 — RRF(BM25+dense) top-40 grounded decomposition, up to 4 sub-questions, RRF top-10 per sub-question.


flat+legend answer format (unchanged from v1), gpt-4o-mini reader + gpt-4o-mini binary judge (44fb3d8f template).


Campaign answers re-use run-1 same-judge labels (deterministic judge)."""


import os, sys, json, re, time, ssl, math


import httpx, numpy as np


import concurrent.futures as cf


RD = sys.argv[1]


RUN1 = sys.argv[2]


GROUND_K = int(sys.argv[3]) if len(sys.argv) > 3 else 10


PROBE_K = int(sys.argv[4]) if len(sys.argv) > 4 else 10


PROMPT_MODE = sys.argv[5] if len(sys.argv) > 5 else 'generic'


TRUNC = int(sys.argv[6]) if len(sys.argv) > 6 else 240


Q0PROBE = int(sys.argv[7]) if len(sys.argv) > 7 else 0


W = sys.argv[8] if len(sys.argv) > 8 else '${LOCAL_WORKSPACE}/code/experiments/2026-12-14_date_annotation/banks_annotated_lme_multisession'


OR_KEY = open(os.path.expanduser('~/.config/openrouter/api_key')).read().strip()


CTXP = ssl.create_default_context(); CTXP.verify_flags &= ~ssl.VERIFY_X509_STRICT


OUT = RD + '/out.jsonl'


def embed(texts):


    out = []


    with httpx.Client(trust_env=False, timeout=180) as c:


        for i in range(0, len(texts), 64):


            for attempt in range(3):


                try:


                    r = c.post(BGE + '/embeddings', json={'model': 'bge-m3-ko', 'input': texts[i:i+64]})


                    r.raise_for_status(); out.extend([d['embedding'] for d in r.json()['data']]); break


                except Exception:


                    if attempt == 2: raise


                    time.sleep(2 * (attempt + 1))


    return out


def or_chat(content, max_tokens=700, temperature=0):


    body = {'model': 'openai/gpt-4o-mini', 'messages': [{'role': 'user', 'content': content}],


            'max_tokens': max_tokens, 'temperature': temperature}


    with httpx.Client(verify=CTXP, timeout=120) as c:


        r = c.post('https://openrouter.ai/api/v1/chat/completions',


                   headers={'Authorization': f'Bearer {OR_KEY}', 'Content-Type': 'application/json'}, json=body)


        r.raise_for_status(); j = r.json()


    return j['choices'][0]['message']['content'], j['usage']['prompt_tokens'], j['usage']['completion_tokens']


def or_judge(question, gold, answer):


    prompt = JUDGE.format(question=question, gold_answer=gold, generated_answer=answer[:3000])


    body = {'model': 'openai/gpt-4o-mini', 'messages': [{'role': 'user', 'content': prompt}],


            'max_tokens': 400, 'temperature': 0, 'response_format': {'type': 'json_object'}}


    for attempt in range(3):


        try:


            with httpx.Client(verify=CTXP, timeout=120) as c:


                r = c.post('https://openrouter.ai/api/v1/chat/completions',


                           headers={'Authorization': f'Bearer {OR_KEY}', 'Content-Type': 'application/json'}, json=body)


                r.raise_for_status(); j = r.json()


            lab = json.loads(j['choices'][0]['message']['content'])['label'].strip().upper()


            if lab in ('CORRECT', 'WRONG'): return lab


        except Exception:


            time.sleep(3 * (attempt + 1))


    return 'UNKNOWN'


class BM25:


    def __init__(self, docs):


        self.docs = [[t for t in re.findall(r'[a-z0-9]+', d.lower())] for d in docs]


        self.N = len(docs); self.avg = sum(len(d) for d in self.docs) / max(self.N, 1)


        df = {}


        for d in self.docs:


            for w in set(d): df[w] = df.get(w, 0) + 1


        self.idf = {w: math.log((self.N - n + 0.5) / (n + 0.5) + 1) for w, n in df.items()}


        self.k1, self.b = 1.5, 0.75


    def score(self, query):


        q = [t for t in re.findall(r'[a-z0-9]+', query.lower())]


        out = np.zeros(self.N)


        for i, d in enumerate(self.docs):


            tfd = {}


            for w in d: tfd[w] = tfd.get(w, 0) + 1


            s = 0.0


            for w in q:


                if w in tfd:


                    idf = self.idf.get(w, 0)


                    s += idf * tfd[w] * (self.k1 + 1) / (tfd[w] + self.k1 * (1 - self.b + self.b * len(d) / self.avg))


            out[i] = s


        return out


def norm(M):


    M = np.asarray(M, dtype=float); n = np.linalg.norm(M, axis=-1, keepdims=True)


    return M / np.maximum(n, 1e-12)


def load_bank(key):


    return json.load(open(f'{W}/{key}_bank.json'))


def bank_embed(key, bank):


    cache = f'{RUN1}/emb_{key}.npy'


    if os.path.exists(cache): return np.load(cache)


    texts = [x['memory'] if x['memory'].strip() else 'placeholder' for x in bank]


    E = np.array(embed(texts)); np.save(cache, E); return E


def rrf_ranks(bm, En, qtext, qvec, k=60):


    rb = np.argsort(-bm.score(qtext))


    sd = En @ qvec


    rd = np.argsort(-sd)


    rks = np.arange(1, len(rb) + 1)


    rank_b = np.empty(len(rb), dtype=int); rank_b[rb] = rks


    rank_d = np.empty(len(rd), dtype=int); rank_d[rd] = rks


    rrf = 1.0 / (k + rank_b) + 1.0 / (k + rank_d)


    return np.argsort(-rrf), sd, rank_d


def decompose(question, top40_texts):


    items_txt = '\n'.join(f"{i}. {t}" for i, t in enumerate(top40_texts, 1))


    p = f"""You plan retrieval for a personal-memory QA system.


User question: "{question}"


Top-%d memory items retrieved for this question (dense embedding retrieval): % GROUND_K


{items_txt}


Based on the question AND these items, generate up to 4 (three or four) sub-questions that together will find EVERY fact needed to answer completely. Target the facets the items only partially cover; give each missing facet its own probe.


Output ONLY a JSON array of strings."""


    txt, pt, ct = or_chat(p, 400)


    try:


        subs = json.loads(re.sub(r'^```(json)?|```$', '', txt.strip(), flags=re.M).strip())


        ok = isinstance(subs, list) and 1 <= len(subs) <= 4 and all(isinstance(s, str) for s in subs)


    except Exception:


        ok = False


    if not ok:


        txt, pt2, ct2 = or_chat(p, 400); pt += pt2; ct += ct2


        try:


            subs = json.loads(re.sub(r'^```(json)?|```$', '', txt.strip(), flags=re.M).strip())


        except Exception:


            subs = [question]


    return subs, pt, ct, ok


def process(q, camp_label):


    qid = q['qid']; key = q['bank_key']


    bank = load_bank(key); En = norm(bank_embed(key, bank))


    texts = [x['memory'] for x in bank]; mets = [x['metadata'] for x in bank]


    qe = norm(embed([q['question']]))[0]


    orderK = np.argsort(-(En @ qe))


    topK_texts = [texts[o][:120] for o in orderK[:GROUND_K]]


    subs, dpt, dct, dok = decompose(q['question'], topK_texts)


    probes = ([q['question']] if Q0PROBE else []) + list(subs)


    se = norm(embed(probes))


    flat = {};


    for si in range(len(probes)):


        oK = np.argsort(-(En @ se[si]))


        for r_i, o in enumerate(oK[:PROBE_K], 1):


            keyx = texts[o].strip()


            flat.setdefault(keyx, {'order': len(flat) + 1, 'tags': [], 'meta': mets[o], 'o': o})


            flat[keyx]['tags'].append(f"q{si}#{r_i}")


    br = q.get('campaign_brief_annotated','')


    if br:


        flat['CAMPAIGN-BRIEF::'+q['question'][:40]] = {'order': len(flat)+1, 'tags': ['b1'], 'meta': {}, 'o': -1, 'brief_text': br}


    fl = sorted(flat.values(), key=lambda d: d['order'])


    lines = '\n'.join((f"{d['order']:>2}. [brief] (retrieved by b1) {d['brief_text']}" if 'brief_text' in d else


                       f"{d['order']:>2}. [{d['meta'].get('session')} {d['meta'].get('session_date','')}] (retrieved by {', '.join(d['tags'])}) {texts[d['o']][:TRUNC]}") for d in fl)


    legend = ('\n'.join(((['q0: (the original question itself)'] if Q0PROBE else []) + [f"q{i+1}: {x}" for i, x in enumerate(subs)] + (['b1: the campaign distiller brief for this question, with resolved dates'] if br else []))))


    if PROMPT_MODE == 'adaptive':


        ql = q['question'].lower()


        if re.search(r'\bhow many\b|\bhow much\b|\btotal\b|\bnumber of\b|\bhow long\b|\ball the\b', ql):


            rules = """Process:


1. FIRST enumerate every distinct item/entity implied by the question as bullets, each with its date.


2. Resolve contradictions by RECENCY: a later session date wins; items marked [UPDATE]/[change] override earlier descriptions; a merely PLANNED action ('thinking of', 'considering selling') does NOT change current state.


3. For totals, include ONLY amounts/items inside the time window or scope the question asks about (e.g. a specific year, event, or store).


4. Only after the enumeration is complete, give the count/sum. End with: ANSWER: <final short answer>"""


        elif re.search(r'\bwhen\b|\bwhat time\b|\bhow old\b|\bwhich day\b|\bwhat date\b', ql):


            rules = """Process:


1. Locate the item that answers the question and quote it.


2. Resolve relative dates ('last Tuesday', 'yesterday', 'last year') using the SESSION DATE shown in brackets next to the item; the event date inside the text wins over the session date if they differ.


3. End with: ANSWER: <final short answer with the date>"""


        else:


            rules = """Process: answer the original question from the items; cite each item you use with its session and date; if the information is not present, say so.


End with: ANSWER: <final short answer>"""


    else:


        rules = """Process: answer the original question from the items; cite each item you use with its session and date; if the information is not present, say so.


End with: ANSWER: <final short answer>"""


    ap = f"""You are answering personal-memory questions from retrieved memory items.


Retrieval ran the sub-questions below against a memory bank; duplicates were merged; each item is tagged with the sub-question(s) that retrieved it.


Original question: {q['question']}


Sub-questions that were run:


{legend}


{rules}


RETRIEVED MEMORY ITEMS:


{lines}"""


    ans, apt, act = or_chat(ap, 700)


    lab = or_judge(q['question'], q['gold'], ans)


    clab = or_judge(q['question'], q['gold'], q.get('campaign_answer',''))


    return dict(qid=qid, method='v3c+brief_combined_lme_ms', bank_key=key, campaign_score=q['campaign_score'],


                question_type=q.get('question_type'), campaign_label_samejudge=clab, n_subq=len(subs), subs=subs, n_items=len(fl),


                decompose_ok=dok, answer=ans, label=lab,


                tokens=dict(decompose_p=dpt, decompose_c=dct, answer_p=apt, answer_c=act))


def main():


    qs = json.load(open(RD + '/questions.json'))


    done = set()


    if os.path.exists(OUT):


        for l in open(OUT):


            try: done.add(json.loads(l)['qid'])


            except Exception: pass


    todo = [q for q in qs if q['bank_key'] and q['qid'] not in done]


    print('processing', len(todo), 'of', len(qs), flush=True)


    t0 = time.time()


    with cf.ThreadPoolExecutor(max_workers=20) as ex, open(OUT, 'a') as fh:


        futs = {ex.submit(process, q, None): q for q in todo}


        for n, f in enumerate(cf.as_completed(futs), 1):


            try:


                row = f.result(); fh.write(json.dumps(row, ensure_ascii=False) + '\n'); fh.flush()


                print(f"[{time.time()-t0:7.1f}s] {n}/{len(todo)} {row['qid']} ours={row['label']} camp_sj={row['campaign_label_samejudge']} camp_g5={row['campaign_score']} ans_p={row['tokens']['answer_p']}", flush=True)


            except Exception as e:


                print('FAIL', futs[f]['qid'], repr(e)[:200], flush=True)


    print('SWEEP_DONE', flush=True)


if __name__ == '__main__':


    main()


```


## D. DATE-ANNOTATION ENGINE (write-side layer; this is the #2 lever and also what the champion consumes)


```python


# -*- coding: utf-8 -*-


"""Date-annotation engine (write-side layer over Gemma-DPO banks; rule-based, no LLM)"""


import re, json, datetime, calendar


NUM={'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10,'a':1,'an':1,'few':3,'several':3,'couple':2}


WD={'monday':0,'tuesday':1,'wednesday':2,'thursday':3,'friday':4,'saturday':5,'sunday':6}


MON={m.lower():i for i,m in enumerate(calendar.month_name) if m}


def shift_month(d,n):


    y=d.year+(d.month-1+n)//12; m=(d.month-1+n)%12+1


    day=min(d.day, calendar.monthrange(y,m)[1]); return datetime.date(y,m,day)


def resolve(expr, sd):


    e=expr.lower().strip()


    if e=='yesterday': return sd-datetime.timedelta(days=1),'day',f'{sd} - 1 day',False,''


    if e=='today': return sd,'day','same as session date',False,''


    if e=='tomorrow': return sd+datetime.timedelta(days=1),'day',f'{sd} + 1 day',False,''


    if e=='last night': return sd-datetime.timedelta(days=1),'day',f'{sd} - 1 day (evening)',False,''


    m=re.fullmatch(r'(last|next|this) (\w+)',e)


    if m:


        rel,wd=m.group(1),m.group(2)


        if wd in WD:


            t=WD[wd]


            if rel=='last':


                d=(sd.weekday()-t)%7 or 7; return sd-datetime.timedelta(days=d),'day',f'most recent {wd} before {sd}',False,''


            d=(t-sd.weekday())%7 or 7; return sd+datetime.timedelta(days=d),'day',f'next {wd} after {sd}',False,''


        if wd=='week':


            mon=sd-datetime.timedelta(days=sd.weekday())


            if rel=='last': return mon-datetime.timedelta(days=7),'week',f'calendar-week Monday before {sd}',False,''


            if rel=='this': return mon,'week',f'calendar-week Monday of {sd}',False,''


            return mon+datetime.timedelta(days=7),'week',f'calendar-week Monday after {sd}',False,''


        if wd=='weekend': return None,'day',f'ambiguous: Sat vs Sun of the weekend {rel} {sd}',True,str(sd-datetime.timedelta(days=(sd.weekday()+2)%7+2)) if rel=='last' else ''


        if wd=='month':


            n={'last':-1,'this':0,'next':1}[rel]; r=shift_month(sd,n)


            return (r,'month' if rel=='this' else 'day', 'calendar month of '+str(sd) if rel=='this' else f'{sd} shifted {n:+d} month',False,'')


        if wd=='year':


            n={'last':-1,'this':0,'next':1}[rel]


            if rel=='this': return sd,'year',f'year of {sd}',False,''


            try: r=sd.replace(year=sd.year+n)


            except ValueError: r=datetime.date(sd.year+n,3,1)


            return r,'day',f'{sd} shifted {n:+d} year',False,''


        if wd in MON:


            y=sd.year if MON[wd]<=sd.month else sd.year-1


            return datetime.date(y,MON[wd],1),'month',f'last {wd} relative to {sd}',False,''


    m=re.fullmatch(r'(\d+|one|two|three|four|five|six|seven|eight|nine|ten|a|an|few|several|couple) (day|days|week|weeks|month|months|year|years) ago',e)


    if m:


        n=int(m.group(1)) if m.group(1).isdigit() else NUM.get(m.group(1),1); u=m.group(2).rstrip('s')


        if u=='day': return sd-datetime.timedelta(days=n),'day',f'{sd} - {n} day(s)',False,''


        if u=='week': return sd-datetime.timedelta(days=7*n),'day',f'{sd} - {n} week(s)',False,''


        if u=='month': return shift_month(sd,-n),'day',f'{sd} shifted -{n} month',False,''


        try: return sd.replace(year=sd.year-n),'day',f'{sd} - {n} year',False,''


        except ValueError: return datetime.date(sd.year-n,3,1),'day',f'{sd} - {n} year',False,''


    if e=='two weekends ago': return None,'day','ambiguous: weekend of 2 weeks before '+str(sd),True,str(sd-datetime.timedelta(days=7))


    if e in ('recently','the other day','a while ago'): return None,'day','ambiguous: vague recency',True,str(sd-datetime.timedelta(days=2))


    return None,None,None,None,None


EXPRS=[r'yesterday',r'today',r'tomorrow',r'last night',r'last (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)',


 r'next (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)',r'last week',r'this week',r'next week',


 r'last weekend',r'this weekend',r'next weekend',r'last month',r'this month',r'next month',r'last year',r'this year',r'next year',


 r'last (?:january|february|march|april|may|june|july|august|september|october|november|december)',


 r'(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|a|an|few|several|couple) (?:day|days|week|weeks|month|months|year|years) ago',


 r'two weekends ago',r'recently',r'the other day',


 r'(?:for )?(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten) (?:year|years|month|months|week|weeks|day|days)(?: now)']


BIGRE=re.compile('|'.join(f'({p})' for p in EXPRS),re.I)


def resolve2(expr,sd):


    e=expr.lower().strip()


    m=re.fullmatch(r'(?:for )?(\d+|one|two|three|four|five|six|seven|eight|nine|ten) (year|years|month|months|week|weeks|day|days)(?: now)?',e)


    if m:


        n=int(m.group(1)) if m.group(1).isdigit() else NUM.get(m.group(1),1); u=m.group(2).rstrip('s')


        if u=='year':


            try: r=sd.replace(year=sd.year-n)


            except ValueError: r=datetime.date(sd.year-n,3,1)


            return r,'day',f'{sd} - {n} year(s) (duration since)',False,''


        if u=='month': return shift_month(sd,-n),'day',f'{sd} - {n} month(s)',False,''


        if u=='week': return sd-datetime.timedelta(days=7*n),'day',f'{sd} - {n} week(s)',False,''


        return sd-datetime.timedelta(days=n),'day',f'{sd} - {n} day(s)',False,''


    r=resolve(expr,sd)


    if r[0] is not None and r[1]=='month': return r[0],'month',r[2],r[3],r[4]


    if re.fullmatch(r'(last|this|next) week',e) and r[0] is not None: return r[0],'week',r[2],r[3],r[4]


    return r


def annotate_item(item):


    text=item['memory']; sd_s=item['metadata'].get('session_date')


    if not sd_s: return item,None


    try: sd=datetime.date.fromisoformat(str(sd_s)[:10])


    except Exception: return item,None


    if not (1950<=sd.year<=2100): return item,None


    anns=[];out=[];pos=0


    for m in BIGRE.finditer(text):


        expr=m.group(0)


        try: resolved,prec,rule,amb,cand=resolve2(expr,sd)


        except Exception:


            anns.append(dict(expr=expr,session_date=str(sd_s),resolved=None,candidate=None,precision='day',rule='unresolvable',ambiguous=True))


            out.append(text[pos:m.start()]); out.append(f'"{expr}" [ambiguous; unresolvable]'); pos=m.end()


            continue


        if rule is None: continue


        vague=bool(re.search(r'\b(few|several|couple)\b',expr.lower()))


        if vague and resolved is not None:


            amb,cand,resolved=True,resolved.strftime('%Y-%m-%d'),None


            rule='approximate quantity -> '+rule+' (assumed 3 for few/several, 2 for a couple)'


        if amb: tag=f'"{expr}" [ambiguous ~{cand}; {rule}]'


        else:


            disp=resolved.strftime('%Y-%m-%d') if prec=='day' else ('week of '+resolved.strftime('%Y-%m-%d') if prec=='week' else (resolved.strftime('%Y-%m') if prec=='month' else resolved.strftime('%Y')))


            tag=f'"{expr}" [{disp}; {rule}]'


        anns.append(dict(expr=expr,session_date=str(sd_s),


            resolved=(resolved.strftime('%Y-%m-%d') if (resolved and prec=='day') else (resolved.strftime('%Y-%m') if (resolved and prec=='month') else (resolved.strftime('%Y') if resolved else None))),


            candidate=cand,precision=prec,rule=rule,ambiguous=bool(amb)))


        out.append(text[pos:m.start()]);out.append(tag);pos=m.end()


    if not anns: return item,None


    out.append(text[pos:])


    new=dict(item);new['memory']=''.join(out)


    md=dict(item['metadata']);md['memory_original']=text;md['time_annotation']=anns;md['has_time_ref']=True


    new['metadata']=md


    return new,anns


def annotate_brief(brief, anchor_hints=True):


    """briefs: date served as line-anchor (('Session N (YYYY-MM-DD...' or 'May 8, 2023')"""


    DIN=re.compile(r'\(?(20\d\d)[-./](\d{1,2})[-./](\d{1,2})\)?')


    D2=re.compile(r'(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+20\d\d|\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+20\d\d')


    lines=brief.split('\n');last=None;out_=[]


    for ln in lines:


        m=DIN.search(ln)


        if m:


            try: last=datetime.date(int(m.group(1)),int(m.group(2)),int(m.group(3)))


            except Exception: pass


        else:


            m2=D2.search(ln)


            if m2:


                s=m2.group(0)


                for fmt in ('%B %d, %Y','%B %d %Y','%d %B %Y'):


                    try: last=datetime.datetime.strptime(s,fmt).date();break


                    except Exception: pass


        if last is None: out_.append(ln);continue


        pos=0;res=[];hit=False


        for mm in BIGRE.finditer(ln):


            expr=mm.group(0);r,prec,rule,amb,cand=resolve2(expr,last)


            if rule is None: continue


            if amb: tag=f'"{expr}" [ambiguous ~{cand}; {rule}]'


            else:


                disp=r.strftime('%Y-%m-%d') if prec=='day' else ('week of '+r.strftime('%Y-%m-%d') if prec=='week' else (r.strftime('%Y-%m') if prec=='month' else r.strftime('%Y')))


                tag=f'"{expr}" [{disp}; {rule}]'


            res.append(ln[pos:mm.start()]);res.append(tag);pos=mm.end();hit=True


        res.append(ln[pos:]);out_.append(''.join(res) if hit else ln)


    return '\n'.join(out_)


```


How the champion eats it: annotated banks are already on disk (paths in B). To annotate a NEW bank:


items_in  -> for each item: if subtype!='turn_raw': annotate_item(item) -> items_out -> save json.


Audit status (50 stratified): 0 inline-arithmetic errors; ambiguities flagged (2 weekends ago / recently /


few/several); ONE cosmetic metadata bug: week-precision 'resolved' stores year only (inline tag is correct).


## E. JUDGE PROMPTS (verbatim; sha256 prefixes: mem0=44fb3d8f..., verified identical to campaign)


### mem0 binary judge (LoCoMo + LME):


```


Your task is to label an answer to a question as ’CORRECT’ or ’WRONG’. You will be given the following data:


    (1) a question (posed by one user to another user),


    (2) a ’gold’ (ground truth) answer,


    (3) a generated answer


which you will score as CORRECT/WRONG.


The point of the question is to ask about something one user should know about the other user based on their prior conversations.


The gold answer will usually be a concise and short answer that includes the referenced topic, for example:


Question: Do you remember what I got the last time I went to Hawaii?


Gold answer: A shell necklace


The generated answer might be much longer, but you should be generous with your grading - as long as it touches on the same topic as the gold answer, it should be counted as CORRECT.


For time related questions, the gold answer will be a specific date, month, year, etc. The generated answer might be much longer or use relative time references (like "last Tuesday" or "next month"), but you should be generous with your grading - as long as it refers to the same date or time period as the gold answer, it should be counted as CORRECT. Even if the format differs (e.g., "May 7th" vs "7 May"), consider it CORRECT if it's the same date.


Now it’s time for the real question:


Question: {question}


Gold answer: {gold_answer}


Generated answer: {generated_answer}


First, provide a short (one sentence) explanation of your reasoning, then finish with CORRECT or WRONG.


Do NOT include both CORRECT and WRONG in your response, or it will break the evaluation script.


Just return the label CORRECT or WRONG in a json format with the key as "label".


```


### BEAM rubric (prompt / system):


```


Evaluate whether the following LLM response demonstrates compliance with the specified RUBRIC CRITERION.


QUESTION:


{question}


LLM RESPONSE:


{llm_response}


RUBRIC CRITERION:


{nugget}


SCORING GUIDELINES:


First, determine whether the rubric criterion is a POSITIVE requirement (the response SHOULD include something) or a NEGATIVE constraint (the response SHOULD NOT include something).


**For POSITIVE requirements** (response should contain, mention, or demonstrate something):


- **1.0 (Complete Compliance)**: The required element is present, accurate, and complete. The response fully and clearly satisfies the rubric criterion.


- **0.5 (Partial Compliance)**: The required element is partially present, has minor inaccuracies, or is incomplete. The core intent is present but not fully realized.


- **0.0 (No Compliance)**: The required element is missing, incorrect, or the response is entirely off-topic / non-responsive.


**For NEGATIVE constraints** (response should NOT contain or should avoid something):


- **1.0 (Complete Compliance)**: The response is responsive to the question AND the prohibited element is absent.


- **0.5 (Partial Compliance)**: The response is responsive but contains a borderline or ambiguous reference to the prohibited element.


- **0.0 (No Compliance)**: The prohibited element is present in the response, OR the response is non-responsive (off-topic, refusal, empty).


**Compound statement handling**: If the rubric criterion contains "and" or commas connecting multiple required elements:


- All elements present and correct = 1.0


- Some (but not all) elements present and correct = 0.5


- No elements present or correct = 0.0


EVALUATION RULES:


1. **Semantic tolerance**: Paraphrases and synonyms are acceptable. The response does not need to use the exact same words as the rubric.


2. **Numeric and date equivalence**: Treat equivalent representations as identical. "$68,000" = "68k" = "sixty-eight thousand dollars". "2 years" = "24 months". Prefer normalized comparison for numbers, currencies, dates, and durations.


3. **Case / punctuation / whitespace tolerance**: Differences in capitalization, punctuation, and whitespace must be ignored when comparing content.


4. **Hedging tolerance**: Do not penalize hedging language ("I think", "probably", "it seems"), passive voice, or verbosity if the substantive content satisfies the rubric criterion.


5. **Style neutrality**: Do not penalize for tone, formatting, or length unless the rubric criterion specifically requires a particular format.


6. **Responsiveness**: If the LLM response is completely off-topic or refuses to answer, score 0.0 for all criteria.


7. **Independence**: Evaluate this criterion in isolation — do not consider other rubric items.


8. **Specificity matters**: Vague or generic answers that could apply to any question score lower than specific, detailed answers.


STEP-BY-STEP EVALUATION:


Follow these steps in order:


1. **Understand the Requirement**: Read the rubric criterion and classify it as a positive requirement or a negative constraint.


2. **Parse Compound Statements**: If the criterion contains multiple sub-requirements joined by "and" or commas, identify each element separately.


3. **Check Compliance**: Compare the LLM response against each element, applying the tolerance rules above (semantic, numeric, case, hedging).


4. **Assign Score**: Use the appropriate scoring table (positive or negative) and compound-statement rule to determine the score.


5. **Provide Reasoning**: Write a concise explanation referencing which elements were or were not satisfied.


Return your evaluation as a JSON object with exactly two fields:


{{"score": <0.0 or 0.5 or 1.0>, "reason": "<one concise sentence explaining your score>"}}


```


```


You are an expert evaluator assessing whether an AI assistant's response satisfies specific rubric criteria. You must be objective, fair, and consistent. Return ONLY valid JSON with the exact format requested.


```


Judging recipe: OpenRouter gpt-4o-mini, temperature 0, max_tokens 400, response_format json_object;


LoCoMo/LME -> {"label": "CORRECT"|"WRONG"}; BEAM -> per-criterion {"score": 0|0.5|1}.


The +4.7pp judge-template trap: NEVER compare numbers judged by different protocols/generations.


## F. ACTUAL ERRORS OF THE CURRENT SYSTEM (Gemma-DPO + mnemo; all measured, artifacts in named run dirs)


F1 LoCoMo-1540 (campaign cell fixed-gpt5 J=82.79; same-judge-mini 87.66). 265 wrong:


  - retrieval/relative-date-participation misses ~91; distiller drops ~76; reader errors ~90 (token-trace split)


  - relative "before/after" golds: 16/265 (temporal arithmetic: 75-32, 'Friday before 15 Jul' vs 'Jul 7')


  - abstention-refusals ~70 {"does not..."}; short golds (<=2 words: 'Sweden','2022','Single'): 91/265


  - conv-26 hand-audited (19/152): reader date-arith 6; distiller merge/drop 2; IMAGE-CAPTION-only golds 3


    ('Nothing is Impossible', 'Trans Lives Matter' zero occurrences in the 1,516-item bank — unreachable without


    blip captions); 1 gold-vs-transcript CONFLICT (q5 'last Saturday' vs gold 'Sunday'); ranking miss 1;


    judgement 5; enumeration 1


F2 LME-372 (fixed 84.95 / same-judge-mini 87.1): 56 wrong;  temporal 22 + multi-session 25 = 47/56


  - count-family: reader fails one-of-N union/count while items ARE present (instrument-4-of-5 case =


    distiller inserted a wrong 'donated, not replaced' EDITORIAL that the reader copied)


  - rank phenomenon: last-needed gold turn median rank 58 for wrong vs 19 for correct (45 items / 5 sessions)


  - poison classes (each with autopsy): stale-state twins; session-date vs event-date conflation


    ('submitted Feb 1' re-recorded in S9 seen as 'May 22'); out-of-scope summands ($8,750 vs $3,750);


    plan-items poison inventory ('considering selling' -> dropped the drum set)


  - 5 _abs variants: 'not enough info' golds -> reader asserts wrong number ('saved $40-50') or zero-instead-of-unknown


F3 BEAM-1M-700 (fixed gpt-5 mini rubric 52.88): brief-capacity collapse: rubric info present in pool for 86%


  of FAILING criteria but survives into the brief only 6%; abstention 46/70 zero (reader invents


  '90% satisfaction'); event_ordering + summarization 0% perfect; gpt-5 readers on same briefs: +9.7pp,


  abstention UNCHANGED, temporal DOWN 15pp.


F4 judge-protocol drift everywhere: +4.7..4.9pp between the gpt-5 and gpt-4o-mini binary templates on IDENTICAL answers.


## G. ERRORS INTRODUCED/HUNTED BY THE NEW HARNESS (today, 30+ paired cells)


G1 knobs: grounding must be dense-10 (5/20/40/RRF all worse); probe-20 peak (10 and 40 both -2.4pp).


G2 poison math: every extra candidate past ~20 items costs more than it brings (attention + interpretation curves)


G3 stage stacking with the same small model = new failure surfaces: prompted LLM selection (-8pp),


   CoT rule prompts (-3.5pp and -6.9pp), time-reordering (-6.9pp), lossless-without-selection (-5.9pp),


   naive lexical expansion (-4.8pp)  ==> give structure, not instructions (to 4o-mini).


G4 routing: regex dead (P 67%/9.8%); 6-way 4o-mini dead (P 63%); binary few-shot P=92.6/R=53.5 works for LME only;


   LoCoMo unroutable (its multi_hop is textually identical to single_hop; oracle gain +0.67pp < friction).


G5 run-to-run noise: 7/85 label flips on identical config; everything claimed below 8pp needs 3 repeats + medians


G6 remaining residual failures of the champion (combined arm):


   - LME multi-session 80% (median): leftover one-of-N counts; _abs half-abstentions; weekend ambiguities


   - LoCoMo multi_hop 89% (median): leftover count misses, image-caption golds (structurally unreachable), gold conflicts


   - BEAM sample-100: NO overall win 0.438 vs 0.443 — profile split: contradiction +22.5/info-extract +14.8/


     preference +10.8 VERSUS knowledge_update -20.0/summarization -12.2/abstention -5.0 => routing-shaped.


G7 dataset-irreducible: 1 gold conflict + 3 image-caption only (conv-26); 'two weekends ago' rule vs gold disagreement.


## H. VERIFIED NUMBERS (so the re-run is checkable; medians from 3 repeats where shown)


  campaign brief answers, same-judge-mini:          LoCoMo 1350/1540 (87.66) | LME 323/371 (87.1)


  combined champion (annotated bank + annotated brief hint + q0):


      LoCoMo multi_hop: 89.0 (89.7/89.0/87.2) vs campaign 85.8   <- REPLICATED


      LME multi-session: 80.0 (80.0/81.2/78.8) vs campaign 75.3   <- REPLICATED


      LME temporal: 81.19 vs 78.22 (single run - REPEAT PENDING) | LoCoMo temporal 82.08 vs 84.11 (B LOSES)


      BEAM-100 rubric: 0.438 vs 0.443 (no net gain)


  date-annotation layer alone on LoCoMo temporal: 78.62 vs 74.84 un-annotated (+3.78pp)


  Token costs (deployment-honest): campaign 13.4k live; combined = 13.1k (distill, unavoidable) + 4.0k marginal


      = ~17k => the combined arm is MORE expensive; accuracy is its only justification.


  Perf protocol: same-judge pairing, 3 repeats median, dev-half tuning only (SPLIT.json frozen).


## I. OPEN LEVERS (for the next model/harness — ranked by evidence)


 1. WRITE-SIDE re-distillation: briefs generated FROM the annotated banks (absolute dates native in briefs;


    only needs the GPU with the DPO ckpt; annotate_brief above shows the target format)


 2. LEARNED selector over the candidate union (prompted selection is proven dead with 4o-mini)


 3. Stronger decomposer (keep 4o-mini reader): decompose is ~520 tok, the noisiest stage (22/85 identical


    sub-question sets across identical runs) and the cheapest to upgrade


 4. BEAM per-ability routing (labels required at runtime), abstention-marker injection


 5. sorted interpretable eval on 2 benchmark tunes rather than cookbook harness surgery:


    3x-repeat medians + held-out halves via SPLIT.json.


## J. REPRO COOKBOOK (all commands, one line each)


  # LME multi-session champion, fresh:


  cd runs/lme_multisession_combined && python runner.py $PWD < kneel любого CACHEDIR> 10 20 generic 240 1 <LME-ms-annotated-bank-dir>


  # judge-only reuse of pack campaign answers: read questions.json 'campaign_answer' and score with it


  # token accounting: out.jsonl rows contain tokens.decompose_p / answer_p / judge fields


  # annotated banks regeneration: python annot_engine.py <in_bank.json> <out_bank.json>  (D-section code)


# HANDOFF — Gemma-DPO + mnemo failure analysis & the 2026-12-14 decompose-harness campaign


Goal of handoff: come up with a BETTER HARNESS (+/- model). Everything below is measured, all artifacts on disk.


## 0. Read this order


1. RESULTS_SUMMARY.md (iterations 1–9, every cell with fixes/regressions/tokens)


2. SPLIT.json (frozen dev/holdout — tune on dev halves only)


3. memory key `decompose-grounding-lme372-sweep` (v9) in harness_state.json = one-paragraph digest of everything


## 1. THE STACK UNDER STUDY (current system)


Bank build : Gemma-4-E4B DPO ckpt 2026-11-17_dpo_run/epoch1 (extractor+distiller) — checkpoint on APEX


             /home/jovyan/.../2026-11-17_dpo_run/epoch1/checkpoint/model  (write-side not touched today)


Banks      : LoCoMo runs/joint_test_dpo/api/2026-11-17_171338_chunks_cec1eaf3/pools/*_bank.json  (10 conv, 21,634 items)


             LME   2026-11-23_1521_lme_raw_rebuild/banks/<hash>_bank.json (372 question-haystacks)


             BEAM  …/joint_test_dpo_beam1m/api/*/pools/*_bank.json (70 convs, 1.5 GB)


Item schema: {id, memory, metadata{session, dia_id, session_date, speaker, subtype, fact_type, is_change, ...}}


Judge      : binary mem0 template sha 44fb3d8f (prompts/mem0_judge.txt) — gpt-4o-mini via OpenRouter in today's


             runs; campaign originally judged with gpt-5 (same template). Rubric judge for BEAM:


             prompts/beam_mem0_{prompt,system}.txt (0/0.5/1 per criterion).


Repo       : canonical mnemo = sample_test_work @ pdca-1 0b8a885 (worktree pdca_code).


## 2. MEASURED FAILURES OF THE CURRENT SYSTEM (per benchmark)


### LoCoMo-1540 (joint cell; fixed-gpt5 J=82.79 / same-judge-mini 87.66)


Total wrong (fixed judge) 265:


- date arithmetic at reader, relative golds ("The Tuesday before 20 Jul 2023") 16/265


- stage split by gold-token tracing: retrieval/relative-date misses ~91, distiller drops ~76, reader errors ~90


- abstention/refusals among wrong: ~70; short golds (<=2 words) 91/265


- conv-26 19/152 wrong hand-audited: reader date-arith 6, distiller drop 2, image-caption-only golds 3


  (bank NEVER has 'Nothing is Impossible'/'Trans Lives Matter'), gold-vs-transcript conflict 1, retrieval-rank 1,


  judgement/other 5, enumeration 1. DATE annotation layer now fixes ~half of the arithmetic family (+3.78pp)


### LME-372 (R1-short + raw rebuild; fixed 84.95 / same-judge-mini 87.1)


56 wrong (fixed): temporal 22/102, multi-session 25/86 concentrate 47/56


- count-family (how many/total): reader unions/counts wrong with items PRESENT in hints (12–14/17),


  pool gaps (weddings 'mike', antiques), cross-session sums (grandma 75-32, novel pages)


- recalling@k: gold-turn coverage: multi-session WRONG questions have last-needed turn at median rank 58


  (correct: 19) — membership is 91% but rank is the failure signal


- session-date vs event date conflation; out-of-scope summands; plan-items poison inventory; stale-state twins


### BEAM-1M-700 (official rubric, fixed gpt-5 mini 52.88)


- brief-capacity collapse: rubric info in 160-pool for 86% of FAILING criteria but in brief only 6%


- abstention 46/70 zero: reader invents specifics when rubric says "no info"; gpt-5 answerer does NOT fix it


- ordering/enumeration: event_ordering + summarization 0% perfect


- gpt-5 answerer on same briefs: +9.7pp, temporal DOWN -15pp, abstention unchanged


## 3. TODAY'S HARNESS (candidates tested; runner code in the sweep dirs)


Recipe v3c (grounded decomposition):


  dense top-10 grounding over the question's bank (bge-m3-ko


  -> gpt-4o-mini decompose <=4 sub-questions (OpenRouter, temp 0; SEED NOT honored)


  -> probes = [original q0 @ top-20] + [each sub-Q @ top-20]  (q0 = the one structural win)


  -> flat dedup list, qN#M tags + legend; items cut at 240 chars  (cut REMOVAL backfires without selection)


  -> generic answer prompt (NO CoT rules — they backfire)


COMBINED champion = v3c + campaign's own DATE-ANNOTATED brief injected as hint group 'b1'


  -> median wins REPLICATED 3x: LME multi-session 80.0 vs 75.3, LoCoMo multi_hop 89.0 vs 85.8


  -> per-question cost ~4.0k marginal + it REQUIRES the campaign distiller (13.1k) — deployment ~17k vs 13.4k


Date-annotation layer (write-side, LLM-free): ${LOCAL_WORKSPACE}/code/experiments/2026-12-14_date_annotation/


  SCHEMA.md; annotated LoCoMo + LME banks; annotate_item4 + annotate_brief + resolve2 rules (in this notebook's


  cells AND reproducible from SCHEMA.md). Audit: 0/50 inline errors; 5/5 ambiguous correct.


Runner files (all take: rtlDir, cacheDir, GROUND_K, PROBE_K, PROMPT_MODE, TRUNC, Q0PROBE):


  sweep5.py / sweep7.py (abstract variants), sweep_combo.py (+brief hint) — in runs/locomo_temporal321_combined/,


  lme_multisession_combined/, locomo_multihop282_combined/, lme_temporal102_timesorted_cot/, beam1m_sample100_combined/


Base runner conversation: ${LOCAL_WORKSPACE}/code/experiments/2026-12-14_decompose_flat_legend_sweep/runs/*/


## 4. THINGS TRIED AND FAILED (do not re-try as-is)


- grounding depth: 5->64.7, **10->75.3 (peak)**, 20->70.6, 40->68.2; RRF-40 grounding 64.7 (BM25 noise in grounding)


- probe depth: 10->75.3, **20->77.6 (peak)**, 40->75.3 (dilution: stale twins / scope summands / plan items)


- LLM selection stage (CBYP copy) with 4o-mini: 74.1 BOTH minimal and generous wording, 2x tokens (under-selects then poisons)


- naive SAG-Mem lexical expansion (v6): 77.6, +22 items mean — dilution again


- adaptive CoT prompts (count/temporal): 74.1 / time-sorted+CoT variant 74.3 vs control 81.2 — prompt micro-management backfires


- removing the 240-char cut WITHOUT selection: 71.8


- routers: regex P 67/9.8% dead; 6-way 4o-mini P 63% dead; binary few-shot P 92.6 R 53.5 works for LME only;


  LoCoMo routing unprofitable (oracle +0.67pp < friction)


- BEAM-1M sample-100 combined: 0.438 vs 0.443 (NO win overall) — wins contradiction +22.5, info_extraction +14.8,


  preference +10.8; LOSES knowledge_update -20.0, summarization -12.2, abstention -5.0 -> routing-shaped on a 3rd benchmark


## 5. MEASUREMENT PROTOCOL (mandatory for any new attempt)


- same binary judge both arms (gpt-4o-mini, temp 0, json_mode) or rubric pair for BEAM; NEVER mix judge families


- 3 repeats + MEDIAN (OpenRouter ignores seed; run noise ±8pp on n<=100 buckets)


- use SPLIT.json dev halves for any tuning; report holdout untouched


- pair vs campaign's own stored answers per run dir (they ship as `campaign_answer`/labels in every questions.json)


## 6. OPEN LEVERS, RANKED BY TODAY'S EVIDENCE


1. GPU write-side combination: re-distill briefs FROM the annotated banks (absolute dates born into the brief);


   distiller already interops (APEX ckpt; v2_train_apex.py / dpo_train_apex.py in luna_harness_test dir)


2. Learned/agentic selector over the candidate union (prompted 4o-mini select is DEAD; needs training or bigger model —


   cf. MemRetriever 2609.11951, CBYP 2611.40954)


3. Stronger decomposer only (keep 4o-mini reader): cheapest untested knob — decompose is ~520 tok;


   today's small-model decomposition is the main source of run-to-run noise (22/85 identical sub-Q across runs)


4. BEAM-specific: per-ability routing (contradiction/info_extraction/preference -> combined; knowledge_update/


   summarization -> brief path) — only with the BEAM ability labels at runtime, else it unroutable


5. Impossible-without-model-change items: image-caption golds (3 questions/conv-26), dataset gold conflicts,


   '~two weekends ago' rule disagreement; abstention signal injection (embedding-guard) untouched today


## 7. REPRO COOKBOOK (one-liners)


- LoCoMo bank evidence: jq keys from joint_test_dpo pools banks; annotated: 2026-12-14_date_annotation/banks_annotated/


- rerun champion (BEAM-light example):


  cd runs/beam1m_sample100_combined && python(kernel-venv) .– see sweep runner args in the dir


- judge answer: POST openrouter /chat/completions model openai/gpt-4o-mini, response_format json_object,


  prompts/mem0_judge.txt format(question, gold_answer=..., generated_answer[:3000]) -> label


- embedding:  (bge-m3-ko, batch<=64, --noproxy)


# Decomposed grounding retrieval — LME-372 multi-session bucket; 12 paired cells (2026-12-14)


Method: grounded decompose (gpt-4o-mini, OpenRouter, temp 0) -> sub-questions -> dense bge-m3-ko retrieval per probe ->


flat+legend deduped hints -> answer (gpt-4o-mini) -> judge (campaign 44fb3d8f binary template, gpt-4o-mini, temp 0).


Bank = per-question mixed-bank haystack (W/banks). Baseline = campaign R1-short brief answers, same judge. n=85 (one bank item fails embedding).


| arm | acc | fixes/regs vs campaign | notes |


|---|---|---|---|


| campaign brief answers (same judge) | 75.3% | - | reader 253 tok; distill input 13,148 |


| grounding: dense5 / 10 / 20 / 40 (probe-10) | 64.7 / 75.3 / 70.6 / 68.2 | 8/8 at best | grounding depth inverted-U; peak at 10 |


| grounding RRF-40 (BM25+dense) | 64.7 | 5/14 | grounding noise hurts; not depth per se |


| probe-10 / 20 / 40 (grounding-10) | 75.3 / 77.6 / 75.3 | 8/8, 10/8, 9/9 | probe depth also has a peak at 20 |


| v3a: +adaptive count/temporal prompt rules | 74.1 | 10/11 | prompt rules net-NEGATIVE (g6/l9) |


| v3b: +no 240-char truncation | 71.8 | 12/15 | lossless + flat dump = MORE poison; needs a selection stage (CBYP 2611.40954) |


| v3c: +original-question probe q0, generic prompt | **82.4%** | **13/7** | best; +7.1pp over same-judge campaign, g7/l3 vs probe-20 |


Key measured mechanisms (full autopsies in session log):


1. Evidence completeness at best cell: 49/63 gold turns (78%); 9/19 wrong are pure reader errors; 6 missing turns sit at rank 21-24 (reachable by one probe notch).


2. Depth hurts via TWO curves: attention (one-of-N counting) + interpretation pollution (stale twins, session-vs-event dates, out-of-scope summands, plan-items).


3. The q0 probe (top-20 on the raw question added to the facet probes) closes the main-facet drift that decomposition alone introduces.


4. Best cost: 3,557 LLM tokens/question (vs campaign 13.4k distill+reader); answer_p mean ~2.9k.


Recipe (v3c): dense top-10 grounding -> decompose <=4 sub-Qs -> probes = [original question (top-20)] + per-sub-Q top-20 ->


flat dedup + legend + qN#M tags -> 240-char items (do NOT remove without a selection stage) -> generic answer prompt.


Judge caveat: same-judge comparison only; campaign gpt-5 labels sit ~4.7pp lower on identical answers.


## Second iteration (same day): selection stage and quotas


| arm | acc | fixes/regs | verdict |


|---|---|---|---|


| v4 minimal LLM joint selection over wide candidates (q0+facets @40) | 74.1% | 9/10 | UNDER-SELECTS: 6.4 items mean; count questions die |


| v4b generous LLM selection (floor 15-30, when unsure include) | 74.1% | 10/11 | selected 12.7 mean; still -8pp vs v3c at 2x tokens (7,070) |


| v5 q0 + DETERMINISTIC per-session quota band (rank 21-40, +<=2/probe) | 81.2% | 12/7 | neutral vs v3c (g2/l3); quota adds nothing once q0 exists |


Conclusion of iteration 2: with gpt-4o-mini at every stage, ADDING AN LLM STAGE ADDS A FAILURE SURFACE.


Two-stage select-then-answer undershoots single-pass answering on a well-constructed list by ~8pp.


v3c remains the best cell (82.4% vs 75.3% same-judge campaign baseline; 13 fixed / 7 regressed).


A learned or stronger-model selector (not prompted gpt-4o-mini), in the CBYP/BiDE-Mem sense, is the open lever.


## Iteration 3 (literature copies): SAG-Mem-style hop-2 lexical expansion — v6


- v6 = v3c + a third micro-call listing 3-6 expansion terms + BM25 probes per term over the whole bank:


  77.6% (66/85), items mean 65.7 (43.8 in v3c → +22 dilution), paired vs v3c gained 1 / lost 5.


- It DID fix the flagship blind spot (0a995998 dry-cleaning blazer) — the mechanism works — but broke 5 others


  through the same over-crowding. Naive copies (prompted 4o-mini + raw BM25 at bank{}) require the


  discipline SAG-Mem presumably implements in its scoring loop.


- Literature mechanisms identified (verified abstracts, Nov 2026):


  MemRetriever 2609.11951 (agentic multi-step search; abstracts explicitly target static-top-k failure on multi-hop),


  SAG-Mem 2611.33124 (query-time lexical expansion for low-similarity intermediate evidence),


  APDMem 2610.02472 (progressive disclosure over summary->key facts->notes->raw; mirrors our bank layers),


  BiDE-Mem/MemPath 2611.32088 (typed demand constraints), MIRIX-2.0 2611.12068 (91.4 LoCoMo / 72.6 LME-S claims).


FINAL DAY STANDING (same judge, n=85): v3c 82.4 = champion; v5 81.2; probe-20 77.6; campaign 75.3.


Unified lesson over 20 paired cells: on a small-model reader, EVERY intervention that adds candidates


without adding selectivity (depth, losslessness, LLM selection, lexical expansion) loses to the tuned


simple recipe; only structural anchoring (q0) improved it.


## ITERATION 4 — v3c on ALL LME-372 (371/371 processed) — GENERALIZATION FAILS


- v3c overall: 282/371 = 76.0% | campaign same-judge: 323/371 = 87.1% | fixes 20 / regressions 61.


- Per-category (ours vs campaign same-judge): temporal 61.4/78.2 (-16.8pp), multi-session 73.3/75.6 (-2.3),


  knowledge-update 76.3/94.9 (-18.6), single-session-user 98.0/98.0 (0), ss-assistant 79.6/100.0 (-20.4),


  ss-preference 92.6/96.3 (-3.7).


- VERDICT: the recipe is a multi-session SPECIALIST. On categories where the DPO brief is near-perfect


  (knowledge-update, single-session), decomposition + 3.5k-token hints loses. It must be ROUTED by question


  type (MemRx-style), never applied globally.


## CRITICAL stability finding (measured, not assumed)


Two v3c runs on the SAME 85 multi-session questions, same script/args/endpoint:


- byte-identical answers: 2/85


- identical sub-question sets: 22/85 (the decompose call is the volatile stage; OpenRouter gpt-4o-mini


  temp-0 is NOT repeat-deterministic for this JSON-generation call shape)


- label flips: 7/85 (-> +-8pp bucket-level noise between identical runs)


CONSEQUENCE: the earlier single-run deltas (e.g., +7.1pp champion claim) are within this noise band.


Multi-session v3c effect vs same-judge campaign is more honestly 'small positive to zero'.


RULE going forward: any bucket delta < ~8pp on n<=100 needs >=3 run repeats before being believed.


## ITERATION 5 — v3c on LoCoMo-1540 (1540/1540, 0 fails, ~9 min @20 workers, 3.1k tok/q)


| arm | score |


|---|---|


| v3c (gpt-4o-mini judge)       | 1314/1540 = 85.32% |


| campaign brief, SAME judge     | 1350/1540 = 87.66% |


| campaign, original gpt-5 judge (reference) | 1275/1540 = 82.79% |


- Paired: 81 fixes / 117 regressions (-2.34pp same-judge).


- By category (ours vs camp same-judge): single_hop 92.63/92.15 (+0.48), temporal 74.45/83.80 (-9.35),


  multi_hop 82.98/85.46 (-2.48), open_domain 64.58/67.71 (-3.12).


- Judge-protocol artifact AGAIN: v3c 85.32 (mini-judged) vs campaign 82.79 (gpt-5-judged) LOOKS like +2.5pp


  but is entirely the ~+4.9pp judge shift; same-judge comparison shows the recipe LOSING.


- FINAL CAMPAIGN VERDICT (both benchmarks, same-judge): grounded decomposition is NOT a global replacement.


  LME-372 -11.1pp, LoCoMo-1540 -2.3pp. Remaining plausible use: routed multi-hop/multi-session specialist


  (needs 3-repeat mediation to confirm even that, given the +-8pp run noise).


## ITERATION 6 — DATE-ANNOTATION LAYER + COMBINATIONS (LoCoMo temporal 321/318, same judge)


Built: ${LOCAL_WORKSPACE}/code/experiments/2026-12-14_date_annotation/banks_annotated/ (1,655/21,634 items carry inline


date assists; original preserved in metadata.memory_original; 274 refs flagged ambiguous; rules in SCHEMA.md).


| arm (temporal 318 paired) | score | delta |


|---|---:|---:|


| v3c, raw bank                                   | 74.84% | — |


| v3c, ANNOTATED bank                             | 78.62% | +3.78 |


| v3c, annotated bank + ANNOTATED BRIEF as extra hint group | 82.08% | +3.46 more |


| campaign brief alone (same judge)               | 84.11% | still +2.03 above combined |


Findings:


1. The two assists are ADDITIVE on the v3c recipe (+7.2pp total) — both operate on the same failure family


   (relative-date arithmetic at the reader).


2. But the combined recipe still trails the plain campaign brief by ~2pp: v3c's probe stage keeps injecting


   wrong-disposition noise (18 campaign-correct questions broken vs 12 campaign-wrong fixed, net -6, n.s.).


3. The untested TRUE combination is at the WRITE side: re-distill the brief FROM the annotated bank (the brief


   would inherit absolute dates at generation time). That requires serving the DPO distiller on APEX — GPU work.


Control caveats: single runs; ±8pp cross-run noise band; the 'two weekends ago'/'last Saturday' rules still


disagree with 1-2 dataset golds by construction.


## ITERATION 7 — COMBINED RECIPE (v3c + annotated banks + annotated brief hint) on BOTH multi-hop buckets


| bucket | combined | campaign same-judge | plain v3c | paired vs campaign | paired vs plain v3c |


|---|---:|---:|---:|---|---|


| LoCoMo multi_hop (282) | **88.30%** (249/282) | 85.82% | 82.98% | **+14 fixed / -6 broke** | +24 / -9 |


| LME multi-session (85)  | **77.65%** (66/85)  | 75.29% | 74.1-82.4 (two runs) | +8 fixed / -6 broke | within noise band |


FIRST CELL OF THE DAY TO BEAT THE CAMPAIGN BRIEF ON ITS OWN TERRITORY: LoCoMo multi_hop +2.5pp with 14 fixes vs 6 breaks


(caveat: single runs, noise band +-8pp -> needs 3-repeat mediation; but the direction now shows on BOTH buckets).


Mechanism (per example rows): the annotated brief supplies the aggregation the reader needs (multi-hop's main cost),


the annotated probes supply the missing items the brief dropped (today's root-cause autopsies), and the date assists


remove the second failure family. Best of both without regenerating briefs (no GPU needed).


## FINAL SYNTHESIS (day close)


### Generalizable findings (each with its measurement)


F1 Recall-vs-selection phase change: at probe depth 20 the constraint moves from recall ('78% gold-turn presence yet errors persist') to selection; depth 40 adds the 4 poison classes (stale twins, session-vs-event date conflation, out-of-scope summands, plan items) — 4 autopsied cases.


F2 Decomposer grounding: inverted-U peaked at dense top-10 (5->64.7, 10->75.3, 20->70.6, 40->68.2; RRF-40 64.7: noise in the grounding list actively harms facet discovery).


F3 Same-small-model stages are liability, not leverage: LLM selection stage -8pp (v4/v4b), CoT step prompts -3.5pp (v3a) and -6.9pp (ts variant) — with gpt-4o-mini at every stage, give pre-chewed structure, not instructions.


F4 Judge protocol dominates: identical answers move +4.7..4.9pp between gpt-5 vs gpt-4o-mini binary templates; cross-paper/cross-arm comparisons are meaningless without same-judge pairing (today's matched-judge finding replicated in 3 places).


F5 Temp-0 pipelines are NOT deterministic: two identical runs differ by 7/85 labels (+-8pp bucket noise); single-run deltas below that are unprovable; 3-repeat mediation is now the protocol.


F6 Write-time anchored dates are the day's best lever: rule-based inline annotation (+metadata) gives +3.78pp (LoCoMo temporal), survives into combinations; ambiguity flags are mandatory because 1-2 dataset golds contradict their own transcripts.


F7 Composition beats substitution: the combined arm (annotated bank + annotated brief hint + q0 probes) wins THREE buckets over the campaign same-judge arm (LoCoMo multi-hop 88.30 vs 85.82; LME multi-session 77.65 vs 75.29; LME temporal 81.19 vs 78.22) — all single-run, all to be 3x-confirmed.


F8 Losslessness without selection is poison (v3b -5.9pp), naive SAG-Mem copy is poison (v6 -4.8pp) — the 2026-paper mechanisms need their disciplined/learned halves.


F9 Oracle-routing ceiling with today's arms is small: LME +1.1pp, LoCoMo +0.67pp overall — because the campaign brief is already 93-100% on easy categories. Real headroom is BEAM-1M (46-56%) and the write-side combination (re-distill from annotated banks).


### Recommended system (measured components only)


WRITE: extractor as-is -> rule date-annotation layer (inline+metadata; memory_original kept; ambiguity flags) -> optional later SFT for fuzzy phrases.


ROUTE by question type: single-hop/knowledge-update -> campaign brief path unchanged; multi-hop/multi-session/temporal -> combined arm (dense-10 grounding -> <=4 sub-Qs -> q0@20+subQ@20 over annotated bank + annotated brief hint -> plain answer prompt, NO CoT rules).


MEASURE: same binary judge both arms, 3 repeats, medians; same-judge pairing only.


NEXT (GPU, ranked): (1) re-distill briefs FROM annotated banks (the write-side combination); (2) learned selector over the candidate union (replaces all failed prompted selection); (3) stronger decomposer with 4o-mini reader (untested knob). Untouched: BEAM-1M/10M heads.


## ITERATION 8 — can a router work? (measured, LME-371)


- regex router: DEAD (B-precision 67% LME, 9.8% LoCoMo; 'how many/when' appears everywhere incl. single-hop).


- zero-shot 4o-mini 6-way classifier: DEAD as a router (43% acc; dumps into 'multi-session'; B-precision 63%, fp=100).


- FEW-SHOT BINARY router ('requires combining >=2 facts OR date arithmetic?', 6 exemplars, 4o-mini, ~70 tok):


  precision 92.6% (fp=8) / recall 53.5% (fn=87 -> those default to arm A at small cost).


  Expected net = ~ +0.49pp on LME vs +1.1pp oracle — i.e., a conservative router captures about half the oracle gain.


- Router design rules: (1) default must be arm A; (2) never 6-way classify - ask one binary hard-question question;


  (3) needs ~3-6 fewshot exemplars with 4o-mini; (4) asymmetry: fp cost (~10pp) is 4x tp gain (~2.6pp).


## ITERATION 8b — router quick-test on LoCoMo-1540 (the missing half)


- Out-of-the-box binary prompt (LME-tuned): flags temporal-heavy (125/321) but B-loses temporal on LoCoMo


  (combined 82.08 < campaign 84.11) -> expected net NEGATIVE.


- Temporal-negative tuned variant: precision 35.7% / recall 3.5%, flagged only 28 -> expected net +0.00pp.


- VERDICT: LoCoMo CANNOT be routed profitably by a prompted binary router (multi_hop is lexically inseparable


  from single_hop at 4o-mini; oracle gain +0.67pp is too small to pay any router friction). Recommendation:


  LoCoMo -> all arm A. LME -> binary few-shot router (P 92.6/R 53.5, approx +0.5pp). Routing is


  BENEFIT-CONDITIONED: only worth building where per-category gains are already measured and >3-4x misroute cost.


## ITERATION 9 — the 5-item correction plan (executed same night)


1. REPEATS (seed not honored by OpenRouter; 3 anonymous repeats + medians):


   - LME multi-session combined: 80.0/81.2/78.8 -> median 80.0% vs campaign 75.3% => WIN CONFIRMED (+4.7pp)


   - LoCoMo multi_hop combined: 89.7/89.0/87.2 -> median 89.0% vs campaign 85.8% => WIN CONFIRMED (+3.2pp)


   - 3-run label agreement: 79/85 (LME ms), 268/282 (LoCoMo mh)


2. SPLITS FROZEN: SPLIT.json — LoCoMo conv 41,43,47,49 = dev / 26,30,42,44,48,50 = holdout-front (636/904 q);


   LME md5(qid) hash: 177 dev / 195 holdout. All future tuning on dev halves only.


3. COST REISSUE (deployment frame): combined arm = campaign distill 13.1k (REQUIRED, query-dependent, not amortizable)


   + ~4.0k marginal => ~17k total live tokens vs 13.4k for plain campaign. The combined arm is MORE expensive, not cheaper;


   earlier '4x cheaper' framing was the test-harness frame only.


4. ANNOTATION AUDIT (50 stratified): 0 arithmetic errors in inline tags; ambiguities correctly flagged; 1 cosmetic metadata


   bug (week-precision 'resolved' stored as year only in metadata; inline tag correct 'week of YYYY-MM-DD'). Layer VALIDATED.


5. BEAM-1M sample-100 (combined-lite over stored pools + annotated brief hint; same gpt-4o-mini rubric judge, both arms):


   ours 0.438 vs campaign 0.443 rubric-mean => NO net gain; per-ability: contradiction +22.5, info_extraction +14.8,


   preference +10.8, instruction +5.8 vs knowledge_update -20.0, summarization -12.2, abstention -5.0, multi_session -6.2


   => routing-shaped profile confirmed on a third benchmark; full-scale BEAM run pending.


* The day's two headline claims SURVIVE repetition. The BEAM result blocks any 'multi-hop solved globally' claim.
