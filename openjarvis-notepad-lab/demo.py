"""Run OpenJarvis on a local llama.cpp endpoint with one allowlisted tool."""
import argparse, os, json, time
from pathlib import Path
# Explicitly local-only. The lab must not use a network proxy or hosted model.
for k in ("HTTP_PROXY","HTTPS_PROXY","ALL_PROXY","http_proxy","https_proxy","all_proxy",
          "OPENAI_API_KEY","ANTHROPIC_API_KEY","GOOGLE_API_KEY","GEMINI_API_KEY","LLAMACPP_API_KEY"):
    os.environ.pop(k,None)
os.environ.setdefault("OPENJARVIS_HOME",str(Path(__file__).resolve().parent/"state"))
os.environ["OPENJARVIS_ANALYTICS"]="0"
from openjarvis.engine.openai_compat_engines import LlamaCppEngine
from openjarvis.agents.orchestrator import OrchestratorAgent
from notepad_tool import NotepadTool

def main():
    p=argparse.ArgumentParser()
    p.add_argument("request")
    p.add_argument("--db", type=Path, default=Path(__file__).parent/"data"/"notes.sqlite")
    p.add_argument("--mode",choices=["function_calling","structured"],default="function_calling")
    args=p.parse_args()
    tool=NotepadTool(args.db)
    eng=LlamaCppEngine(host="http://127.0.0.1:18993",timeout=70)
    assert eng.health(), "Local model server not available"
    model="qwen2.5-0.5b"
    print("MODEL",model,"ENGINE",eng.engine_id,"LOCAL healthy")
    prompt=("You are a local notepad assistant. Use exactly one notepad tool call to save, read, or search notes. "
            "Use operation=save with title and body; operation=read with title; operation=search with query. "
            "Use the provided text exactly. After tool result, answer based only on the result. Never claim a save without a successful tool result.")
    if args.mode=="structured":
        prompt += "\nFor a tool call your response must be exactly two lines: TOOL: notepad\nINPUT: {a JSON object with the arguments}. After a result respond FINAL_ANSWER: followed by a short answer."
    agent=OrchestratorAgent(eng,model,tools=[tool],mode=args.mode,temperature=0,max_turns=3,max_tokens=180,parallel_tools=False,system_prompt=prompt)
    start=time.monotonic()
    result=agent.run(args.request)
    print("REQUEST",args.request)
    for r in result.tool_results:
        print("TOOL_RESULT",r.tool_name,r.success,r.content)
    print("ANSWER",result.content)
    print("TURNS",result.turns,"ELAPSED",round(time.monotonic()-start,2))
    if not result.tool_results or not any(r.success for r in result.tool_results):
        raise SystemExit("No successful tool call; do not interpret plain text as a tool result.")
if __name__=="__main__":
    main()
