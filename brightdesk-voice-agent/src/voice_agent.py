"""LiveKit agent. Local n8n webhook handles booking business operations."""
from __future__ import annotations
import hashlib, json, logging, os, uuid
from urllib.parse import urlsplit
import httpx
from dotenv import load_dotenv
from livekit.agents import Agent, AgentServer, AgentSession, JobContext, RunContext, cli, function_tool
from livekit.plugins import google
import datetime as dt
from zoneinfo import ZoneInfo
load_dotenv(".env.local")
logging.basicConfig(level=logging.INFO)
server = AgentServer()

class AppointmentAgent(Agent):
    def __init__(self):
        self._session_id = uuid.uuid4().hex
        tomorrow=(dt.datetime.now(ZoneInfo("Asia/Kolkata")).date()+dt.timedelta(days=1)).isoformat()
        super().__init__(instructions=f"""You are a friendly AI appointment assistant for the fictional BrightDesk demo.
Tell the caller you are an AI and this is a demo, not a real appointment. Ask whether they want English or Hindi.
Today and times are in Asia/Kolkata; tomorrow is {tomorrow}.
Only offer slots returned by get_available_slots. Use a fictitious first name/alias, never collect phone numbers, emails, medical details, credentials or payment data.
Read the chosen date, time and alias back to the caller, ask for explicit yes, and only then call book_appointment with confirmed=true.
Never claim a booking succeeded unless tool returns ok=true AND a booking_id.
If the slot was taken offer another after checking again. If the service is unavailable, apologize; do not assume it failed or succeeded, ask them to try again later. Do not repeatedly make another reservation.
Keep responses short; no external calls or actions except these tools.""")
    async def _call(self, payload:dict) -> dict:
        url=os.getenv("N8N_WEBHOOK_URL","http://127.0.0.1:5678/webhook/voice-booking")
        headers={}
        if token:=os.getenv("N8N_WEBHOOK_TOKEN"):headers["Authorization"]="Bearer "+token
        try:
            is_local=urlsplit(url).hostname in ('127.0.0.1','localhost','::1')
            async with httpx.AsyncClient(timeout=12,trust_env=not is_local) as client:
                r=await client.post(url,json=payload,headers=headers)
                r.raise_for_status()
                result=r.json()
                if not isinstance(result,dict): raise ValueError("bad response")
                return result
        except (httpx.HTTPError,ValueError):
            return {"ok":False,"code":"SERVICE_UNAVAILABLE","message":"Booking status is not confirmed."}
    @function_tool()
    async def get_available_slots(self, context: RunContext, date: str) -> str:
        """Check open appointment times for an ISO date YYYY-MM-DD (Asia/Kolkata)."""
        return json.dumps(await self._call({"action":"availability","date":date}))
    @function_tool()
    async def book_appointment(self, context: RunContext, slot: str, alias: str, confirmed: bool) -> str:
        """Book an offered slot YYYY-MM-DDTHH:MM using fictional alias, only after explicit caller confirmation."""
        if not confirmed:
            return json.dumps({"ok":False,"code":"CONFIRMATION_REQUIRED"})
        key=hashlib.sha256(f"{self._session_id}|{slot}|{alias.strip()}".encode()).hexdigest()
        result=await self._call({"action":"book","slot":slot,"alias":alias,"confirmed":True,"idempotency_key":key})
        return json.dumps(result)

@server.rtc_session(agent_name="brightdesk-demo")
async def entrypoint(ctx: JobContext):
    await ctx.connect()
    # Use LiveKit Inference (Build quota) by default. For Google direct billing, set AGENT_PROVIDER=google.
    if os.getenv("AGENT_PROVIDER")=="google":
        model=google.realtime.RealtimeModel(voice="Puck",model=os.getenv("GEMINI_LIVE_MODEL","gemini-3.8-live"))
    else:
        model="google/gemini-3.8-live"
    session=AgentSession(llm=model)
    await session.start(room=ctx.room,agent=AppointmentAgent())
    await session.generate_reply(instructions="Greet the caller, disclose AI demo, and ask how you can help.")

if __name__=="__main__":
    cli.run_app(server)
