# Provenance and limits

## Origin

Prepared on 2026-12-14 for the user's request to upload code and enable Codex/Astra
to improve a Gemma 4B memory system. The supplied email was read as source material.
Its body was converted from HTML to text, then internal numeric endpoints, personal
workspace prefixes, email addresses and recognizable key strings were sanitized.
The received narrative and code excerpts are in reference/received_handoff.md.
The image attachment was not needed and is not redistributed.

The source identifies canonical mnemo as pdca-1 @ 0b8a885 and reports a Round 1 DPO
checkpoint dated 2026-11-17. These identities are user-reported until checked on the
actual machine. The original package is incomplete in the email: essential helpers,
module imports, some prompts, endpoints and full runners are omitted or corrupted.

## New implementation

gemma_memory_lab/ is newly written code. It implements the research concepts and
correctness controls described in README.md. It is not a reconstructed binary-identical
mnemo release and does not inherit its claimed scores. The default fresh prompts are
new. The binary/rubric judge template files were extracted from the user source:

- prompts/mem0_from_handoff.txt SHA-256:
  639f340ca35ba338325cf79c2522c8870c898c374c732affd9f20c8dcaeba7c4
- prompts/beam_from_handoff.txt SHA-256:
  058d36c642baf98936daecc76a51447fb0d816c01db442c62aad7141394dd05d

Their formatting hashes differ from the canonical prefixes quoted in the email.
Use the actual local prompt files and rejudge both arms if exact historical protocol
matching is required. The local fallback prompts in prompts.py are a separately named
adapted protocol, not an attempt to reproduce the historical hash.

## What validation means

Unit and integration tests use synthetic inputs and fake transports/local fixtures.
They establish source preservation, protocol boundaries, failure accounting, identity
checks, arithmetic and API behavior. They do not measure Gemma capability, validate a
real checkpoint, prove semantic entailment, or establish a benchmark improvement.

Real API endpoints, source banks and APEX GPUs are not available in the packaging
environment. Astra must configure and run them in the authorized local environment.
No remote Astra session is started merely by adding this folder to Git.

## Primary background references

- LoCoMo source/data format: https://github.com/snap-research/locomo
- LongMemEval source/evidence annotations: https://github.com/xiaowu0162/LongMemEval
- LongMemEval methodology: https://arxiv.org/abs/2410.10813

Current empirical claims must come from actual run artifacts and source inspection.
