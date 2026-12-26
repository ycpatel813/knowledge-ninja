# Deploying an AI agent safely — reproducible helpdesk lab

Original educational lab, not an audited or production-ready service. Fictional tickets, no external writes, no real credentials included. Python 3.12 local FastAPI/Uvicorn HTTP tests, SQLite transactions, and local Qwen2.5-0.5B-Instruct through llama.cpp b6000 were actually run. Model classification is deliberately NOT trusted: the small model escalated a normal VPN ticket as well as an escalation request and an untrusted ticket. No unapproved escalation was written. Deterministic fixture and a local HTTP fault server test policy separately.

## Run the practical on your machine

Python 3.12, Git, terminal. Start from this folder. On macOS/Linux:
```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python test_lab.py
python restart_lab.py
python bootstrap.py
AGENT_IDENTITIES_FILE=local-secrets/identities.json AGENT_DB=lab.db uvicorn app:app --host 127.0.0.1 --port 8080 --no-access-log
```

Windows PowerShell (equivalent instructions, not tested on Windows):
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe test_lab.py
.\.venv\Scripts\python.exe restart_lab.py
.\.venv\Scripts\python.exe bootstrap.py
$env:AGENT_IDENTITIES_FILE = "local-secrets/identities.json"
$env:AGENT_DB = "lab.db"
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8080 --no-access-log
```
Second terminal (use same venv):
```sh
python client.py health
python client.py run T101
python client.py run T102 --key request-002
python client.py metrics --actor reviewer
# Copy the approval_id from the previous T102 result; execute only this fictional write:
python client.py inspect APPROVAL_ID --actor reviewer
python client.py approve APPROVAL_ID --actor reviewer
python client.py approve APPROVAL_ID --actor reviewer
python client.py metrics --actor reviewer
```
First approval writes once; replay returns 409. The generated tokens remain local and are not printed. The identity file contains token hashes, not raw credentials; the demo auth is not an enterprise identity provider. Never commit local-secrets or database state.

## Optional real local model

Install an official llama.cpp server and download an authorized Qwen2.5-0.5B-Instruct GGUF. The tested runtime was b6000 with Q4_K_M. Example:
```sh
llama-server -m /path/to/model.gguf --host 127.0.0.1 --port 8091 --alias local -c 2048 -t 4 -ngl 0
# In a separate shell, actual tests against model:
LIVE_MODEL_URL=http://127.0.0.1:8091 python test_lab.py
# For interactive server:
AGENT_PROVIDER=http MODEL_URL=http://127.0.0.1:8091 AGENT_IDENTITIES_FILE=local-secrets/identities.json uvicorn app:app --host 127.0.0.1 --port 8080 --no-access-log
```
Model must support OpenAI-compatible chat completions with JSON schema in response_format. Model output is validated independently by Pydantic. The fixture is not an LLM. Model responses may vary, and a valid enum does not prove correct intent.

## Docker deployment walkthrough — not executed in our lab

Docker is not installed on the test machine; these files are provided for your Docker-capable development environment.
```sh
docker build -t helpdesk-agent:lab .
docker volume create helpdesk-data
docker run --rm --name helpdesk-agent -p 127.0.0.1:8080:8080 \
  --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges \
  --memory 512m --cpus 1 \
  -v helpdesk-data:/data \
  --mount type=bind,src="$(pwd)/local-secrets/identities.json",dst=/run/secrets/agent_identities,readonly \
  helpdesk-agent:lab
```
Use a new terminal for client commands and 'docker inspect --format "{{.State.Health.Status}}" helpdesk-agent'. Stop with 'docker stop helpdesk-agent'. This is a fixture-mode single-node deployment, not a production edge. If a host permissions policy blocks the hashed identity file mount, adjust access for container UID 10001 without exposing tokens. Use a dedicated network with explicit egress controls for real deployment. Never bake credentials into the image.

## Kubernetes walkthrough — manifest YAML parsed, not applied

Requires a private development cluster with a supported NetworkPolicy CNI and provisioner for ReadWriteOnce PVC, plus an image distribution method. For kind specifically, after building the fixture image locally, use 'kind load docker-image helpdesk-agent:lab' in the intended cluster. Use a dedicated test namespace and run the commands after confirming cluster context:
```sh
kubectl config current-context
kubectl create namespace helpdesk-lab
kubectl -n helpdesk-lab create secret generic helpdesk-identities --from-file=agent_identities=local-secrets/identities.json
kubectl -n helpdesk-lab apply -f deployment.yaml
kubectl -n helpdesk-lab rollout status deployment/helpdesk-agent
kubectl -n helpdesk-lab port-forward svc/helpdesk-agent 8080:8080
```
Fixture has deny-all egress; do not switch to an HTTP provider without explicitly allowing its internal route. Image tag is lab-only. In real staging, use a tested immutable image digest and a controlled release:
```sh
kubectl -n helpdesk-lab set image deployment/helpdesk-agent api=YOUR_REGISTRY/IMAGE:TESTED_RELEASE
kubectl -n helpdesk-lab rollout status deployment/helpdesk-agent
kubectl -n helpdesk-lab rollout undo deployment/helpdesk-agent
```
These are templates, not a performed rollout. Recreate strategy and one replica protect this SQLite example from unsafe multi-pod writes; this is not zero-downtime deployment. For scaling use a transactional shared DB, durable queue/outbox, centralized rate and budget counters, idempotent downstream services, backpressure and tested migration rollback. Never delete persistent data for rollback. Exercise restart_lab.py for our actual local recovery test. Keep dev/staging/prod separated.

## Production checklist

- OIDC/JWT validation (issuer, audience, expiry), identity-based tenant checks at every tool boundary; don't trust a tenant from the model/client.
- Minimize tool scope, Pydantic schemas, no arbitrary command or URL execution, treat retrieved text as untrusted, verify action parameters server-side.
- Review high-risk actions by independent authorized role, specific stored action/ticket, short expiry, single-use decision; store stable IDs in durable state.
- A unique write and transaction guarantee one local row, not exactly-once network side effects. Use downstream idempotency and outbox/reconciliation.
- Rate limit and concurrency gates in lab are process-local, not distributed. Model completion cap and retries are bounded; add total request deadline, queue limits, per-tenant token and wallet budget, circuit breaker, explicit cancellation and retry jitter in production.
- Liveness only tests process; readiness checks local DB, not model health. For production design dependency readiness with sensible thresholds, avoiding restart storms.
- Audit events omit ticket text and tokens in lab; add correlation IDs, protected append-only audit storage, retention, metrics, alerts, privacy-aware tracing and access controls. Lab counters are not a full monitoring stack.
- Use pinned dependencies, verified image digests, vulnerability scan/SBOM, non-root, read-only root FS, TLS, secret manager, scoped workload identity, network policies, CI eval regression gates, staged rollout and tested rollback.
- Model classification quality must be measured separately. The real tiny model in this lab over-escalated. Policy reduced side effects but does not fix classification quality.

Actual logs: test-output.txt (real model and original safety tests), restart-output.txt, extra-verification.txt (subsequent reviewer-inspection regression and recovery). No data is sent to any external helpdesk and no real escalation is made.
Sources: https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html ; https://openai.github.io/openai-agents-python/human_in_the_loop/ ; https://fastapi.tiangolo.com/deployment/docker/ ; https://docs.docker.com/build/building/best-practices/ ; https://kubernetes.io/docs/concepts/workloads/pods/probes/ ; https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
