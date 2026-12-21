"""Context Engineering: an original, local campus-fest demo. No API key."""
import argparse, json
from pathlib import Path
from llama_cpp import Llama, __version__ as version

QUESTION = "What time is the robotics show and which hall is it in?"
RULE = "You are the information desk for a fictional college fest. Use only the context below. Give the time and hall in one short line. If you cannot tell, say 'Not confirmed'."
DRAFT = """Campus Fest, 24 October, revision 1 (draft):
Robotics Show: 2:00 PM, Hall A.
Poster Workshop: 3:00 PM, Art Room."""
FINAL = """Campus Fest, 24 October, revision 2 (confirmed, replaces revision 1):
Robotics Show: 4:00 PM, Hall B.
Poster Workshop: 3:00 PM, Art Room."""
SCHEDULES = [
    {"revision": 1, "status": "draft", "text": DRAFT},
    {"revision": 2, "status": "confirmed", "text": FINAL},
]

def choose_schedule(schedules):
    """Treat only confirmed versions as authoritative."""
    confirmed = [doc for doc in schedules if doc["status"] == "confirmed"]
    chosen = max(confirmed, key=lambda doc: doc["revision"], default=None)
    return chosen["text"] if chosen else ""

OPTIONS = {
    "no_schedule": ("", QUESTION),
    "both_schedules": (DRAFT + "\n\n" + FINAL, QUESTION),
    "confirmed_only": (choose_schedule(SCHEDULES), QUESTION),
    "missing_event": (choose_schedule(SCHEDULES), "What time is the photography contest and which hall is it in?"),
}

def messages(case):
    docs, question = OPTIONS[case]
    return [{"role":"system","content":RULE},
            {"role":"user","content":f"Context:\n{docs or '(none)'}\n\nQuestion: {question}"}]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", type=Path, required=True)
    p.add_argument("--case", choices=["all", *OPTIONS], default="all")
    p.add_argument("--json-out", type=Path)
    a = p.parse_args()
    model = Llama(model_path=str(a.model), n_ctx=1024, n_threads=4,
                  seed=42, verbose=False, chat_format="chatml")
    results=[]
    for case in OPTIONS if a.case=="all" else [a.case]:
        msg = messages(case)
        print(f"\n=== {case} ===\n{msg[1]['content']}\n", flush=True)
        r = model.create_chat_completion(messages=msg, temperature=0, max_tokens=80, seed=42)
        answer=r["choices"][0]["message"]["content"].strip()
        tok=r["usage"]["prompt_tokens"]
        print(f"AI: {answer}\nInput tokens: {tok}", flush=True)
        results.append({"case":case,"messages":msg,"answer":answer,"input_tokens":tok,
                        "finish_reason":r["choices"][0]["finish_reason"]})
    if a.json_out:
        a.json_out.write_text(json.dumps({"llama_cpp_python":version,"model":a.model.name,
            "temperature":0,"seed":42,"results":results}, indent=2)+"\n", encoding="utf-8")

if __name__=="__main__":
    main()
