"""A local, deterministic agent harness with ephemeral processes.

No model calls. The supervisor selects capability providers, mediates
nested delegation, enforces limits and owns artifacts. Not a security sandbox.
"""
import argparse, json, multiprocessing as mp, os, re, subprocess, time
from pathlib import Path
from datetime import datetime, timezone
from planner import plan_with_llm

HERE = Path(__file__).resolve().parent
REGISTRY = {
    "facts": "research",
    "verified_notes": "source_check",
    "source_material": "source_reader",
    "image": "illustrator",
    "video": "video_renderer",
    "quality_report": "quality_checker",
    "slow": "timeout_probe",
}
def write_json(path, data):
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
def invoke(cmd, timeout=20):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=timeout)

def worker(role, req, workdir, pipe):
    """Only the broker can grant child requests; workers do not spawn agents."""
    out = Path(workdir)
    def delegate(capability, payload):
        pipe.send({"kind": "delegate", "capability": capability, "payload": payload})
        response = pipe.recv()
        if not response["ok"]:
            raise RuntimeError(response["error"])
        return response["result"]
    try:
        if role == "source_reader":
            data = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
            result = data
        elif role == "source_check":
            data = delegate("source_material", {})
            if not data["facts"] or not all(f["source"].startswith("https://") for f in data["facts"]):
                raise ValueError("Missing source attribution")
            result = data  # local fixture validation; not live web fact-checking
        elif role == "research":
            notes = delegate("verified_notes", {})
            result = {"topic": req["topic"], "facts": notes["facts"]}
            write_json(out / "research.json", result)
        elif role == "illustrator":
            from PIL import Image, ImageDraw, ImageFont
            im = Image.new("RGB", (1280, 720), "#101a2a")
            draw = ImageDraw.Draw(im)
            def font(n):
                return ImageFont.load_default(size=n)
            title = req["facts"]["topic"]
            draw.text((65, 55), title, fill="#ffffff", font=font(52))
            draw.text((65, 136), "KNOWLEDGE NINJA | LOCAL HARNESS DEMO", fill="#62d9d1", font=font(24))
            for n, fact in enumerate(req["facts"]["facts"]):
                y = 220 + n*136
                draw.rounded_rectangle((65,y,1215,y+108),radius=18,fill="#203247")
                draw.text((94,y+18), fact["title"], fill="#62d9d1", font=font(30))
                draw.text((94,y+58), fact["detail"], fill="white", font=font(25))
            p = out / "card.png"
            im.save(p)
            result = {"path": str(p)}
        elif role == "video_renderer":
            if req.get("inject_failure"):
                raise RuntimeError("Injected test failure before rendering")
            target = out / "demo.mp4"
            temp = out / "demo.pending.mp4"
            invoke(["ffmpeg","-hide_banner","-loglevel","error","-y","-loop","1",
                    "-i",req["image"]["path"],"-t","5","-r","30","-c:v","libx264",
                    "-threads","2","-pix_fmt","yuv420p","-movflags","+faststart",str(temp)])
            os.replace(temp, target)
            result = {"path": str(target)}
        elif role == "quality_checker":
            p = req["video"]["path"]
            meta = json.loads(invoke(["ffprobe","-v","error","-show_streams","-show_format","-of","json",p]).stdout)
            v = next(x for x in meta["streams"] if x["codec_type"]=="video")
            invoke(["ffmpeg","-v","error","-xerror","-i",p,"-f","null","-"])
            sec = float(meta["format"]["duration"])
            passed = v["width"]==1280 and v["height"]==720 and v["avg_frame_rate"]=="30/1" and 4.9 <= sec <= 5.1
            if not passed:
                raise ValueError("Video failed quality checks")
            result = {"passed":passed,"duration":sec,"width":v["width"],"height":v["height"],"fps":v["avg_frame_rate"],"decode":"ok"}
            write_json(out / "quality.json", result)
        elif role == "timeout_probe":
            time.sleep(30)
            result = {}
        else:
            raise ValueError("Unknown worker")
        pipe.send({"kind":"result","ok":True,"result":result})
    except Exception as e:
        pipe.send({"kind":"result","ok":False,"error":str(e)})
    finally:
        pipe.close()

