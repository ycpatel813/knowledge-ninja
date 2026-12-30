"""CPU LoRA for synthetic support-ticket routing. No customer data or paid APIs."""
import argparse, json, random, time, re
from pathlib import Path
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import LoraConfig, get_peft_model, TaskType

MODEL="HuggingFaceTB/SmolLM2-135M-Instruct"
REVISION="12fd25f77366fa6b3b4b768ec3050bf629380bac"
ROOT=Path(__file__).resolve().parent
TRAIN={
"PAY":[
"My credit card was charged twice for a single subscription.",
"The invoice includes a charge I did not authorize.",
"Please refund my cancelled order.",
"My payment was declined although I have sufficient funds.",
"There is an unexpected tax on the annual renewal.",
"I need a receipt for last month's transaction.",
"The pricing plan was billed in the wrong currency.",
"Where can I update my payment method?",
"My coupon was not applied at checkout.",
"I still see a fee after downgrading the plan.",
"The bank statement shows three charges for my account.",
"Can you return the amount for the duplicate purchase?",
"The promotional rate disappeared from my invoice.",
"My subscription renewed even after I cancelled.",
"I paid for ten seats but was invoiced for fifteen.",
"Could you send the receipt to our accounting department?",
"The purchase failed but my bank balance was reduced.",
"We have a disputed charge in this billing cycle.",
"The credit note does not match the original amount.",
"My monthly plan has the wrong price on the bill.",
],
"LOGIN":[
"I cannot sign in after changing my password.",
"The verification code never arrived in my inbox.",
"I get locked out after entering the passcode.",
"Please reset the password for my account.",
"The authenticator app was deleted from my phone.",
"I cannot access my account with the registered email.",
"Single sign on keeps returning an authentication error.",
"The password reset link has expired.",
"My recovery email is no longer accessible.",
"Two factor authentication will not accept the backup code.",
"The sign-in page rejects my credentials.",
"I forgot the username tied to this account.",
"I lost the device that receives my security codes.",
"The login link redirects me back to authentication.",
"I want to reset my access PIN.",
"Account authentication asks for a code I cannot receive.",
"I am unable to unlock my profile.",
"The account says my password is incorrect.",
"My reset email takes me to a broken authentication page.",
"I need help recovering access to my account.",
],
"BUG":[
"The dashboard crashes whenever I open the reports tab.",
"Exporting a report causes a blank white screen.",
"The application freezes when I upload an image.",
"Clicking the save button does not update the form.",
"The calendar shows an incorrect date for a saved event.",
"The search results disappear while typing a query.",
"The CSV export produces a corrupt file.",
"Notifications repeat continuously after I close the app.",
"The mobile layout overlaps the navigation buttons.",
"The editor loses text when I switch between tabs.",
"The table sorts numbers as alphabetical strings.",
"An image disappears when I rotate the screen.",
"The API returns a server error for valid input.",
"The chart does not load when a filter is selected.",
"The application hangs when opening an attachment.",
"Pressing back causes the interface to crash.",
"Saved settings are not reflected in the application.",
"Uploading a document breaks the preview panel.",
"The export button becomes permanently disabled.",
"The app displays stale data after refreshing.",
]}
TEST={
"PAY":[
"The company card shows a pending debit for an expired membership.",
"Please explain why this month's statement includes an extra service fee.",
"Checkout reported failure, yet the transaction settled at my bank.",
"Can our finance team get a corrected receipt for the overpayment?",
"I returned the product but the reimbursement has not been credited.",
],
"LOGIN":[
"After switching phones I no longer receive security challenges.",
"My enterprise identity provider accepts me but the service denies entry.",
"I have forgotten the credentials and the recovery message never arrives.",
"I am stuck at account verification and cannot reach my workspace.",
"After several wrong passcodes my user record has been temporarily blocked.",
],
"BUG":[
"The screen goes black when launching the analytics view.",
"A downloaded spreadsheet is unreadable although generation says success.",
"The menu covers the submit control on a narrow screen.",
"Selecting the second filter leaves the application unresponsive.",
"Records vanish from the table after editing an unrelated field.",
]}
SYS="You are a support ticket router. Return one code only: PAY for payment problems, LOGIN for account access problems, BUG for software defects."
def messages(ticket, label=None):
    m=[{"role":"system","content":SYS},{"role":"user","content":ticket}]
    if label is not None: m.append({"role":"assistant","content":label})
    return m

def encode(tok,ticket,label):
    prefix=tok.apply_chat_template(messages(ticket),tokenize=True,add_generation_prompt=True)
    full=tok.apply_chat_template(messages(ticket,label),tokenize=True)
    assert full[:len(prefix)]==prefix
    return {"input_ids":full, "labels":[-100]*len(prefix)+full[len(prefix):]}

