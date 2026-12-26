"""Call the local API using locally generated credentials, not printed tokens."""
import argparse,json,uuid
from pathlib import Path
import httpx
parser=argparse.ArgumentParser()
parser.add_argument("action",choices=["health","run","inspect","approve","reject","metrics"])
parser.add_argument("target",nargs="?")
parser.add_argument("--actor",choices=["alice","bob","reviewer","south-reviewer"],default="alice")
parser.add_argument("--key",default=None)
parser.add_argument("--base",default="http://127.0.0.1:8080")
args=parser.parse_args()
tokens=json.loads(Path("local-secrets/tokens.json").read_text())
headers={"Authorization":"Bearer "+tokens[args.actor],"Idempotency-Key":args.key or uuid.uuid4().hex}
with httpx.Client(base_url=args.base,headers=headers,timeout=40,trust_env=False) as c:
    if args.action=="health":r=c.get("/readyz")
    elif args.action=="metrics":r=c.get("/metrics")
    elif args.action=="inspect":r=c.get("/approvals/"+str(args.target))
    elif args.action=="run":r=c.post("/runs",json={"ticket_id":args.target})
    else:r=c.post("/approvals/"+str(args.target),json={"decision":args.action})
    print(r.status_code,json.dumps(r.json(),indent=2))