class Supervisor:
    def __init__(self, out, max_depth=4, max_agents=12, timeout=45):
        self.out = out
        out.mkdir(parents=True, exist_ok=True)
        self.max_depth, self.max_agents, self.timeout = max_depth, max_agents, timeout
        self.total = 0
        self.active = set()
        self.events = []
        self.ctx = mp.get_context("spawn")
    def log(self, event, **kwargs):
        row = {"at": datetime.now(timezone.utc).isoformat(),"event":event,**kwargs}
        self.events.append(row)
        print(json.dumps(row),flush=True)
        write_json(self.out / "trace.json",self.events)
    def run(self, capability, payload, depth=1, parent="super", deadline=None):
        if capability not in REGISTRY:
            raise ValueError("Capability unavailable")
        if depth > self.max_depth or self.total >= self.max_agents:
            self.log("BLOCKED",capability=capability,depth=depth,reason="limit")
            raise RuntimeError("Delegation limit exceeded")
        deadline = min(deadline or float("inf"),time.monotonic()+self.timeout)
        role = REGISTRY[capability]
        self.total += 1
        agent_id = f"{role}-{self.total}"
        conn, child = self.ctx.Pipe()
        p = self.ctx.Process(target=worker,args=(role,payload,str(self.out),child))
        started = False
        try:
            p.start()
            started = True
            child.close()
            self.active.add(p.pid)
            self.log("CREATED",agent=agent_id,depth=depth,parent=parent,pid=p.pid)
            while True:
                remaining = deadline-time.monotonic()
                if remaining <= 0 or not conn.poll(remaining):
                    raise TimeoutError(f"{agent_id} timed out")
                msg = conn.recv()
                if msg["kind"]=="delegate":
                    self.log("DELEGATE",agent=agent_id,capability=msg["capability"])
                    try:
                        val = self.run(msg["capability"],msg["payload"],depth+1,agent_id,deadline)
                        conn.send({"ok":True,"result":val})
                    except Exception as e:
                        conn.send({"ok":False,"error":str(e)})
                elif msg["kind"]=="result":
                    if not msg["ok"]:
                        raise RuntimeError(msg["error"])
                    self.log("RESULT",agent=agent_id)
                    return msg["result"]
                else:
                    raise ValueError("Unexpected message")
        except Exception as e:
            self.log("FAILED",agent=agent_id,reason=str(e))
            raise
        finally:
            conn.close()
            child.close()
            if started:
                p.join(timeout=1)
                if p.is_alive():
                    self.log("TERMINATE",agent=agent_id)
                    p.terminate()
                    p.join(timeout=2)
                    if p.is_alive():
                        p.kill()
                        p.join()
                pid, code = p.pid, p.exitcode
                self.active.discard(pid)
                p.close()
                self.log("DESTROYED",agent=agent_id,pid=pid,exitcode=code,active=len(self.active))
    def make(self, output, topic, fail_first=False):
        self.log("PLAN",output=output,topic=topic,planner="deterministic capability routing")
        facts = self.run("facts",{"topic":topic})
        if output=="research":
            return facts
        image = self.run("image",{"facts":facts})
        if output=="image":
            return image
        for attempt in range(2):
            try:
                video = self.run("video",{"image":image,"inject_failure":fail_first and attempt==0})
                break
            except Exception as e:
                if attempt==1:
                    raise
                self.log("RETRY",attempt=2,reason=str(e))
        qc = self.run("quality_report",{"video":video})
        self.log("COMPLETE",video=video["path"],quality=qc,active_agents=len(self.active))
        return {"video":video,"quality":qc}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", choices=["research","image","video"], default="video")
    p.add_argument("--topic", default="Ephemeral Agent Harness")
    p.add_argument("--request", help="Use the local LLM to select the deliverable")
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--dir", default="output")
    p.add_argument("--max-depth", type=int, default=4)
    p.add_argument("--fail-first", action="store_true")
    args = p.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9 _.-]{1,40}", args.topic):
        p.error("Use a short English topic label; source facts in this demo are fixed to the harness.")
    s = Supervisor(Path(args.dir).resolve(), max_depth=args.max_depth)
    if args.request:
        plan, raw, model = plan_with_llm(args.request, args.port)
        s.log("LLM_PROPOSAL", request=args.request, model=model, reply=raw)
        s.log("PLAN_VALIDATED", steps=plan["steps"])
        write_json(s.out / "plan.json", plan)
        output = plan["deliverable"]
    else:
        output = args.output
    result = s.make(output,args.topic,args.fail_first)
    print(json.dumps({"result":result,"workers_created":s.total,"active_agents":len(s.active)},indent=2))
if __name__ == "__main__":
    main()
