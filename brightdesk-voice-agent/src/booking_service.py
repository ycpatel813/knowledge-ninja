"""Local teaching backend. No real calendar, personal data or external side effects."""
from __future__ import annotations
import argparse, datetime as dt, hmac, json, os, sqlite3, threading, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Kolkata")
HOURS = ("10:00", "11:00", "14:00", "15:00")
class Store:
    def __init__(self, path: Path, fault: str = "none"):
        self.path = path
        self.fault = fault
        self._lock = threading.Lock()
        self._attempts: dict[str, int] = {}
        with self.connect() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS bookings (
                 booking_id TEXT PRIMARY KEY, slot TEXT NOT NULL UNIQUE,
                 alias TEXT NOT NULL, idempotency_key TEXT NOT NULL UNIQUE,
                 created_at TEXT NOT NULL)""")
    def connect(self):
        con = sqlite3.connect(self.path, timeout=5)
        con.row_factory = sqlite3.Row
        return con
    def days(self):
        today = dt.datetime.now(TZ).date()
        return [(today + dt.timedelta(days=i)).isoformat() for i in range(1,8)]
    def valid_slots(self):
        return [f"{day}T{hour}" for day in self.days() for hour in HOURS]
    def dispatch(self, payload: dict) -> tuple[int, dict]:
        action = payload.get("action")
        if action == "availability":
            day = payload.get("date")
            if day not in self.days():
                return 200, {"ok":False,"code":"INVALID_DATE","days":self.days()}
            with self.connect() as con:
                taken = {r[0] for r in con.execute("SELECT slot FROM bookings")}
            return 200, {"ok":True,"date":day,"timezone":"Asia/Kolkata","slots":[s for s in self.valid_slots() if s.startswith(day) and s not in taken]}
        if action != "book":
            return 200, {"ok":False, "code":"INVALID_ACTION"}
        slot = payload.get("slot")
        alias = payload.get("alias")
        key = payload.get("idempotency_key")
        if payload.get("confirmed") is not True:
            return 200, {"ok":False,"code":"CONFIRMATION_REQUIRED"}
        if slot not in self.valid_slots() or not isinstance(alias,str) or not (1 <= len(alias.strip()) <= 50) or not isinstance(key,str) or not (16 <= len(key) <= 128):
            return 200, {"ok":False,"code":"INVALID_INPUT"}
        alias = alias.strip()
        # Deliberate lab-only failure, before mutation. Never used in production.
        with self._lock:
            self._attempts[key] = self._attempts.get(key,0) + 1
            attempt = self._attempts[key]
        if self.fault == "always" or (self.fault == "once" and attempt == 1):
            print(f"DEMO_FAULT action=book attempt={attempt} status=503",flush=True)
            return 503, {"ok":False,"code":"TRANSIENT_UNAVAILABLE"}
        with self.connect() as con:
            con.execute("BEGIN IMMEDIATE")
            prev=con.execute("SELECT * FROM bookings WHERE idempotency_key=?",(key,)).fetchone()
            if prev:
                if prev["slot"] != slot or prev["alias"] != alias:
                    return 200, {"ok":False,"code":"IDEMPOTENCY_CONFLICT"}
                return 200, {"ok":True,"code":"BOOKED","booking_id":prev["booking_id"],"slot":slot,"replayed":True}
            if con.execute("SELECT 1 FROM bookings WHERE slot=?",(slot,)).fetchone():
                return 200, {"ok":False,"code":"SLOT_TAKEN"}
            booking_id="DEMO-"+uuid.uuid4().hex[:10].upper()
            con.execute("INSERT INTO bookings VALUES(?,?,?,?,?)",(booking_id,slot,alias,key,dt.datetime.now(TZ).isoformat()))
        print(f"BOOKED id={booking_id} slot={slot} attempt={attempt}",flush=True)
        return 200, {"ok":True, "code":"BOOKED","booking_id":booking_id,"slot":slot,"replayed":False}

def make_handler(store: Store, token: str | None):
    class Handler(BaseHTTPRequestHandler):
        def send_json(self, code, payload):
            body=json.dumps(payload).encode()
            self.send_response(code);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
        def do_GET(self):
            if self.path == "/health":
                self.send_json(200,{"ok":True,"mode":"demo","fault":store.fault})
            else: self.send_json(404,{"ok":False})
        def do_POST(self):
            if self.path != "/dispatch":
                self.send_json(404,{"ok":False});return
            if token and not hmac.compare_digest(self.headers.get("Authorization",""), "Bearer "+token):
                self.send_json(401,{"ok":False,"code":"UNAUTHORIZED"});return
            try:
                n=int(self.headers.get("Content-Length","0"))
                if not 0<n<=16_384: raise ValueError("invalid length")
                payload=json.loads(self.rfile.read(n))
                if not isinstance(payload,dict): raise ValueError("object required")
            except(ValueError,json.JSONDecodeError): self.send_json(400,{"ok":False,"code":"BAD_JSON"});return
            try:
                status,result=store.dispatch(payload); self.send_json(status,result)
            except sqlite3.OperationalError:
                self.send_json(503,{"ok":False,"code":"DB_BUSY"})
        def log_message(self,fmt,*args):
            # no payload/secret/phone number in demo logs
            print("HTTP",fmt%args,flush=True)
    return Handler

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--db",type=Path,default=Path("demo/bookings.sqlite"))
    p.add_argument("--fault",choices=["none","once","always"],default="none")
    p.add_argument("--port",type=int,default=8766)
    a=p.parse_args();a.db.parent.mkdir(parents=True,exist_ok=True)
    server=ThreadingHTTPServer(("127.0.0.1",a.port),make_handler(Store(a.db,a.fault),os.getenv("BOOKING_TOKEN")))
    print(f"DEMO backend listening 127.0.0.1:{a.port} fault={a.fault}",flush=True)
    server.serve_forever()
