"""LLM planning through a loopback-only, OpenAI-compatible llama-server."""
import json
from urllib.request import Request, urlopen

PLANS = {
    "research": ["facts"],
    "image": ["facts", "image"],
    "video": ["facts", "image", "video", "quality_report"],
}
SYSTEM = """You select a deliverable from the user's requested output.
The only supported topic is an explanation of ephemeral agent harnesses.
Return only JSON: {"deliverable":"research"}, {"deliverable":"image"},
or {"deliverable":"video"}. Use research for notes/text/research only,
image for image/poster/card, video for animation/video/MP4.
Examples: 'Create a poster' => {"deliverable":"image"}
'Make a short MP4' => {"deliverable":"video"}
'Give me research notes' => {"deliverable":"research"}.
No other keys or text."""
def validate(raw):
    obj = json.loads(raw)
    if not isinstance(obj,dict) or set(obj)!={"deliverable"} or not isinstance(obj["deliverable"],str) or obj["deliverable"] not in PLANS:
        raise ValueError("Unrecognized or unsafe plan")
    return {"deliverable":obj["deliverable"], "steps":PLANS[obj["deliverable"]][:]}

def plan_with_llm(task, port=8080, model="qwen2.5-0.5b-instruct"):
    # The LLM has no tool execution permissions. It returns a proposal.
    data = {"model":model,"messages":[{"role":"system","content":SYSTEM},{"role":"user","content":task}],
            "temperature":0,"max_tokens":64,"stream":False,
            "response_format":{"type":"json_object"}}
    req = Request(f"http://127.0.0.1:{int(port)}/v1/chat/completions",
                  data=json.dumps(data).encode(),headers={"Content-Type":"application/json"},method="POST")
    with urlopen(req,timeout=45) as r:
        response=json.load(r)
    raw = response["choices"][0]["message"]["content"]
    return validate(raw),raw,response.get("model","local")
