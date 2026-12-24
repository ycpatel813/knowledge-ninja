"""Synthetic, local-only DeskDive v0.4.2 Windows MCP integration test.
Run: python lab.py <path-to-verified-deskdive.exe>
Escape closes the lab. No model API or external service is called.
"""
import json, pathlib, os, subprocess, threading, queue, tkinter as tk, time, ctypes, base64, sys
d=pathlib.Path(os.environ.get("KN_DESKDIVE_TEST",str(pathlib.Path.cwd())))
exe=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else d/"verified"/"deskdive.exe"
profile=d/"isolated-profile"
for sub in ("AppData/Roaming","AppData/Local"):
    (profile/sub).mkdir(parents=True,exist_ok=True)
env={k:v for k,v in os.environ.items() if k.upper() in ("SYSTEMROOT","WINDIR","PATH","PATHEXT","TEMP","TMP","COMSPEC","SYSTEMDRIVE","PROCESSOR_ARCHITECTURE","NUMBER_OF_PROCESSORS")}
env.update(USERPROFILE=str(profile),HOME=str(profile),APPDATA=str(profile/"AppData/Roaming"),LOCALAPPDATA=str(profile/"AppData/Local"))
root=tk.Tk();root.title("Knowledge Ninja - DeskDive Test Lab");root.configure(bg="#12233c");root.attributes("-fullscreen",True);root.attributes("-topmost",True)
tk.Label(root,text="KNOWLEDGE NINJA | DeskDive test lab",font=("Segoe UI",28,"bold"),fg="white",bg="#12233c").pack(pady=42)
tk.Label(root,text="Local notes app | synthetic data only",font=("Segoe UI",18),fg="#38bdf8",bg="#12233c").pack(pady=10)
panel=tk.Frame(root,bg="#12233c");panel.pack(pady=20)
tk.Label(panel,text="Sample note",font=("Segoe UI",19),bg="#12233c",fg="white").pack()
inp=tk.Entry(panel,font=("Segoe UI",22),width=27);inp.pack(pady=25)
status=tk.Label(panel,text="No input submitted",font=("Segoe UI",20,"bold"),bg="#12233c",fg="#f0bd59");status.pack(pady=20)
def submit():status.configure(text="Saved: "+inp.get(),fg="#5be7a9")
btn=tk.Button(panel,text="Save sample note",command=submit,font=("Segoe UI",21,"bold"),bg="#58e6a8",fg="#12233c");btn.pack(pady=25)
tk.Label(root,text="Press Esc to stop the lab",font=("Segoe UI",15),bg="#12233c",fg="#a7bdd4").pack(pady=18)
root.bind("<Escape>",lambda e:root.destroy());root.update();root.focus_force();root.update()
w,h=root.winfo_screenwidth(),root.winfo_screenheight()
def normalized(widget):
    return {"x":(widget.winfo_rootx()+widget.winfo_width()/2)/(w-1),"y":(widget.winfo_rooty()+widget.winfo_height()/2)/(h-1)}
entry_pt,btn_pt=normalized(inp),normalized(btn)
def foreground_ours():
    pid=ctypes.c_ulong()
    ctypes.windll.user32.GetWindowThreadProcessId(ctypes.windll.user32.GetForegroundWindow(),ctypes.byref(pid))
    return pid.value==os.getpid()
def assert_focus():
    if not foreground_ours():raise RuntimeError("Lab not foreground; refusing capture/control.")
def work():
    p=None; seq=0; logs=[]
    def log(line): print(line,flush=True);logs.append(line)
    try:
        assert_focus()
        p=subprocess.Popen([str(exe),"mcp","--headless"],env=env,cwd=d,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding="utf8",errors="replace",creationflags=subprocess.CREATE_NO_WINDOW)
        q=queue.Queue();threading.Thread(target=lambda:[q.put(l) for l in p.stdout],daemon=True).start()
        def request(method,params={}):
            nonlocal seq
            seq+=1
            p.stdin.write(json.dumps({"jsonrpc":"2.0","id":seq,"method":method,"params":params})+"\n");p.stdin.flush()
            while True:
                msg=json.loads(q.get(timeout=20))
                if msg.get("id")==seq:
                    if "error" in msg:raise RuntimeError(str(msg["error"]))
                    r=msg["result"]
                    if r.get("isError"):raise RuntimeError(str(r.get("content")))
                    return r
        info=request("initialize",{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"KN-deskdive-lab","version":"1.0"}})
        log("MCP connected: "+info["serverInfo"]["name"]+" "+info["serverInfo"]["version"])
        p.stdin.write(json.dumps({"jsonrpc":"2.0","method":"notifications/initialized"})+"\n");p.stdin.flush()
        tools=request("tools/list")["tools"]
        log("Tools: "+", ".join(t["name"] for t in tools))
        def observe(label):
            assert_focus()
            r=request("tools/call",{"name":"desktop_observe","arguments":{}})
            assert_focus()
            meta=json.loads(next(x["text"] for x in r["content"] if x["type"]=="text"))
            if meta["active_window"]["title"]!="Knowledge Ninja - DeskDive Test Lab":
                raise RuntimeError("Unexpected active window; no screenshot saved")
            assert meta["width"]==w and meta["height"]==h
            img=next(x for x in r["content"] if x["type"]=="image")
            (d/f"lab-{label}.jpg").write_bytes(base64.b64decode(img["data"]))
            log(f"OBSERVE {label}: {meta['width']}x{meta['height']} / observation_id={meta['observation_id']}")
            return meta["envelope"]
        def action(envlp,obj,label):
            assert_focus()
            r=request("tools/call",{"name":"desktop_act","arguments":{"envelope":envlp,"action":obj}})
            summary=r.get("structuredContent")
            if not summary:summary=json.loads(next(x["text"] for x in r["content"] if x["type"]=="text"))
            # store action receipt keys plus safe values only, never image payload
            safe={k:v for k,v in summary.items() if k!="image" and not (isinstance(v,str) and len(v)>500)}
            log("ACTION "+label+": "+json.dumps(safe,ensure_ascii=True)[:1800])
            time.sleep(.6)
        envlp=observe("01-before")
        action(envlp,{"click":{"target":{"point":entry_pt},"button":"left","count":1}},"focus sample field")
        envlp=observe("02-focused")
        action(envlp,{"text":"Meeting notes 2026"},"type sample note")
        envlp=observe("03-typed")
        action(envlp,{"click":{"target":{"point":btn_pt},"button":"left","count":1}},"save sample note")
        envlp=observe("04-saved")
        answer=queue.Queue()
        root.after(0,lambda:answer.put((inp.get(),status.cget("text"))))
        typed,result=answer.get(timeout=5)
        log("INPUT CHECK: "+repr(typed))
        log("APP RESULT: "+repr(result))
        if typed!="Meeting notes 2026" or result!="Saved: Meeting notes 2026":
            raise RuntimeError("GUI state did not match requested note")
        log("PASS: real DeskDive MCP actions changed the local application")
        request("tools/call",{"name":"session_stop","arguments":{}})
        log("Session stopped")
    except Exception as e:log("LAB ERROR: "+repr(e))
    finally:
        (d/"lab-results.txt").write_text("\n".join(logs),encoding="utf8")
        if p is not None:
            p.terminate();p.wait(timeout=10)
        try: root.after(0,root.destroy)
        except RuntimeError:pass
root.after(1000,lambda:threading.Thread(target=work,daemon=True).start())
root.after(90000,root.destroy);root.mainloop()
