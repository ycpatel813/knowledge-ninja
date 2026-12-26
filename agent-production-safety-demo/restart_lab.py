"""Verify persistence and recovery after a deliberately broken local candidate."""
import hashlib,json,os,secrets,socket,subprocess,sys,tempfile,time
from pathlib import Path
import httpx
ROOT=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as temp:
    d=Path(temp);tok=secrets.token_urlsafe(32);rev=secrets.token_urlsafe(32)
    f=d/"identities.json";f.write_text(json.dumps([{"actor":"alice","tenant":"north","role":"requester","sha256":hashlib.sha256(tok.encode()).hexdigest()},{"actor":"reviewer","tenant":"north","role":"reviewer","sha256":hashlib.sha256(rev.encode()).hexdigest()}]))
    with socket.socket() as s:s.bind(("127.0.0.1",0));port=s.getsockname()[1]
    env=dict(os.environ,AGENT_DB=str(d/"state.db"),AGENT_IDENTITIES_FILE=str(f),AGENT_PROVIDER="fixture")
    command=[sys.executable,"-m","uvicorn","app:app","--host","127.0.0.1","--port",str(port),"--no-access-log"]
    def start(config):
        p=subprocess.Popen(command,cwd=ROOT,env=config,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for _ in range(100):
            if p.poll() is not None:return p,False
            try:
                if httpx.get(f"http://127.0.0.1:{port}/readyz",timeout=.2,trust_env=False).status_code==200:return p,True
            except httpx.HTTPError:pass
            time.sleep(.1)
        return p,False
    def stop(p):
        if p.poll() is None:p.terminate();p.wait(timeout=5)
    p,ok=start(env);assert ok
    try:
        with httpx.Client(base_url=f"http://127.0.0.1:{port}",trust_env=False) as c:
            r=c.post("/runs",json={"ticket_id":"T102"},headers={"Authorization":"Bearer "+tok,"Idempotency-Key":"restart-001"});assert r.status_code==200
            approval=r.json()["approval_id"]
            r=c.post("/approvals/"+approval,json={"decision":"approve"},headers={"Authorization":"Bearer "+rev});assert r.status_code==200
            print("STABLE_RELEASE: ready; 1 escalation committed")
    finally:stop(p)
    bad=dict(env,AGENT_IDENTITIES_FILE=str(d/"missing.json"))
    p,ok=start(bad);assert not ok;stop(p)
    print("CANDIDATE: startup failed (missing lab identity file)")
    p,ok=start(env);assert ok
    try:
        with httpx.Client(base_url=f"http://127.0.0.1:{port}",trust_env=False) as c:
            r=c.get("/metrics",headers={"Authorization":"Bearer "+rev});assert r.json()["escalation_rows"]==1
            r=c.post("/runs",json={"ticket_id":"T102"},headers={"Authorization":"Bearer "+tok,"Idempotency-Key":"restart-001"});assert r.json()["approval_id"]==approval
            print("ROLLBACK: old configuration ready; escalation_rows=1")
            print("PERSISTENCE: same idempotency response after restart")
    finally:stop(p)
print("LOCAL RECOVERY PASSED (not Kubernetes rollout).")
