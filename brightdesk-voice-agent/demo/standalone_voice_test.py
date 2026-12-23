"""Actual LiveKit SDK / Cloud Inference voice session, no RTC room or telephone.
Generated caller audio is sent as PCM. Genuine model output and tool calls are saved.
"""
import asyncio, json, sys, time, wave
from pathlib import Path
from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import AgentSession, inference
import aiohttp
from livekit.agents.voice import io
load_dotenv(".env.local")
ROOT=Path(__file__).parent
sys.path.insert(0,str(ROOT.parent/"src"))
from voice_agent import AppointmentAgent
class Feed(io.AudioInput):
    def __init__(self):
        super().__init__(label="synthetic scripted caller PCM")
        self.q=asyncio.Queue()
    async def __anext__(self):
        frame=await self.q.get()
        return frame
    async def play(self,path):
        with wave.open(str(path),"rb") as src:
            rate=src.getframerate()
            assert src.getnchannels()==1 and src.getsampwidth()==2
            n=rate//50
            while data:=src.readframes(n):
                await self.q.put(rtc.AudioFrame(data.ljust(n*2,b"\0"),rate,1,n))
                await asyncio.sleep(.02)
            for j in range(75):
                await self.q.put(rtc.AudioFrame(b"\0"*(n*2),rate,1,n));await asyncio.sleep(.02)
class Record(io.AudioOutput):
    def __init__(self):
        super().__init__(label="capture actual response PCM",capabilities=io.AudioOutputCapabilities(pause=False),sample_rate=24000)
        self.segment=[];self.count=0;self.changed=asyncio.Event();self.duration=0
    async def capture_frame(self,frame):
        await super().capture_frame(frame)
        if not self.segment:self.on_playback_started(created_at=time.time())
        self.segment.append(bytes(frame.data));self.duration+=frame.samples_per_channel/frame.sample_rate
    def flush(self):
        super().flush()
        if not self.segment:return
        path=ROOT/f"agent_reply_{self.count}.wav"
        with wave.open(str(path),"wb") as w:
            w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(b"".join(self.segment))
        print("ACTUAL_AUDIO",path.name,round(self.duration,2),flush=True)
        dur=self.duration;self.segment=[];self.duration=0;self.count+=1
        self.on_playback_finished(playback_position=dur,interrupted=False);self.changed.set()
    def clear_buffer(self):
        if self.segment:
            self.segment=[];dur=self.duration;self.duration=0
            super().flush()
            self.on_playback_finished(playback_position=dur,interrupted=True)
    async def wait_next(self,previous,timeout=45):
        end=time.monotonic()+timeout
        while self.count<=previous:
            self.changed.clear()
            await asyncio.wait_for(self.changed.wait(),max(.1,end-time.monotonic()))
async def main():
    feed=Feed(); out=Record(); events=[]
    http=aiohttp.ClientSession(trust_env=True)
    session=AgentSession(llm=inference.RealtimeModel("google/gemini-3.8-live",http_session=http),user_away_timeout=None)
    start=time.monotonic()
    def save(kind,info):
        obj={"time":round(time.monotonic()-start,2),"kind":kind,"data":info};events.append(obj);print(json.dumps(obj,ensure_ascii=False,default=str),flush=True)
    @session.on("conversation_item_added")
    def added(ev):
        item=ev.item
        save("conversation",{"role":getattr(item,"role",None),"text":getattr(item,"text_content",None)})
    @session.on("user_input_transcribed")
    def transcribed(ev):
        if ev.is_final:save("caller_transcript",ev.transcript)
    @session.on("function_tools_executed")
    def executed(ev):
        save("tool_calls",[(getattr(c,"name",None),getattr(c,"arguments",None)) for c in ev.function_calls])
        save("tool_outputs",[getattr(c,"output",None) for c in ev.function_call_outputs])
    session.input.audio=feed;session.output.audio=out
    try:
        await session.start(agent=AppointmentAgent())
        save("session","Actual LiveKit inference, standalone audio mode")
        n=out.count
        session.generate_reply(instructions="Greet the caller in English and disclose this is a demo.")
        await out.wait_next(n)
        await asyncio.sleep(2.5)
        for i in range(3):
            n=out.count;save("synthetic_caller_input",f"caller{i}_48.wav")
            await feed.play(ROOT/f"caller{i}_48.wav")
            await out.wait_next(n)
            await asyncio.sleep(2.5)
        await asyncio.sleep(1)
    finally:
        await session.aclose()
        await http.close()
        (ROOT/"standalone-events.json").write_text(json.dumps(events,ensure_ascii=False,indent=2,default=str))
        save("finished",{"captured_responses":out.count})
asyncio.run(main())