def batchify(batch,pad):
    n=max(len(x["input_ids"]) for x in batch)
    return {
        "input_ids":torch.tensor([x["input_ids"]+[pad]*(n-len(x["input_ids"])) for x in batch]),
        "attention_mask":torch.tensor([[1]*len(x["input_ids"])+[0]*(n-len(x["input_ids"])) for x in batch]),
        "labels":torch.tensor([x["labels"]+[-100]*(n-len(x["labels"])) for x in batch])}

@torch.inference_mode()
def evaluate(model,tok,rows):
    model.eval()
    details=[]
    for ticket,label in rows:
        ids=torch.tensor([tok.apply_chat_template(messages(ticket),tokenize=True,add_generation_prompt=True)])
        output=model.generate(ids,attention_mask=torch.ones_like(ids),do_sample=False,max_new_tokens=8,pad_token_id=tok.eos_token_id)
        generated=tok.decode(output[0,len(ids[0]):],skip_special_tokens=True).strip()
        exact=generated==label
        details.append(dict(ticket=ticket,expected=label,generated=generated,exact=exact))
    return {"exact_matches":sum(x["exact"] for x in details),"total":len(details),"results":details}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--model",default=MODEL)
    p.add_argument("--steps",type=int,default=60)
    p.add_argument("--batch-size",type=int,default=2)
    p.add_argument("--threads",type=int,default=4)
    p.add_argument("--out",default="results.json")
    args=p.parse_args()
    torch.set_num_threads(args.threads)
    torch.set_num_interop_threads(1)
    torch.manual_seed(42)
    rng=random.Random(42)
    train=[(text,label) for label,entries in TRAIN.items() for text in entries]
    test=[(text,label) for label,entries in TEST.items() for text in entries]
    assert not {a for a,b in train}&{a for a,b in test}
    revision=REVISION if args.model==MODEL else None
    tok=AutoTokenizer.from_pretrained(args.model,revision=revision)
    model=AutoModelForCausalLM.from_pretrained(args.model,revision=revision,dtype=torch.float32,local_files_only=Path(args.model).exists())
    model.config.use_cache=False
    print("Model:",MODEL,"| CPU | fp32 base | Seed 42",flush=True)
    print(f"Train (synthetic): {len(train)} | Held-out: {len(test)}",flush=True)
    before=evaluate(model,tok,test)
    print(f"Baseline exact: {before['exact_matches']}/{before['total']}",flush=True)
    torch.manual_seed(42)
    cfg=LoraConfig(task_type=TaskType.CAUSAL_LM,r=8,lora_alpha=16,lora_dropout=0.0,target_modules=["q_proj","v_proj"],bias="none")
    model=get_peft_model(model,cfg)
    tr,total=model.get_nb_trainable_parameters()
    print(f"Trainable parameters: {tr:,} / {total:,} ({100*tr/total:.3f}%)",flush=True)
    model.train()
    enc=[encode(tok,t,l) for t,l in train]
    opt=torch.optim.AdamW([v for v in model.parameters() if v.requires_grad],lr=0.003)
    losses=[]
    t0=time.monotonic()
    for step in range(args.steps):
        if step%(len(enc)//args.batch_size)==0:
            order=list(range(len(enc))); rng.shuffle(order)
        i=(step%(len(enc)//args.batch_size))*args.batch_size
        b=batchify([enc[j] for j in order[i:i+args.batch_size]],tok.pad_token_id or tok.eos_token_id)
        opt.zero_grad()
        loss=model(**b).loss
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),1.0)
        opt.step()
        losses.append(float(loss.detach()))
        if step==0 or (step+1)%10==0:
            print(f"step={step+1:03d} train loss={sum(losses[-10:])/len(losses[-10:]):.4f}",flush=True)
    elapsed=time.monotonic()-t0
    after=evaluate(model,tok,test)
    print(f"LoRA exact: {after['exact_matches']}/{after['total']}",flush=True)
    output_path=Path(args.out)
    model.save_pretrained(output_path.parent/"adapter")
    report=dict(model=MODEL,revision=REVISION,device="CPU",dtype="float32",train_count=len(train),test_count=len(test),trainable=tr,total=total,steps=args.steps,batch_size=args.batch_size,seconds=elapsed,losses=losses,before=before,after=after)
    output_path.write_text(json.dumps(report,indent=2))
    (output_path.parent/"dataset.json").write_text(json.dumps({"train":[dict(ticket=t,label=l) for t,l in train],"test":[dict(ticket=t,label=l) for t,l in test]},indent=2))
    print(f"Training seconds: {elapsed:.1f}",flush=True)
    print("Adapter and results saved.",flush=True)

if __name__=="__main__": main()
