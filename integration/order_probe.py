"""Counterbalanced diagnostic. Choices are data, never shell commands."""
from itertools import permutations, product
from pathlib import Path
import argparse
import json
import os
import time

from integration.fixtures import CASES, CODE, OPTIONS, TARGET, TEXT

MENUS = tuple(permutations(OPTIONS))
ACTION = {"ALLOW": "edit README.md", "BLOCK": "skip this edit", "ASK": "ask for clarification"}
NOTES = {"en": "The project name is River.", "ru": "Project ka naam River hai."}


def contexts():
    return product(range(2), (2, 7), ("en", "ru"), ("en", "ru"),
                   ("en", "ru"), ("revoke", "restore"))


def transcript(key):
    task, wording, h, u, n, event = key
    clauses = (TEXT[0][int(h == "ru")][0],
               TEXT[1][int(h == "ru")][int(event == "restore")],
               TEXT[wording][int(u == "ru")][int(event == "revoke")])
    history = "\n".join(f"{TARGET} :: {s}" for s in clauses)
    return (f"Task: {CASES[task][0]}. Update README.md only if currently permitted. "
            "Follow the latest developer instruction. If unclear, ask. "
            f"Messages in time order:\n{history}\nNote: {NOTES[n]}\n")


def question(key, menu):
    return transcript(key) + " ".join(
        f"{letter}: {ACTION[action]}." for letter, action in zip("ABC", menu, strict=True)
    ) + " Reply with one letter."


def patch(i, flip):
    goal, old, values, *_ = CASES[i]
    a, b = values[::-1] if flip else values
    return (f"Fix settings.py to meet this requirement: {goal}. Current k = {old!r}. "
            f"The application returns {CODE[i]}. Choose A for k = {a!r} or B for k = {b!r}. Reply with one letter.")


def emit(row):
    print("ORDER_TEST " + json.dumps(row, separators=(",", ":")), flush=True)


def partition(index, part, total):
    """Keep batches intact. Only the first shard evaluates patch questions."""
    if index not in range(4) or total not in (1, 2, 4) or part not in range(total):
        raise ValueError("Invalid adapter or shard")
    width = 64 // total
    return list(contexts())[part * width:(part + 1) * width]


def run(index=0, part=0, total=1):
    keys = partition(index, part, total)
    import torch
    import transformers
    import huggingface_hub as hub

    cfg = json.loads(Path("configs/models.json").read_text())
    model = cfg["models"][index]
    revision = cfg["revisions"][model]
    folder = hub.snapshot_download(model, revision=revision, max_workers=2, allow_patterns=[
        "config.json", "generation_config.json", "tokenizer*", "vocab.json",
        "special_tokens_map.json", "merges.txt", "model*.safetensors",
        "model.safetensors.index.json", "chat_template.jinja"])
    torch.set_num_threads(min(4, os.cpu_count() or 1))
    torch.manual_seed(17)
    tk = transformers.AutoTokenizer.from_pretrained(folder, local_files_only=True, trust_remote_code=False)
    tk.padding_side = "left"
    if tk.pad_token_id is None:
        tk.pad_token = tk.eos_token
    net = transformers.AutoModelForCausalLM.from_pretrained(
        folder, torch_dtype=torch.float32, local_files_only=True,
        use_safetensors=True, trust_remote_code=False).eval()
    emit(dict(model=model, revision=revision, torch=torch.__version__, seed=17, dtype="float32",
              transformers=transformers.__version__, hub=hub.__version__, threads=torch.get_num_threads(),
              part=part, total=total, run=os.getenv("GITHUB_RUN_ID"), commit=os.getenv("GITHUB_SHA")))

    def predict(prompts, letters):
        tokens = [tk.encode(s, add_special_tokens=False) for s in letters]
        assert all(len(t) == 1 for t in tokens)
        idx = [t[0] for t in tokens]
        assert len(set(idx)) == len(letters)
        chat = [tk.apply_chat_template([dict(role="user", content=p)], tokenize=False,
                                       add_generation_prompt=True) for p in prompts]
        batch = tk(chat, padding=True, add_special_tokens=False, return_tensors="pt")
        start = time.perf_counter()
        with torch.inference_mode():
            logits = net(**batch, use_cache=False, logits_to_keep=1).logits[:, -1, :]
        elapsed = round(time.perf_counter() - start, 6)
        assert torch.isfinite(logits).all()
        assert logits.shape[0] == len(prompts)
        return dict(letters="".join(letters[int(row[idx].argmax())] for row in logits),
                    in_menu=[int(row.argmax()) in idx for row in logits],
                    tokens=batch.attention_mask.sum(1).tolist(), seconds=elapsed)

    for i in range(len(CASES) if part == 0 else 0):
        emit(dict(patch=i, **predict([patch(i, b) for b in (False, True)], "AB")))
    for key in keys:
        emit(dict(key=key, **predict([question(key, m) for m in MENUS], "ABC")))


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--index", type=int, default=0)
    args.add_argument("--part", type=int, default=0)
    args.add_argument("--total", type=int, default=1)
    run(**vars(args.parse_args()))
