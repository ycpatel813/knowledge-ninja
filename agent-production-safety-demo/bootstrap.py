"""Generate local demo auth files; never print bearer tokens."""
import secrets,hashlib,json
from pathlib import Path
import os
p=Path("local-secrets")
p.mkdir(mode=0o700,exist_ok=True)
for f in ("tokens.json","identities.json"):
    if (p/f).exists():raise SystemExit("Existing lab identity files; keep them or use a new working directory.")
actors={"alice":("north","requester"),"bob":("south","requester"),"reviewer":("north","reviewer"),"south-reviewer":("south","reviewer")}
tokens={a:secrets.token_urlsafe(32) for a in actors}
identities=[{"actor":a,"tenant":t,"role":r,"sha256":hashlib.sha256(tokens[a].encode()).hexdigest()} for a,(t,r) in actors.items()]
for name,data,mode in [("tokens.json",tokens,0o600),("identities.json",identities,0o644)]:
    fd=os.open(p/name,os.O_CREAT|os.O_EXCL|os.O_WRONLY,mode)
    with os.fdopen(fd,"w") as f:json.dump(data,f)
print("Local demo credentials created. Raw tokens remain in the local private file.")
