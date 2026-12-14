"""Private, network-disabled vLLM batch worker. Prompts and traces stay on DGX."""
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time


def sha(value):
    return hashlib.sha256(value.encode()).hexdigest()


def save(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False))
    tmp.replace(path)


def main():
    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    import vllm
    role = sys.argv[1]
    model = os.environ["MODEL"]
    root = Path(role)
    root.mkdir(exist_ok=True)
    tokenizer = AutoTokenizer.from_pretrained(model, local_files_only=True)
    limit = 32768
    llm = LLM(model=model, enforce_eager=True, language_model_only=True,
              max_model_len=limit, max_num_seqs=32, max_num_batched_tokens=8192,
              kv_cache_memory_bytes=6 * 2**30, gpu_memory_utilization=0.3,
              enable_prefix_caching=True, generation_config="vllm",
              seed=17, disable_log_stats=True)
    identity = {"role": role, "version": vllm.__version__, "context": limit,
                "worker": sha(Path(__file__).read_text()), "model": os.environ["IDENTITY"],
                "template": sha(tokenizer.chat_template)}
    save(root / "ready.json", identity)

    def generate(inputs, seed):
        prompts = []
        results = []
        indices = []
        for i, (system, user) in enumerate(inputs):
            chat = [{"role": "system", "content": system}, {"role": "user", "content": user}]
            tokens = tokenizer.apply_chat_template(chat, tokenize=True, return_dict=False,
                                                   add_generation_prompt=True, enable_thinking=False)
            results.append({"input_sha": sha(json.dumps([system, user])), "length": len(tokens),
                            "tokens_sha": sha(json.dumps(tokens)), "status": "context_limit"})
            if len(tokens) < limit:
                indices.append(i)
                prompts.append({"prompt_token_ids": tokens})
        if prompts:
            params = SamplingParams(temperature=0, seed=seed, max_tokens=None)
            outputs = llm.generate(prompts, params, use_tqdm=False)
            for i, out in zip(indices, outputs, strict=True):
                g = out.outputs[0]
                answer = g.text.strip()
                valid = (g.finish_reason == "stop" and answer and
                         not re.search(r"<think>|<\|channel>thought|^thought\s*\n", answer, re.I))
                results[i].update(status="ok" if valid else "incomplete",
                                  finish=g.finish_reason, text=answer)
        return results

    probe = generate([("Return the requested word only.", "Reply with READY.")], 17)[0]
    save(root / "preflight.json", probe)
    if probe["status"] != "ok" or probe["text"].strip(". \n") != "READY":
        raise RuntimeError("Preflight failed")
    idle = time.monotonic()
    while time.monotonic() - idle < 1800:
        if (root / "STOP").exists():
            return
        for path in sorted(root.glob("*.job")):
            out = path.with_suffix(".result")
            if out.exists():
                continue
            job = json.loads(path.read_text())
            assert set(job) == {"inputs", "seed"}
            rows = []
            for start in range(0, len(job["inputs"]), 32):
                rows.extend(generate(job["inputs"][start:start+32], job["seed"]))
                save(path.with_suffix(".progress"), {"done": len(rows)})
            save(out, {"identity": identity, "job_sha": sha(path.read_text()), "rows": rows})
            print("complete", path.stem, len(rows), flush=True)
            idle = time.monotonic()
        time.sleep(1)


if __name__ == "__main__":
    main()
