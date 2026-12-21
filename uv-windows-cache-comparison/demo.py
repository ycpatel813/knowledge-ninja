import functools, hashlib, http.server, json, os, pathlib, random, subprocess, sys, threading, zipfile
root=pathlib.Path.cwd()
name="kn_uv_demo-1.0.0-py3-none-any.whl"
payload=random.Random(124).randbytes(2*1024*1024)
web=root/"mirrors"
for mirror in ["a","b"]:
    dest=web/mirror/"simple"/"kn-uv-demo"
    dest.mkdir(parents=True)
    (dest/"index.html").write_text(f'<a href="{name}">{name}</a>',encoding="utf-8")
    if mirror=="a":
        with zipfile.ZipFile(dest/name,"w",compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr("kn_uv_demo/__init__.py","VERSION = '1.0.0'\n")
            z.writestr("kn_uv_demo/payload.bin",payload)
            z.writestr("kn_uv_demo-1.0.0.dist-info/METADATA","Metadata-Version: 2.1\nName: kn-uv-demo\nVersion: 1.0.0\n")
            z.writestr("kn_uv_demo-1.0.0.dist-info/WHEEL","Wheel-Version: 1.0\nGenerator: knowledge-ninja\nRoot-Is-Purelib: true\nTag: py3-none-any\n")
            z.writestr("kn_uv_demo-1.0.0.dist-info/RECORD","")
    else:
        (dest/name).write_bytes((web/"a"/"simple"/"kn-uv-demo"/name).read_bytes())
class QuietHTTP(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(QuietHTTP,directory=str(web)))
threading.Thread(target=server.serve_forever,daemon=True).start()
data=[]
try:
    for version in ("0.13.17","0.14.0"):
        uv=root/version/"uv.exe"
        cache=root/("cache-"+version)
        flag=["--no-config","--cache-dir",str(cache),"--no-python-downloads"]
        def run(*args):
            r=subprocess.run([str(uv),*args],capture_output=True,text=True)
            if r.returncode: raise RuntimeError(r.stderr.replace(str(root),"[demo-folder]"))
            return r.stdout.strip()
        v=run("--version")
        checks=[]
        counts=[]
        for mirror in ["a","b"]:
            env=root/f"env-{version}-{mirror}"
            index=f"http://127.0.0.1:{server.server_port}/{mirror}/simple/"
            run(*flag,"venv","--python",sys.executable,str(env))
            exe=env/"Scripts"/"python.exe"
            run(*flag,"pip","install","--python",str(exe),"--index-url",index,
                "--no-deps","--link-mode","copy","kn-uv-demo==1.0.0")
            checks.append(subprocess.check_output([str(exe),"-c","import kn_uv_demo; print(kn_uv_demo.VERSION)"],text=True).strip())
            matches=list(cache.rglob("payload.bin"))
            unique={(p.stat().st_dev,p.stat().st_ino):p.stat().st_size for p in matches}
            if not matches or any(p.stat().st_ino==0 for p in matches): raise RuntimeError("File IDs unavailable")
            counts.append({"cache_paths":len(matches),"distinct_files":len(unique),"distinct_payload_bytes":sum(unique.values())})
        data.append({"version":v,"verified_imports":checks,"counts_after_a_and_b":counts})
finally:
    server.shutdown()
print(json.dumps({"system":"Windows 10 x64 (build 19045)","python":sys.version.split()[0],"identical_source_wheels":True,"payload_bytes":len(payload),"versions":data},indent=2))
