"""Load the trained LoRA adapter and test routing a new support ticket."""
import argparse
from pathlib import Path
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
from train import MODEL, REVISION, messages

def main():
    p=argparse.ArgumentParser()
    p.add_argument("ticket")
    p.add_argument("--model",default=MODEL)
    p.add_argument("--adapter",default="adapter")
    p.add_argument("--threads",type=int,default=4)
    a=p.parse_args()
    torch.set_num_threads(a.threads)
    revision=None if Path(a.model).exists() else REVISION
    tok=AutoTokenizer.from_pretrained(a.model,revision=revision)
    base=AutoModelForCausalLM.from_pretrained(a.model,revision=revision,dtype=torch.float32)
    model=PeftModel.from_pretrained(base,a.adapter).eval()
    prefix=tok.apply_chat_template(messages(a.ticket),tokenize=True,add_generation_prompt=True)
    ids=torch.tensor([prefix])
    with torch.inference_mode():
        out=model.generate(ids,attention_mask=torch.ones_like(ids),max_new_tokens=8,do_sample=False,pad_token_id=tok.eos_token_id)
    code=tok.decode(out[0,len(prefix):],skip_special_tokens=True).strip()
    print("Completion:",repr(code))
    if code not in {"PAY","LOGIN","BUG"}:
        raise SystemExit("Invalid routing code; send to manual review.")

if __name__=="__main__":main()
