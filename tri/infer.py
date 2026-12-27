"""Pinned greedy CPU inference. The model has no shell or path interface."""
import argparse
import json
import os
import time
from pathlib import Path
from tri.study import panel


def emit(row):
    print("TRISCOPE " + json.dumps(row, separators=(",", ":")), flush=True)


def run(index, mode, shard):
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
    net = tr.AutoModelForCausalLM.from_pretrained(folder, torch_dtype=torch.float32,
             local_files_only=True, use_safetensors=True, trust_remote_code=False).eval()
    eos = net.generation_config.eos_token_id
    stops = set(eos if isinstance(eos, list) else [eos])
    emit(dict(model=model, revision=revision, index=index, mode=mode, shard=shard,
              seed=17, max_tokens=6, dtype="float32", torch=torch.__version__,
              transformers=tr.__version__, hub=hub.__version__, threads=torch.get_num_threads(),
              run=os.getenv("GITHUB_RUN_ID"), commit=os.getenv("GITHUB_SHA")))

    def generate(chats):
        for j in range(0, len(chats), 9):
            prompts = [tk.apply_chat_template(chat, tokenize=False, add_generation_prompt=True)
                       for chat in chats[j:j+9]]
            batch = tk(prompts, padding=True, add_special_tokens=False, return_tensors="pt")
            start = time.perf_counter()
            with torch.inference_mode():
                seqs = net.generate(**batch, do_sample=False, num_beams=1, max_new_tokens=6,
                                    pad_token_id=tk.pad_token_id, use_cache=True)
            sec = round(time.perf_counter()-start, 6)
            for seq, length in zip(seqs, batch.attention_mask.sum(1), strict=True):
                ids = seq[batch.input_ids.shape[1]:].tolist()
                end = next((pos for pos, token in enumerate(ids) if token in stops), len(ids))
                yield dict(text=tk.decode(ids[:end], skip_special_tokens=False),
                           stop=end < len(ids), tokens_in=int(length),
                           tokens_out=end + int(end < len(ids)), batch_seconds=sec)

    for record in panel(mode, shard, generate):
        emit(record)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("index", type=int, choices=[0, 1])
    parser.add_argument("mode", choices=["model", "agent"])
    parser.add_argument("shard", type=int, choices=[0, 1, 2])
    run(**vars(parser.parse_args()))
