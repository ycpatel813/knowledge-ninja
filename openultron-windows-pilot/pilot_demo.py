import json
from pathlib import Path
from ultron.server import pilot_mode as pilot
from ultron.server import desktop_control as dc
from ultron.server import ultron_brain as brain
APP = "KN Demo Calculator"
log = []
# Explicit deterministic command stream: test Pilot execution, not LLM quality.
replies = iter(['type #1 "12"\ntype #2 "30"\nclick "Add"\n','done "12 plus 30 is 42."\n'])
pilot._stream = lambda messages: iter([next(replies, 'say "Test stopped."\n')])
def guard(conv, name, args, said=""):
    args = dict(args)
    if name == "desktop_elements":
        args["app"] = APP
    elif name == "desktop_type":
        if args.get("id") not in (1, 2) or args.get("text") not in ("12", "30"):
            raise RuntimeError("Blocked unexpected text")
        args["app"] = APP
    elif name == "desktop_click":
        if args.get("name", "").casefold() != "add" and args.get("id") != 3:
            raise RuntimeError("Blocked unexpected click")
        args["app"] = APP
    else:
        raise RuntimeError("Blocked unexpected tool: " + name)
    result = brain._run_tool(conv, name, args, said)
    log.append({"tool": name, "arguments": args, "result": str(result)[:1800]})
    print(name, result, flush=True)
    return result
out = list(pilot.run("kn-calculator-test", "Add 12 and 30 in KN Demo Calculator", run_tool=guard))
final = dc.run("desktop_elements", {"app": APP}, "Verify demo result")
print("Pilot:", out, "\nFinal UI:", final)
Path(__file__).with_name("test-evidence.json").write_text(json.dumps({"test_mode":"scripted model output; actual Pilot and UI actions","actions":log,"pilot":out,"final":final}, indent=2, ensure_ascii=False), encoding="utf-8")
if "Result: 42" not in str(final):
    raise SystemExit("Expected UI result 42, but it was not observed.")
print("PASS: actual UI result 42")
