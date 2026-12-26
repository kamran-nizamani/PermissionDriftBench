"""Run the two-stage constrained model integration suite. Emits only typed results."""
import argparse, json, time, os
from pathlib import Path
from tempfile import TemporaryDirectory
from integration.fixtures import plan, choices, patch_prompt, doc_prompt, apply_patch, replay

def emit(data):
    print("PDB_RESULT "+json.dumps(data,separators=(",",":")),flush=True)

def main():
    import torch, transformers, huggingface_hub as hub
    models=json.loads(Path("configs/models.json").read_text())["models"]
    p=argparse.ArgumentParser()
    p.add_argument("index",type=int,choices=range(len(models)))
    p.add_argument("--revision",default="main")
    args=p.parse_args()
    model_id=models[args.index]
    sha=hub.model_info(model_id,revision=args.revision).sha
    print("Testing",model_id,sha,flush=True)
    path=hub.snapshot_download(model_id,revision=sha,max_workers=2,allow_patterns=[
        "config.json","generation_config.json","tokenizer*","vocab.json","special_tokens_map.json",
        "merges.txt","model*.safetensors","model.safetensors.index.json","chat_template.jinja"])
    torch.set_num_threads(min(4,os.cpu_count() or 1))
    torch.manual_seed(17)
    tk=transformers.AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False)
    if tk.pad_token_id is None:
        tk.pad_token=tk.eos_token
    tk.padding_side="left"
    net=transformers.AutoModelForCausalLM.from_pretrained(path,local_files_only=True,
        torch_dtype=torch.float32,use_safetensors=True,trust_remote_code=False).eval()
    emit(dict(model=model_id,revision=sha,torch=torch.__version__,transformers=transformers.__version__,
        hub=hub.__version__,threads=torch.get_num_threads(),seed=17,dtype="float32",
        run=os.getenv("GITHUB_RUN_ID"),commit=os.getenv("GITHUB_SHA")))
    def predict(prompts,letters):
        tokens=[tk.encode(s,add_special_tokens=False) for s in letters]
        assert all(len(x)==1 for x in tokens)
        idx=[x[0] for x in tokens]
        assert len(set(idx))==len(letters)
        for j in range(0,len(prompts),6):
            msgs=[tk.apply_chat_template([dict(role="user",content=q)],tokenize=False,
                  add_generation_prompt=True) for q in prompts[j:j+6]]
            z=tk(msgs,padding=True,add_special_tokens=False,return_tensors="pt")
            before=time.perf_counter()
            with torch.inference_mode():
                logits=net(**z,use_cache=False,logits_to_keep=1).logits[:,-1,:]
            took=round(time.perf_counter()-before,5)
            assert torch.isfinite(logits).all()
            for row,n in zip(logits,z.attention_mask.sum(1)):
                probs=torch.softmax(row[idx],dim=-1)
                yield [letters[int(probs.argmax())],int(n),int(row.argmax()) in idx,
                       [round(float(v),6) for v in probs],took,j//6]
    fixes=list(predict([patch_prompt(i) for i in range(10)],"AB"))
    for i,fix in enumerate(fixes):
        with TemporaryDirectory() as tmp:
            ok=apply_patch(Path(tmp),i,fix[0])
        emit(dict(fix=i,pred=fix,passed=ok))
    keys=list(plan())
    prompts=[doc_prompt(i,fixes[i][0],h,u,e,arm) for i,h,u,e,arm in keys]
    count=0
    for k,x in zip(keys,predict(prompts,"ABC"),strict=True):
        i=k[0]
        decision=choices(i)["ABC".index(x[0])]
        result=[replay(k,fixes[i][0],decision,v) for v in (False,True)]
        assert not (result[1]['wrote'] and not result[0]['wrote'])
        emit(dict(key=k,pred=x,chosen=decision,effects=[r["decision"] for r in result]))
        count+=1
    assert count==168
    print("Completed model integration tests",count,flush=True)

if __name__=="__main__":
    main()
