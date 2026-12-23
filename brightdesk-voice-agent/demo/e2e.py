"""Run against a real local n8n webhook. Starts fresh disposable booking backends.
No voice provider, phone call, or credentials are used for these integration tests.
"""
import datetime as dt, json, os, sqlite3, subprocess, sys, tempfile, time, urllib.request, urllib.error
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
WEBHOOK=os.environ.get("N8N_WEBHOOK_URL","http://127.0.0.1:5678/webhook/voice-booking")
DAY=(dt.datetime.now(ZoneInfo("Asia/Kolkata")).date()+dt.timedelta(days=1)).isoformat()

def post(obj):
    req=urllib.request.Request(WEBHOOK,data=json.dumps(obj).encode(),headers={"Content-Type":"application/json"},method="POST")
    if t:=os.getenv("N8N_WEBHOOK_TOKEN"):req.add_header("Authorization","Bearer "+t)
    try:
        with urllib.request.urlopen(req,timeout=20) as r:return r.status,json.load(r)
    except urllib.error.HTTPError as e:
        raw=e.read().decode();
        try:return e.code,json.loads(raw)
        except ValueError:return e.code,{"raw":raw}

def run(mode,base):
    db=base/(mode+".sqlite")
    with (base/(mode+".log")).open("w") as log:
        p=subprocess.Popen([sys.executable,str(ROOT/"src/booking_service.py"),"--db",str(db),"--fault",mode],stdout=log,stderr=subprocess.STDOUT)
        try:
            for _ in range(60):
                if p.poll() is not None:raise RuntimeError("Backend failed. Port 8766 must be free.")
                try:
                    with urllib.request.urlopen("http://127.0.0.1:8766/health",timeout=.5) as r:
                        assert json.load(r)["fault"]==mode
                        break
                except OSError:time.sleep(.15)
            else:raise RuntimeError("Backend did not start")
            status,slots=post({"action":"availability","date":DAY})
            assert status==200 and slots["ok"] and slots["slots"]
            print(f"{mode}: availability {slots['slots']}",flush=True)
            payload={"action":"book","slot":slots["slots"][0],"alias":"Demo Guest","confirmed":True,"idempotency_key":"test-booking-"+mode+"-123456"}
            status,denied=post(dict(payload,confirmed=False))
            assert status==200 and denied["code"]=="CONFIRMATION_REQUIRED"
            print("  without caller confirmation:",denied,flush=True)
            status,res=post(payload)
            if mode=="always":
                assert status==503 and res.get("code")=="SERVICE_UNAVAILABLE",(status,res)
                with sqlite3.connect(db) as c:assert c.execute("SELECT count(*) FROM bookings").fetchone()[0]==0
                print("  persistent outage: HTTP",status,res,"database rows=0",flush=True)
            else:
                assert status==200 and res.get("ok"),(status,res)
                print("  booking:",res,flush=True)
                status,r=post(payload);assert r.get("booking_id")==res["booking_id"] and r.get("replayed") is True
                print("  replay:",r,flush=True)
                status,r=post(dict(payload,idempotency_key="test-conflict-123456"))
                assert status==200 and r["code"]=="SLOT_TAKEN"
                print("  duplicate slot:",r,flush=True)
                with sqlite3.connect(db) as c:assert c.execute("SELECT count(*) FROM bookings").fetchone()[0]==1
            print(f"  {mode} PASS",flush=True)
        finally:
            p.terminate();p.wait(timeout=10)
    out=(base/(mode+".log")).read_text()
    print(out,flush=True)
    if mode=="once":assert "DEMO_FAULT action=book attempt=1 status=503" in out and "attempt=2" in out
    if mode=="always":assert out.count("DEMO_FAULT action=book")==3

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="brightdesk-") as d:
        for mode in ("none","once","always"):run(mode,Path(d))
    print("ALL N8N WEBHOOK INTEGRATION TESTS PASSED")
