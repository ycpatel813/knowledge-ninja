from pathlib import Path
from datetime import datetime, timezone
import json
import atif
from atif.findings import has_errors

def main():
    root = Path(__file__).parent
    root.joinpath("notes.txt").write_text("Release checklist: tests and review.\n")
    event_path = root / "lab.atif-e.jsonl"
    trace_path = root / "lab.atif.jsonl"
    bad_path = root / "invalid.atif.jsonl"
    event_path.unlink(missing_ok=True)
    seq = 0
    with atif.EventWriter(event_path, auto_seq=True) as writer:
        def emit(**payload):
            nonlocal seq
            seq += 1
            writer.write({
                "type": "event", "trajectory_id": "notepad-lab",
                "event": {"event_id": f"e{seq}", "timestamp": datetime.now(timezone.utc).isoformat(), **payload}
            })
        emit(trajectory={"agent":{"name":"scripted-notepad"}})
        emit(step={"source":"user", "content":[{"text":"Read release notes."}]})
        for filename in ("missing.txt", "notes.txt"):
            call_id = f"read-{filename}"
            emit(step={"source":"agent", "content":[{"text":f"Read {filename}"},{"action_id":call_id}],
                       "actions":[{"action_id":call_id,"name":"read_note","type":"tool","executor":"environment","arguments":{"file":filename}}],"stop_reason":"tools"})
            try:
                result = (root / filename).read_text().strip()
            except FileNotFoundError:
                result = "ERROR: file not found"
            emit(action={"action_id":call_id, "output":[{"text":result}]})
            print(f"{filename}: {result}")
        emit(step={"source":"agent","content":[{"text":"Release checklist found."}],"stop_reason":"completed"})
        emit(trajectory={"status":"completed"})
    assert not has_errors(atif.validate(event_path))
    doc = atif.consolidate(atif.load(event_path))
    atif.dump(atif.hydrate(doc, recompute=False), trace_path)
    findings = atif.validate(trace_path)
    print("SDK", atif.__version__, "valid:", not has_errors(findings))
    assert not has_errors(findings), findings
    read = atif.load_trajectories(trace_path)
    for entry in read.trajectories:
        print("Trajectory:", entry.trajectory_id, entry.trajectory.status, "| steps:", len(entry.steps))
        for step in entry.steps:
            for action in step.actions or []:
                print("Action:", action.action_id, "->", action.output[0].text)
    records = [json.loads(line) for line in trace_path.read_text().splitlines()]
    step_row = next(r for r in records if r["type"] == "step" and r["step"]["step_id"] == 2)
    step_row["step"]["step_id"] = 99
    bad_path.write_text("\n".join(json.dumps(r) for r in records)+"\n")
    findings = atif.validate(bad_path)
    for item in findings:
        if str(item.severity).lower().endswith("error"):
            print("Rejected:", item.rule_id, item.message)
    assert has_errors(findings)
    print("Negative check: PASS")
if __name__ == "__main__":
    main()
