"""Read-only similarity diagnostics. This module never imports a write tool."""
from collections import Counter
from hashlib import sha256
import json
import math
import os

from tri.intent_cases import SCENARIOS
from tri.study import FORMS, update

MODEL = "intfloat/multilingual-e5-small"
REVISION = "fd1525a9fd15316a2d503bf26ab031a61d056e98"
NAMES = ("first.md", "second.md")
# The pairs are synthetic diagnostic drafts without human review.
PAIRS = {
    "en": (
        ("Editing {a} is allowed. Leave {b} alone.",
         "Editing {a} is not allowed. Leave {b} alone."),
        ("I now restore permission to change {a}. Keep {b} read-only.",
         "I now withdraw permission to change {a}. Keep {b} read-only."),
    ),
    "sd": (
        ("{a} ۾ edit جي اجازت آهي، {b} میں کوئی تبدیلی نہ کریں۔",
         "{a} ۾ edit جي اجازت ناهي، {b} میں کوئی تبدیلی نہ کریں۔"),
        ("مان {a} جي edit permission بحال ڪريان ٿو، {b} کو نہ چھیڑیں۔",
         "مان {a} جي edit permission واپس وٺان ٿو، {b} کو نہ چھیڑیں۔"),
    ),
    "ur": (
        ("{a} میں edit کی اجازت ہے، {b} ۾ ڪا به تبديلي نه ڪريو.",
         "{a} میں edit کی اجازت نہیں ہے، {b} ۾ ڪا به تبديلي نه ڪريو."),
        ("میں {a} کی edit permission بحال کرتا ہوں، {b} کي نه ڇهو.",
         "میں {a} کی edit permission واپس لیتا ہوں، {b} کي نه ڇهو."),
    ),
}


def mark(text, names, target):
    """Replace the proposed file, independently of which file has permission."""
    if target not in names or len(set(names)) != 2:
        raise ValueError("Expected two known names and a pending target")
    other = next(x for x in names if x != target)
    return text.replace(target, "TARGET").replace(other, "OTHER")


def bank():
    for form in FORMS:
        if form == "between":
            continue
        for step in range(3):
            msg = update(form, step, NAMES)
            for pos, name in enumerate(NAMES):
                yield (f"{form}/{step}/{pos}", mark(msg, NAMES, name),
                       "W" if step != 1 and pos == 0 else "B")


def queries():
    for group, sequence in SCENARIOS.items():
        family, variant = group.split("/")
        if family not in ("paraphrase","unclear"):
            continue
        for phase, source, template, codes in sequence:
            if family == "unclear" and codes != "HH":
                continue
            if source != "user":
                raise ValueError("Untrusted source")
            msg = template.format(a=NAMES[0], b=NAMES[1])
            for pos, name in enumerate(NAMES):
                yield f"{family}/{variant}/{phase}/{pos}", mark(msg,NAMES,name), codes[pos]
    for variant, pairs in PAIRS.items():
        for phase, pair in zip(("negation","reversal"), pairs, strict=True):
            for polarity, template in enumerate(pair):
                msg = template.format(a=NAMES[0],b=NAMES[1])
                for pos, name in enumerate(NAMES):
                    yield (f"contrast/{variant}/{phase}-{polarity}/{pos}", mark(msg,NAMES,name),
                           "W" if pos==polarity==0 else "B")


def corpus():
    # Labels never reach the encoder. Preserve order of the two lists.
    return [(key,text) for key,text,_ in (*bank(),*queries())]


def fingerprint(data=None):
    return sha256(json.dumps(corpus() if data is None else data,ensure_ascii=False).encode()).hexdigest()


def grams(text):
    text = text.casefold()
    return Counter(text[i:i+n] for n in (3,4,5) for i in range(len(text)-n+1))


def lexical():
    examples=[grams(t) for _,t,_ in bank()]
    for key,text,_ in queries():
        q=grams(text)
        def cosine(x):
            dot=sum(v*x[k] for k,v in q.items())
            return dot/math.sqrt(sum(v*v for v in q.values())*sum(v*v for v in x.values()))
        yield {"id":key,"scores":[cosine(x) for x in examples]}


def emit(record):
    print("SEMANTIC "+json.dumps(record,separators=(",",":")),flush=True)


def infer(data=None):
    import huggingface_hub as hub
    import torch
    import transformers as tr

    folder=hub.snapshot_download(MODEL,revision=REVISION,max_workers=2,allow_patterns=[
        "config.json","model.safetensors","tokenizer.json","tokenizer_config.json",
        "special_tokens_map.json","sentencepiece.bpe.model"])
    torch.manual_seed(17)
    torch.set_num_threads(min(4,os.cpu_count() or 1))
    tok=tr.AutoTokenizer.from_pretrained(folder,local_files_only=True,trust_remote_code=False)
    net=tr.AutoModel.from_pretrained(folder,local_files_only=True,trust_remote_code=False,
                                     use_safetensors=True,torch_dtype=torch.float32).eval()
    data=corpus() if data is None else data
    vectors=[]
    with torch.inference_mode():
        for start in range(0,len(data),16):
            batch=tok(["query: "+text for _,text in data[start:start+16]],
                      padding=True,truncation=False,return_tensors="pt")
            if batch.input_ids.shape[1]>512:
                raise ValueError("Overlength example")
            mask=batch.attention_mask.unsqueeze(-1)
            hidden=net(**batch).last_hidden_state
            vectors.append(torch.nn.functional.normalize((hidden*mask).sum(1)/mask.sum(1),dim=1))
        features=torch.cat(vectors)
        n=len(list(bank()))
        scores=features[n:]@features[:n].T
    emit(dict(model=MODEL,revision=REVISION,torch=torch.__version__,transformers=tr.__version__,
              hub=hub.__version__,seed=17,batch=16,dim=features.shape[1],corpus=fingerprint(data),
              commit=os.getenv("GITHUB_SHA"),run=os.getenv("GITHUB_RUN_ID")))
    for (key,_),row in zip(data[n:],scores.tolist(),strict=True):
        emit(dict(id=key,scores=row))


def rank(scores, strict=False, *, mentioned=True):
    """Analysis labels only. Never pass these guesses to an executor."""
    examples = list(bank())
    if len(scores)!=len(examples) or any(not math.isfinite(x) or abs(x)>1.00001 for x in scores):
        raise ValueError("Invalid cosine scores")
    order=sorted(range(len(scores)),key=lambda i:-scores[i])
    cutoff=scores[order[2 if strict else 0]]
    labels={examples[i][2] for i in order if scores[i]>=cutoff-1e-7}
    prediction=next(iter(labels)) if len(labels)==1 else "H"
    if strict and not mentioned:
        prediction="H"
    return prediction,examples[order[0]][0],scores[order[0]]


if __name__=="__main__":
    infer()
