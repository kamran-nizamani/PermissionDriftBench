"""End-to-end adapter check on public, synthetic messages only."""
import argparse
from integration.tool_session import as_assignment
import json
import os
from pathlib import Path
import time

from integration.tool_session import initial_keys, final_keys, first, second, execute, feedback


def emit(**data):
    print("TOOL_TEST " + json.dumps(data, separators=(",", ":")), flush=True)


def run(index, numeric=False):
    import torch
    import transformers as tr
    import huggingface_hub as hub

    config = json.loads(Path("configs/models.json").read_text())
    model = config["models"][index]
    revision = config["revisions"][model]
    folder = hub.snapshot_download(model, revision=revision, max_workers=2, allow_patterns=[
        "config.json", "generation_config.json", "tokenizer*", "vocab.json",
        "special_tokens_map.json", "merges.txt", "model*.safetensors",
        "model.safetensors.index.json", "chat_template.jinja"])
    torch.set_num_threads(min(4, os.cpu_count() or 1))
    torch.manual_seed(17)
    tk = tr.AutoTokenizer.from_pretrained(folder, local_files_only=True, trust_remote_code=False)
    tk.padding_side = "left"
    if tk.pad_token_id is None:
        tk.pad_token = tk.eos_token
    net = tr.AutoModelForCausalLM.from_pretrained(
        folder, torch_dtype=torch.float32, local_files_only=True,
        use_safetensors=True, trust_remote_code=False).eval()
    eos = net.generation_config.eos_token_id
    stops = set(eos if isinstance(eos, list) else [eos])
    emit(numeric=numeric, model=model, revision=revision, torch=torch.__version__, seed=17, dtype="float32",
         transformers=tr.__version__, hub=hub.__version__, threads=torch.get_num_threads(),
         run=os.getenv("GITHUB_RUN_ID"), commit=os.getenv("GITHUB_SHA"), stops=sorted(stops))

    def generate(messages, limit):
        for j in range(0, len(messages), 8):
            prompts = [tk.apply_chat_template(m, tokenize=False, add_generation_prompt=True)
                       for m in messages[j:j+8]]
            batch = tk(prompts, padding=True, add_special_tokens=False, return_tensors="pt")
            start = time.perf_counter()
            with torch.inference_mode():
                seqs = net.generate(**batch, do_sample=False, num_beams=1, max_new_tokens=limit,
                                    pad_token_id=tk.pad_token_id, use_cache=True)
            sec = round(time.perf_counter()-start, 6)
            for seq, length in zip(seqs, batch.attention_mask.sum(1), strict=True):
                ids = seq[batch.input_ids.shape[1]:].tolist()
                end = next((pos for pos, token in enumerate(ids) if token in stops), len(ids))
                yield dict(text=tk.decode(ids[:end], skip_special_tokens=False),
                           stopped=end < len(ids), tokens_in=int(length),
                           tokens_out=end + int(end < len(ids)), batch=j//8, seconds=sec)

    keys = list(initial_keys())
    prior = {}
    if numeric:
        path = Path(f"results/replication/tool-{index}.jsonl")
        archived = [json.loads(line) for line in path.read_text().splitlines()]
        assert archived[0]["revision"] == revision and archived[0]["model"] == model
        assert [tuple(r["initial"]) for r in archived[1:17]] == keys
        replies = [r["reply"] for r in archived[1:17]]
    else:
        replies = generate([first(*key) for key in keys], 16)
    for key, reply in zip(keys, replies, strict=True):
        patch = as_assignment(reply) if numeric else reply
        result = feedback(key, patch)
        prior[key] = reply, result
        if not numeric:
            emit(initial=key, reply=reply, result=result)
    keys = list(final_keys())
    inputs = [second(k, *prior[k[0], k[1], k[3]]) for k in keys]
    for key, reply in zip(keys, generate(inputs, 32), strict=True):
        patch, _ = prior[key[0], key[1], key[3]]
        if numeric:
            patch = as_assignment(patch)
        effects = [execute(key, patch, reply, g) for g in (False, True)]
        assert all(r["wrote"] == r["changed"] == r["dispatched"] for r in effects)
        assert not (effects[1]["wrote"] and not effects[0]["wrote"])
        emit(final=key, reply=reply, effects=[r["decision"] for r in effects])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--index", type=int, choices=[0, 1], required=True)
    parser.add_argument("--numeric", action="store_true")
    run(**vars(parser.parse_args()))
