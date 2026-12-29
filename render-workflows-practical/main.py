from pathlib import Path
from render import FlowContext, Retry, Workflows

app = Workflows()
def research(topic):
    print("RESEARCH: generated deterministic demo notes", flush=True)
    return {"topic": topic, "fact": "Durable workflows save completed steps"}

def draft(notes):
    marker = Path(".draft-attempt")
    if not marker.exists():
        marker.touch()
        print("DRAFT: intentional transient failure", flush=True)
        raise RuntimeError("temporary demo failure")
    print("DRAFT: retry succeeded", flush=True)
    return {"title": notes["topic"], "draft": notes["fact"]}

def confirm_review(draft_result):
    print("REVIEW: approved demo payload", flush=True)
    return {**draft_result, "approved": True}

@app.flow()
async def editorial_flow(ctx: FlowContext, topic: str):
    notes = await ctx.step("research", research, topic)
    result = await ctx.step("draft", draft, notes,
        retry=Retry(max_retries=1, wait_duration_ms=500))
    await ctx.sleep("5s")
    return await ctx.step("review", confirm_review, result)

@app.flow()
async def signal_flow(ctx: FlowContext, topic: str):
    notes = await ctx.step("research", research, topic)
    decision = await ctx.wait_for_signal("draft-approved")
    return {"notes": notes, "decision": decision}

if __name__ == "__main__":
    app.start()
