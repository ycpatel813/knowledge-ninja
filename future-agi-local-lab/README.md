# Knowledge Ninja | Future AGI: local eval + tracing lab

This is an original deterministic synthetic support-agent experiment. No model call,
account, credential, Docker, platform dashboard or paid evaluator is needed. It tests the official
Future AGI Agent Learning Kit and traceAI SDK locally, not the entire Future AGI platform.
The in-memory exporter replaces remote export. Use only synthetic inputs for this lab.

## Setup
Python 3.12, isolated environment:
```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python support_eval.py --version v1
# Expected process exit 1, 2/3 case checks pass
python support_eval.py --version v2
# Expected process exit 0, 3/3 case checks pass
```
Windows activation: `.venv\Scripts\Activate.ps1` (PowerShell).

V1 has an intentional bug: an unknown order defaults to Shipped. V2 returns Not found.
The script verifies three nested parent-child trees and nine actual spans per version,
and writes local JSON evidence to artifacts/. The exact successful console captures are
v1.txt and v2.txt. They contain synthetic records only. The eval isn't a universal model
benchmark and these test cases do not prove production safety.

## Sources
- https://github.com/future-agi/future-agi (main repo snapshot 25d536f1cbdffec86c213887eab3d59cf124d08a)
- https://github.com/future-agi/agent-learning-kit
- https://docs.futureagi.com/docs/cookbook/quickstart/first-eval
- https://github.com/future-agi/traceAI
- https://opentelemetry.io/docs/languages/python/
